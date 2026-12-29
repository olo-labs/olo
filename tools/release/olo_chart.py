# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Package and publish the independent OLO stack without changing the Gateway chart."""
import argparse
import hashlib
import io
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import subprocess
import tarfile
import tempfile

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def files(data, name):
    result = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
        for entry in archive:
            path = PurePosixPath(entry.name)
            if (not entry.isfile() or not path.parts or path.is_absolute() or '..' in path.parts
                    or '\\' in entry.name or path.parts[0] != name
                    or entry.name in result or entry.size > 4 * 1024 * 1024
                    or len(result) >= 256):
                raise ValueError('Unsafe OLO chart archive')
            result[entry.name] = archive.extractfile(entry).read()
    return result


def verify(archive, version, registry=None, *, name='olo'):
    entries = files(Path(archive).read_bytes(), name)
    chart = yaml.safe_load(entries[name+'/Chart.yaml'])
    values = yaml.safe_load(entries[name+'/values.yaml'])
    if name not in ('olo','olo-device') or chart['name'] != name or chart['version'] != version or chart['appVersion'] != version:
        raise ValueError('OLO chart identity differs from release')
    if registry is not None and values['global']['imageRegistry'] != registry:
        raise ValueError('OLO image registry differs from qualified source')
    if name == 'olo-device':
        return entries
    dependency = chart['dependencies']
    if ([(item['name'],item['alias']) for item in dependency] != [('olo-toolgate','core'),('olo-device','devices')]
            or any(item['version'] != version for item in dependency)
            or dependency[1].get('condition') != 'devices.enabled'):
        raise ValueError('OLO must pin its current core chart')
    # Helm vendors local chart dependencies as directories in the final archive.
    core = yaml.safe_load(entries['olo/charts/olo-toolgate/Chart.yaml'])
    if core['version'] != version or core['appVersion'] != version:
        raise ValueError('Vendored core chart version differs from OLO')
    device = yaml.safe_load(entries['olo/charts/olo-device/Chart.yaml'])
    if device['version'] != version or device['appVersion'] != version:
        raise ValueError('Vendored device chart version differs from OLO')
    for component in ('runtime', 'listener'):
        if not values[component]['enabled']:
            raise ValueError('OLO default orchestration components must be enabled')
    if values['devices']['enabled']:
        raise ValueError('OLO default must not require privileged device engines')
    return entries


def package(destination, version, registry=None, *, helm='helm'):
    from tools.release.chart_metadata import stamp, write
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?', version):
        raise ValueError('Invalid OLO chart version')
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='olo-chart-') as temporary:
        staging = Path(temporary)
        chart = staging/'olo'
        shutil.copytree(ROOT/'deploy/helm/olo', chart,
                        ignore=shutil.ignore_patterns('charts', 'Chart.lock', '.gitignore'))
        core = staging/'olo-toolgate'
        shutil.copytree(ROOT/'deploy/helm/olo-toolgate', core)
        device = staging/'olo-device'
        shutil.copytree(ROOT/'deploy/helm/olo-device', device,
                        ignore=shutil.ignore_patterns('charts', 'Chart.lock', '.gitignore'))
        for folder in (core, device, chart):
            document = yaml.safe_load((folder/'Chart.yaml').read_text(encoding='utf-8'))
            document.update(version=version, appVersion=version)
            if folder == chart:
                for dependency in document['dependencies']:
                    dependency['version'] = version
            write(folder, document)
        if registry is not None:
            values = yaml.safe_load((chart/'values.yaml').read_text(encoding='utf-8'))
            values['global']['imageRegistry'] = registry
            (chart/'values.yaml').write_text(yaml.safe_dump(values, sort_keys=False), encoding='utf-8')
            device_values = yaml.safe_load((device/'values.yaml').read_text(encoding='utf-8'))
            device_values['global']['imageRegistry'] = registry
            (device/'values.yaml').write_text(yaml.safe_dump(device_values,sort_keys=False),encoding='utf-8')
        core_values = yaml.safe_load((core/'values.yaml').read_text(encoding='utf-8'))
        stamp(core, version, registry=registry)
        stamp(chart, version, registry=registry, core=core_values)
        stamp(device, version, registry=registry)
        subprocess.run([helm, 'dependency', 'build', str(chart)], check=True)
        subprocess.run([helm, 'lint', '--strict', str(chart), '-f', str(chart/'examples/installation.yaml')], check=True)
        subprocess.run([helm, 'package', str(chart), '--destination', str(destination)], check=True)
        subprocess.run([helm, 'lint', '--strict', str(device)], check=True)
        subprocess.run([helm, 'package', str(device), '--destination', str(destination)], check=True)
    archive = destination/f'olo-{version}.tgz'
    verify(archive, version, registry)
    verify(destination/f'olo-device-{version}.tgz',version,registry,name='olo-device')
    return archive


def publish(archive, version, *, run, name='olo'):
    archive = Path(archive)
    verify(archive, version, name=name)
    owner = os.environ['GITHUB_REPOSITORY'].split('/')[0].lower()
    from tools.release.chart_registry import registry as chart_registry
    registry = chart_registry(owner, version)
    run('helm', 'registry', 'login', 'ghcr.io', '--username', os.environ['GITHUB_ACTOR'],
        '--password-stdin', input=os.environ['GH_TOKEN'])
    try:
        with tempfile.TemporaryDirectory(prefix='olo-chart-pull-') as temporary:
            args = ['helm', 'pull', registry+'/'+name, '--version', version, '--destination', temporary]
            try:
                run(*args, capture=True)
            except subprocess.CalledProcessError as error:
                if not any(value in (error.stderr or '').lower() for value in ('not found', 'manifest unknown')):
                    raise
                run('helm', 'push', str(archive), registry)
                run(*args, capture=True)
            if hashlib.sha256((Path(temporary)/archive.name).read_bytes()).digest() != hashlib.sha256(archive.read_bytes()).digest():
                raise ValueError('Published OLO version contains different bytes')
    finally:
        run('helm', 'registry', 'logout', 'ghcr.io')
    return registry+'/'+name+':'+version


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('package', 'verify'))
    parser.add_argument('--version', required=True)
    parser.add_argument('--registry')
    parser.add_argument('--destination', type=Path, default=ROOT/'build/release')
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--helm', default='helm')
    args = parser.parse_args()
    if args.phase == 'package':
        print(package(args.destination, args.version, args.registry, helm=args.helm))
    else:
        if args.archive is None:
            parser.error('verify requires --archive')
        verify(args.archive, args.version, args.registry)
