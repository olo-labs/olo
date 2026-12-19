# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""License evidence reuses successful POM downloads, never HTTP failures or policy decisions."""
import io
import os
from pathlib import Path
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

from tools import dependency_licenses as licenses

POM = b'<project><licenses><license><name>Apache-2.0</name></license></licenses></project>'


class MavenMetadataCacheTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.gradle = self.root/'gradle'
        root = patch.object(licenses, 'ROOT', self.root)
        root.start()
        self.addCleanup(root.stop)
        environment = patch.dict(os.environ, GRADLE_USER_HOME=str(self.gradle))
        environment.start()
        self.addCleanup(environment.stop)

    def test_first_download_is_saved_before_an_unrelated_dependency_fails(self):
        failure = urllib.error.HTTPError('https://repo.maven.apache.org/', 429, 'limited', {}, io.BytesIO())
        with patch.object(licenses, 'metadata_bytes', side_effect=[POM, failure]) as fetch:
            self.assertEqual('Apache-2.0', licenses.maven_license('example', 'first', '1.0', {}))
            with self.assertRaises(urllib.error.HTTPError):
                licenses.maven_license('example', 'second', '1.0', {})
            # A new audit invocation reads the saved POM without contacting Central.
            self.assertEqual('Apache-2.0', licenses.maven_license('example', 'first', '1.0', {}))
            self.assertEqual(2, fetch.call_count)
        self.assertEqual(1, len(list((self.root/'.dev/dependency-metadata/maven').glob('*.pom'))))
        self.assertFalse(list(self.root.rglob('*.tmp')))

    def test_prepared_gradle_poms_are_reused_without_network(self):
        pom = self.gradle/'caches/modules-2/files-2.1/example/first/1.0/hash/first-1.0.pom'
        pom.parent.mkdir(parents=True)
        pom.write_bytes(POM)
        with patch.object(licenses, 'metadata_bytes', side_effect=AssertionError('network requested')):
            self.assertEqual('Apache-2.0', licenses.maven_license('example', 'first', '1.0', {}))

    def test_invalid_download_is_not_cached_and_cached_license_is_still_checked(self):
        with patch.object(licenses, 'metadata_bytes', return_value=b'not XML'), self.assertRaises(licenses.ET.ParseError):
            licenses.maven_pom('example', 'first', '1.0')
        self.assertFalse((self.root/'.dev/dependency-metadata').exists())
        with patch.object(licenses, 'metadata_bytes', return_value=POM.replace(b'Apache-2.0', b'Unknown license')) as fetch:
            for _ in range(2):
                with self.assertRaisesRegex(ValueError, 'Maven license requires review'):
                    licenses.maven_license('example', 'first', '1.0', {})
            fetch.assert_called_once()

    def test_parent_evidence_is_cached_but_mutable_snapshots_are_not(self):
        child = b'<project><parent><groupId>example</groupId><artifactId>parent</artifactId><version>1</version></parent></project>'
        with patch.object(licenses, 'metadata_bytes', side_effect=[child, POM]) as fetch:
            for _ in range(2):
                self.assertEqual('Apache-2.0', licenses.maven_license('example', 'child', '1', {}))
            self.assertEqual(2, fetch.call_count)
        with patch.object(licenses, 'metadata_bytes', return_value=POM) as fetch:
            for _ in range(2):
                licenses.maven_pom('example', 'first', '1-SNAPSHOT')
            self.assertEqual(2, fetch.call_count)


if __name__ == '__main__':
    unittest.main()
