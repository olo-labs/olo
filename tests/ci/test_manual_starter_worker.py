# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Manual release packaging retains and inherits one verified worker candidate."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.release import manual_development as manual
from tools.release.bundle import checksum_assets


class ManualStarterWorkerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.output = Path(temporary.name)
        self.assets = self.output/'assets'
        self.assets.mkdir()
        self.pin = 'sha256:'+'a'*64
        for name, value in [('OUTPUT', self.output), ('ASSETS', self.assets)]:
            patcher = patch.object(manual, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = patch.dict(os.environ, TOOLGATE_JVM_IMAGE_DIGEST='obsolete-input')
        patcher.start()
        self.addCleanup(patcher.stop)

    def produce(self, directory):
        directory.mkdir()
        (directory/'jvm-worker.oci.tar').write_bytes(b'exact candidate archive')
        (directory/'image.json').write_text(json.dumps(dict(
            imageDigest=self.pin, qualification='not-qualified')), encoding='utf-8')
        return self.pin

    def test_verified_producer_bytes_are_retained_checksummed_and_exported(self):
        with patch.object(manual.starter_jvm_image, 'build', side_effect=self.produce) as build:
            manual.prepare_starter_worker()
        build.assert_called_once_with(self.output/'starter-jvm')
        self.assertEqual(self.pin, os.environ['TOOLGATE_JVM_IMAGE_DIGEST'])
        self.assertEqual(b'exact candidate archive', (self.assets/'jvm-worker.oci.tar').read_bytes())
        self.assertEqual((self.output/'starter-jvm/image.json').read_bytes(),
                         (self.assets/'starter-jvm-image.json').read_bytes())
        checksum_assets(self.assets)
        checksums = (self.assets/'SHA256SUMS').read_text()
        self.assertIn('jvm-worker.oci.tar', checksums)
        self.assertIn('starter-jvm-image.json', checksums)

    def test_invalid_worker_aborts_before_packaging_or_overriding_the_pin(self):
        with patch.object(manual, 'metadata', return_value={}), \
                patch.object(manual.starter_jvm_image, 'build', side_effect=ValueError('invalid OCI')), \
                patch.object(manual, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'invalid OCI'):
                manual.build()
        run.assert_not_called()
        self.assertEqual('obsolete-input', os.environ['TOOLGATE_JVM_IMAGE_DIGEST'])
        self.assertEqual([], list(self.assets.iterdir()))

    def test_build_exports_the_pin_before_starting_child_builds(self):
        def child(*args, **kwargs):
            self.assertEqual(self.pin, os.environ['TOOLGATE_JVM_IMAGE_DIGEST'])
            raise RuntimeError('first child reached')

        info = dict(binaryVersion='1.0.0-dev.99', commit='b'*40)
        with patch.object(manual, 'metadata', return_value=info), \
                patch.object(manual.starter_jvm_image, 'build', side_effect=self.produce), \
                patch.dict(os.environ, GITHUB_RUN_NUMBER='99'), \
                patch.object(manual, 'run', side_effect=child):
            with self.assertRaisesRegex(RuntimeError, 'first child reached'):
                manual.build()


if __name__ == '__main__':
    unittest.main()
