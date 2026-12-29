# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Add dependency seed files without replacing a job's binary resolution metadata."""
import argparse
from pathlib import Path
import shutil
import tarfile
import tempfile


def copy_missing(source, target):
    if not Path(target).exists():
        return shutil.copy2(source, target)
    return str(target)


def seed(source, target):
    source, target = Path(source), Path(target).expanduser()
    ignore = shutil.ignore_patterns('*.lock', 'gc.properties', '*.part', '*.part-*')
    for relative in ('caches/modules-2/files-2.1', 'olo-toolgate-bootstrap'):
        directory = source/relative
        if directory.is_dir():
            excluded = shutil.ignore_patterns('*.lock', 'gc.properties', '*.part', '*.part-*', '*.zip') if relative == 'olo-toolgate-bootstrap' else ignore
            shutil.copytree(directory, target/relative, dirs_exist_ok=True,
                            copy_function=copy_missing, ignore=excluded)
    # Each metadata-* directory is an opaque store with interdependent binary
    # indexes. Even "copy missing" within an existing store can mix two stores.
    for directory in sorted((source/'caches/modules-2').glob('metadata-*')):
        destination = target/'caches/modules-2'/directory.name
        if directory.is_dir() and not destination.exists():
            shutil.copytree(directory, destination, ignore=ignore)


def seed_archive(archive, targets):
    with tempfile.TemporaryDirectory(prefix='toolgate-dependency-seed-') as directory:
        with tarfile.open(archive, 'r:gz') as bundle:
            bundle.extractall(directory, filter='data')
        for target in targets:
            seed(directory, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--target', type=Path, action='append', required=True)
    arguments = parser.parse_args()
    seed_archive(arguments.archive, arguments.target)


if __name__ == '__main__':
    main()
