# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Prepare development registry settings before gates; publication only reads them."""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def namespace(value):
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]*', value):
        raise ValueError('Development builds require the public Docker Hub namespace')
    return value


def prepare(registry):
    namespace(registry)
    source = ROOT/'deploy/helm/olo-toolgate'
    output = ROOT/'build/compiled-chart/olo-toolgate'
    shutil.copytree(source, output, dirs_exist_ok=True)
    path = output/'values.yaml'
    text, count = re.subn(r'(?m)^  imageRegistry:.*$', '  imageRegistry: '+json.dumps(registry), path.read_text(), count=1)
    if count != 1:
        raise ValueError('The chart must declare its image registry')
    path.write_text(text, encoding='utf-8')
    from tools.release.chart_metadata import stamp
    stamp(output, yaml.safe_load((output/'Chart.yaml').read_text())['version'], registry=registry)
    return output


def verify(archive, version, registry):
    namespace(registry)
    files = {}
    with tarfile.open(archive) as source:
        for member in source.getmembers():
            path = PurePosixPath(member.name)
            if (path.is_absolute() or '..' in path.parts or '\\' in member.name
                    or not path.parts or path.parts[0] != 'olo-toolgate' or member.name in files
                    or not member.isfile() or member.size > 2*1024*1024 or len(files) >= 128):
                raise ValueError('Unsafe Helm release chart input')
            files[member.name] = source.extractfile(member).read()
    chart = yaml.safe_load(files['olo-toolgate/Chart.yaml'])
    values = yaml.safe_load(files['olo-toolgate/values.yaml'])
    if chart['version'] != version or chart['appVersion'] != version or values['global']['imageRegistry'] != registry:
        raise ValueError('Checked Helm chart source/version/registry differs from publication')


def qualify(archive, registry):
    verify(archive, (ROOT/'VERSION').read_text().strip(), registry)
    subprocess.run(['helm', 'lint', '--strict', str(archive)], cwd=ROOT, check=True)
    for flags in ([], ['--is-upgrade']):
        rendered = subprocess.check_output(['helm', 'template', 'toolgate', str(archive), *flags], cwd=ROOT, text=True)
        deployments = [row for row in yaml.safe_load_all(rendered) if row and row['kind'] == 'Deployment']
        if len(deployments) != 2:
            raise ValueError('Development chart must retain both production workloads')
        for deployment in deployments:
            image = deployment['spec']['template']['spec']['containers'][0]['image']
            if not image.startswith(registry+'/olo-toolgate-'):
                raise ValueError('Rendered development workload registry differs from publication')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('prepare', 'verify'))
    parser.add_argument('--namespace', required=True)
    parser.add_argument('--archive', type=Path)
    args = parser.parse_args()
    if args.phase == 'prepare':
        print(prepare(args.namespace).relative_to(ROOT).as_posix())
    else:
        if args.archive is None: parser.error('verify requires --archive')
        qualify(args.archive, args.namespace)
