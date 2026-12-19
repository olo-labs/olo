# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Retain a managed runtime candidate using the exact current-source broker binary.

Packaging is not qualification of this outer container or a destination deployment.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.ci.starter_jvm_image import image_digest

RECIPE = ROOT/'apps/tool-host/packaging/runtime-container'
FILES = {name: RECIPE/name for name in ('Containerfile', 'runtime-init.py', 'enrollment-status.py', 'qualification_status.py',
                                      'olo-toolgate-tool-host.service')}
FILES.update({'prepare-images.py': ROOT/'apps/tool-host/packaging/prepare-images.py',
              'block_device.py': ROOT/'tools/security/block_device.py',
              'LICENSE': ROOT/'LICENSE', 'NOTICE.md': ROOT/'NOTICE.md'})


def sha(path):
    with path.open('rb') as stream: return hashlib.file_digest(stream, 'sha256').hexdigest()


def build(broker_directory, output, engine='/usr/bin/podman'):
    if sys.platform != 'linux' or os.geteuid() == 0 or not Path(engine).is_absolute():
        raise ValueError('Linux and an absolute local rootless Podman executable are required')
    command = [engine, '--remote=false', '--runtime=crun', '--cgroup-manager=cgroupfs']
    env = {key: os.environ[key] for key in ('HOME', 'PATH', 'XDG_RUNTIME_DIR', 'DBUS_SESSION_BUS_ADDRESS')
           if key in os.environ}
    host = json.loads(subprocess.check_output(command+['info', '--format=json'], env=env))['host']
    if host['security']['rootless'] is not True or host['serviceIsRemote'] is not False:
        raise ValueError('The producer must use local rootless Podman')
    before = {name: sha(path) for name, path in FILES.items()}
    revision = subprocess.check_output(['git', '-c', 'safe.directory='+str(ROOT), 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    broker = json.loads((broker_directory/'image.json').read_text())
    binary = broker_directory/'olo-toolgate-tool-host'
    if (binary.is_symlink() or broker['revision'] != revision or sha(binary) != broker['binarySha256']
            or sha(broker_directory/'broker.oci.tar') != broker['archiveSha256']
            or image_digest(broker_directory/'broker.oci.tar') != broker['image'].split('@')[1]):
        raise ValueError('Runtime build requires the retained current-source broker binary and OCI archive')
    output.mkdir(parents=True, exist_ok=True)
    tag = 'localhost/olo-toolgate-tool-host:source-'+broker['binarySha256'][:24]
    with tempfile.TemporaryDirectory(prefix='toolgate-managed-runtime-') as directory:
        context = Path(directory)
        for name, source in FILES.items(): shutil.copyfile(source, context/name)
        shutil.copyfile(binary, context/'olo-toolgate-tool-host')
        subprocess.run(command+['build', '--format=oci', '--build-arg', 'TOOL_HOST_SHA256='+sha(binary),
            '--build-arg', 'VERSION='+(ROOT/'VERSION').read_text().strip(), '--build-arg', 'REVISION='+revision,
            '-t', tag, str(context)], env=env, check=True)
    archive = output/'tool-host.oci.tar'
    subprocess.run(command+['save', '--format=oci-archive', '--output', str(archive.resolve()), tag], env=env, check=True)
    selected = image_digest(archive)
    imported = subprocess.check_output(command+['pull', 'oci-archive:'+str(archive.resolve())], env=env, text=True).strip().splitlines()[-1]
    subprocess.run(command+['tag',imported,tag],env=env,check=True)
    reference='localhost/olo-toolgate-tool-host@'+selected
    inspected=json.loads(subprocess.check_output(command+['image','inspect',reference],env=env))[0]
    if ((inspected.get('Digest') != selected and reference not in inspected.get('RepoDigests',[]))
            or before != {name: sha(path) for name, path in FILES.items()} or sha(binary) != broker['binarySha256']):
        raise ValueError('Runtime source, binary or exported manifest changed')
    report = dict(schemaVersion=1, revision=revision, version=(ROOT/'VERSION').read_text().strip(),
        sources=before, binarySha256=sha(binary), archive=archive.name, archiveSha256=sha(archive),
        imageDigest=selected, qualification='not-qualified',
        scope='managed runtime packaging candidate; actual container and destination qualification required')
    (output/'image.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(selected)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--broker-directory', type=Path, default=ROOT/'build/security/broker-image')
    parser.add_argument('--output', type=Path, default=ROOT/'build/security/managed-runtime-image')
    args = parser.parse_args()
    build(args.broker_directory, args.output)
