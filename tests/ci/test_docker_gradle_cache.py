# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Opt-in real BuildKit transfer qualification using an isolated cache-mount ID."""
import os
from pathlib import Path
import tempfile
import unittest
import uuid

from tools.ci import docker_gradle_cache as cache


@unittest.skipUnless(os.environ.get('TOOLGATE_DOCKER_CACHE_TEST') == '1', 'requires explicit Docker qualification')
class DockerGradleCacheTests(unittest.TestCase):
    def test_restore_export_and_updated_export_preserve_only_reusable_downloads(self):
        mount = 'toolgate-cache-test-'+uuid.uuid4().hex
        with tempfile.TemporaryDirectory(dir=cache.ROOT/'build') as directory:
            root = Path(directory)
            seed = root/'seed'
            files = {
                'caches/modules-2/files-2.1/example/first/1/hash/first-1.jar': b'first artifact',
                'caches/modules-2/files-2.1/example/data/1/hash/data-1.zip': b'zip dependency',
                'caches/modules-2/metadata-2.107/descriptors/example.bin': b'metadata',
                'olo-toolgate-bootstrap/gradle-test/bin/gradle': b'bootstrap',
                'olo-toolgate-bootstrap/gradle-test-bin.zip': b'redundant archive',
                'olo-toolgate-bootstrap/download.part-1': b'incomplete download',
                'caches/modules-2/modules-2.lock': b'lock',
                'gradle.properties': b'private configuration',
                'init.d/user.gradle': b'private init',
            }
            for name, content in files.items():
                path = seed/name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            cache.transfer('restore', seed, cache_id=mount)
            exported = root/'exported'
            cache.transfer('save', exported, cache_id=mount)
            expected = {name: value for name, value in files.items()
                        if name.startswith(('caches/modules-2/files-2.1/', 'caches/modules-2/metadata-',
                                            'olo-toolgate-bootstrap/gradle-test/bin/'))}
            actual = {path.relative_to(exported).as_posix(): path.read_bytes()
                      for path in exported.rglob('*') if path.is_file()}
            self.assertEqual(expected, actual)
            # A second transfer with identical Dockerfile/context must still run
            # and export newly completed downloads from the mount.
            extra = seed/'caches/modules-2/files-2.1/example/second/1/hash/second-1.jar'
            extra.parent.mkdir(parents=True)
            extra.write_bytes(b'new artifact')
            metadata = seed/'caches/modules-2/metadata-2.107/descriptors/example.bin'
            metadata.write_bytes(b'unrelated producer metadata')
            (metadata.parent/'new.bin').write_bytes(b'do not merge into the existing store')
            cache.transfer('restore', seed, cache_id=mount)
            cache.transfer('save', exported, cache_id=mount)
            self.assertEqual(b'new artifact', (exported/extra.relative_to(seed)).read_bytes())
            self.assertEqual(b'metadata', (exported/metadata.relative_to(seed)).read_bytes())
            self.assertFalse((exported/metadata.relative_to(seed)).with_name('new.bin').exists())
            other = root/'other-mount'
            cache.transfer('save', other, cache_id=mount+'-other')
            self.assertFalse(any(path.is_file() for path in other.rglob('*')))


if __name__ == '__main__':
    unittest.main()
