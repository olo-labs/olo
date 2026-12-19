# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Retain completed Java downloads and verify a same-run forwarding checkpoint."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[2]


def revision():
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()


def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def create(home, output):
    home, output = Path(home).expanduser(), Path(output)
    archive = output/'trigger-package-sdk/gradle-cache.tar.gz'
    archive.parent.mkdir(parents=True, exist_ok=True)
    temporary = archive.with_suffix('.tmp')
    paths = [home/'caches/modules-2/files-2.1', home/'olo-toolgate-bootstrap']
    paths += sorted((home/'caches/modules-2').glob('metadata-*'))
    def completed(info):
        name = Path(info.name).name
        if (not (info.isfile() or info.isdir()) or name.endswith(('.lock', '.part'))
                or '.part-' in name or name == 'gc.properties'
                or info.name.startswith('olo-toolgate-bootstrap/') and name.endswith('.zip')):
            return None
        return info
    try:
        with tarfile.open(temporary, 'w:gz') as bundle:
            for path in paths:
                if path.is_dir() and not path.is_symlink():
                    bundle.add(path, arcname=path.relative_to(home).as_posix(), filter=completed)
        temporary.replace(archive)
    finally:
        temporary.unlink(missing_ok=True)
    receipt = dict(schemaVersion=1, revision=revision(), runId=os.environ.get('GITHUB_RUN_ID', ''),
                   archiveSha256=digest(archive))
    (output/'java-dependency-seed.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')


def verify(directory):
    directory = Path(directory)
    receipt = json.loads((directory/'java-dependency-seed.json').read_text(encoding='utf-8'))
    if (receipt.get('schemaVersion') != 1 or receipt.get('revision') != revision()
            or receipt.get('runId') != os.environ.get('GITHUB_RUN_ID', '')
            or receipt.get('archiveSha256') != digest(directory/'trigger-package-sdk/gradle-cache.tar.gz')):
        raise ValueError('Java dependency checkpoint differs from this run/source or its archive bytes changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('create', 'verify'))
    parser.add_argument('--home', type=Path)
    parser.add_argument('--directory', type=Path, default=ROOT/'build')
    args = parser.parse_args()
    if args.operation == 'create':
        if args.home is None: parser.error('create requires --home')
        create(args.home, args.directory)
    else:
        verify(args.directory)
