# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Seed downloads add to a job cache without mixing independent metadata indexes."""
import io
import os
from pathlib import Path
import tarfile
import tempfile
import unittest

from tools.ci import gradle_cache_seed as cache


class GradleCacheSeedTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root/'source'
        self.target = self.root/'target'

    def write(self, home, name, value):
        path = home/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value)
        return path

    def test_cold_cache_gets_one_complete_metadata_store_and_bootstrap(self):
        metadata = 'caches/modules-2/metadata-2.107/module-metadata.bin'
        self.write(self.source, metadata, b'seed index')
        self.write(self.source, 'caches/modules-2/metadata-2.107/descriptors/module.bin', b'seed descriptor')
        launcher = self.write(self.source, 'olo-toolgate-bootstrap/gradle-test/bin/gradle', b'launcher')
        launcher.chmod(0o755)
        cache.seed(self.source, self.target)
        self.assertEqual(b'seed index', (self.target/metadata).read_bytes())
        self.assertEqual(b'seed descriptor', (self.target/'caches/modules-2/metadata-2.107/descriptors/module.bin').read_bytes())
        if os.name != 'nt':
            self.assertTrue(os.access(self.target/launcher.relative_to(self.source), os.X_OK))

    def test_warm_metadata_is_never_overlaid_even_with_missing_seed_index_files(self):
        metadata = 'caches/modules-2/metadata-2.107/'
        existing = {'module-metadata.bin': b'full job index', 'resource-at-url.bin': b'full job URLs',
                    'descriptors/old.bin': b'job descriptor'}
        for name, content in existing.items():
            self.write(self.target, metadata+name, content)
            self.write(self.source, metadata+name, b'different seed store')
        self.write(self.source, metadata+'module-artifact.bin', b'seed-only binary index')
        self.write(self.source, metadata+'descriptors/new.bin', b'seed-only descriptor')
        artifact = 'caches/modules-2/files-2.1/example/new/1/hash/new-1.jar'
        self.write(self.source, artifact, b'new download')
        cache.seed(self.source, self.target)
        actual = {path.relative_to(self.target/metadata).as_posix(): path.read_bytes()
                  for path in (self.target/metadata).rglob('*') if path.is_file()}
        self.assertEqual(existing, actual)
        self.assertEqual(b'new download', (self.target/artifact).read_bytes())

    def test_downloads_accumulate_and_existing_files_are_not_replaced(self):
        first = 'caches/modules-2/files-2.1/example/first/1/hash/first-1.jar'
        second = 'caches/modules-2/files-2.1/example/second/1/hash/second-1.jar'
        metadata = 'caches/modules-2/metadata-2.107/module-metadata.bin'
        self.write(self.source, first, b'first download')
        self.write(self.source, metadata, b'initial metadata')
        cache.seed(self.source, self.target)
        self.write(self.target, metadata, b'metadata updated by a later job')
        self.write(self.target, second, b'newly completed job download')
        self.write(self.source, first, b'seed must not replace an existing file')
        cache.seed(self.source, self.target)
        self.assertEqual(b'first download', (self.target/first).read_bytes())
        self.assertEqual(b'newly completed job download', (self.target/second).read_bytes())
        self.assertEqual(b'metadata updated by a later job', (self.target/metadata).read_bytes())

    def test_seed_excludes_user_configuration_and_incomplete_bootstrap_files(self):
        for name in ('gradle.properties', 'init.d/user.gradle', 'build/sdk-repo/tool.jar',
                     'caches/modules-2/modules-2.lock', 'olo-toolgate-bootstrap/download.part-1',
                     'olo-toolgate-bootstrap/gradle-test-bin.zip'):
            self.write(self.source, name, b'not reusable')
        data = 'caches/modules-2/files-2.1/example/data/1/hash/data-1.zip'
        self.write(self.source, data, b'ZIP dependency')
        cache.seed(self.source, self.target)
        actual = {path.relative_to(self.target).as_posix() for path in self.target.rglob('*') if path.is_file()}
        self.assertEqual({data}, actual)

    def test_archive_import_preserves_existing_metadata_in_each_target(self):
        metadata = 'caches/modules-2/metadata-2.107/module-metadata.bin'
        self.write(self.source, metadata, b'producer metadata')
        archive = self.root/'seed.tar.gz'
        with tarfile.open(archive, 'w:gz') as bundle:
            bundle.add(self.source, arcname='.')
        second = self.root/'second-target'
        self.write(self.target, metadata, b'job metadata')
        cache.seed_archive(archive, [self.target, second])
        self.assertEqual(b'job metadata', (self.target/metadata).read_bytes())
        self.assertEqual(b'producer metadata', (second/metadata).read_bytes())

    def test_archive_path_traversal_is_rejected_before_target_import(self):
        archive = self.root/'bad.tar.gz'
        with tarfile.open(archive, 'w:gz') as bundle:
            member = tarfile.TarInfo('../outside')
            member.size = 1
            bundle.addfile(member, io.BytesIO(b'x'))
        with self.assertRaises(tarfile.FilterError):
            cache.seed_archive(archive, [self.target])
        self.assertFalse(self.target.exists())
        self.assertFalse((self.root/'outside').exists())


if __name__ == '__main__':
    unittest.main()
