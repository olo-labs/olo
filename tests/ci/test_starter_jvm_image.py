# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import yaml
from tools.ci import starter_jvm_image as image


class StarterJvmImageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)

    def fixture(self, architecture='amd64', duplicate=False):
        config = json.dumps(dict(os='linux', architecture=architecture)).encode()
        config_hash = hashlib.sha256(config).hexdigest()
        manifest = json.dumps(dict(schemaVersion=2, config=dict(digest='sha256:' + config_hash), layers=[])).encode()
        manifest_hash = hashlib.sha256(manifest).hexdigest()
        index = dict(schemaVersion=2, manifests=[dict(digest='sha256:' + manifest_hash, size=len(manifest),
                     mediaType='application/vnd.oci.image.manifest.v1+json')])
        entries = {'oci-layout': b'{"imageLayoutVersion":"1.0.0"}',
                   'index.json': json.dumps(index).encode(),
                   'blobs/sha256/' + manifest_hash: manifest, 'blobs/sha256/' + config_hash: config}
        with tarfile.open(self.directory / image.ARCHIVE, 'w:') as archive:
            for name, raw in list(entries.items()) + ([('index.json', entries['index.json'])] if duplicate else []):
                member = tarfile.TarInfo(name);member.size = len(raw)
                archive.addfile(member, io.BytesIO(raw))
        report = dict(schemaVersion=1, revision=image.revision(), sources=image.source_identity(),
                      archive=image.ARCHIVE, archiveSha256=image.digest(self.directory / image.ARCHIVE),
                      imageDigest='sha256:' + manifest_hash, qualification='not-qualified')
        self.write_report(report)
        return report

    def write_report(self, report):
        (self.directory / 'image.json').write_text(json.dumps(report), encoding='utf-8')

    def test_verified_digest_is_the_actual_platform_manifest_not_the_archive_or_config(self):
        report = self.fixture()
        self.assertEqual(report['imageDigest'], image.verify(self.directory))
        self.assertNotEqual(report['archiveSha256'], report['imageDigest'])

    def test_runtime_requires_patched_glibc_before_dropping_privileges(self):
        recipe = (image.ROOT / image.SOURCES[0]).read_text()
        runtime = recipe.split('FROM ${JRE_IMAGE}\n', 1)[1]
        self.assertIn('APT::Update::Error-Mode=any', runtime)
        self.assertIn('--only-upgrade libc-bin libc6 locales', runtime)
        self.assertIn('for package in libc-bin libc6 locales; do', runtime)
        self.assertIn('dpkg --compare-versions "$(dpkg-query -W -f=\'${Version}\' "$package")" '
                      'ge 2.35-0ubuntu3.19 || exit 1', runtime)
        self.assertLess(runtime.index('ge 2.35-0ubuntu3.19'), runtime.index('USER 100:100'))
        self.assertIn('rm -rf /var/lib/apt/lists/*', runtime)

    def test_changed_archive_is_rejected_before_exporting_a_digest(self):
        self.fixture()
        with (self.directory / image.ARCHIVE).open('ab') as stream:
            stream.write(b'changed')
        with self.assertRaises(ValueError):image.verify(self.directory)

    def test_another_revision_source_pin_or_qualification_claim_is_rejected(self):
        for field, value in [('revision', '0' * 40), ('sources', {}), ('qualification', 'qualified'),
                             ('imageDigest', 'sha256:' + 'a' * 64), ('archive', '../other.tar')]:
            with self.subTest(field=field):
                report = self.fixture();report[field] = value;self.write_report(report)
                with self.assertRaises(ValueError):image.verify(self.directory)

    def test_wrong_platform_and_duplicate_archive_entries_are_rejected(self):
        for options in [dict(architecture='arm64'), dict(duplicate=True)]:
            with self.subTest(options=options):
                self.fixture(**options)
                with self.assertRaises(ValueError):image.verify(self.directory)

    def test_both_consumers_use_the_same_producing_job_and_archive(self):
        workflow = yaml.safe_load((image.ROOT / '.github/workflows/foundation.yml').read_text())['jobs']
        for name in ('examples', 'core-mcp'):
            with self.subTest(job=name):
                self.assertIn('starter-jvm', workflow[name]['needs'])
                steps = workflow[name]['steps']
                download = next(i for i, step in enumerate(steps)
                                if step.get('with', {}).get('name') == 'foundation-stage-starter-jvm')
                self.assertEqual('build/ci/starter-jvm', steps[download]['with']['path'])
                verify = next(i for i, step in enumerate(steps)
                              if 'starter_jvm_image.py verify --github-env' in step.get('run', ''))
                self.assertLess(download, verify)
        aggregate = workflow['check']['steps']
        packages = next(step for step in aggregate
                        if step.get('with', {}).get('name') == 'foundation-stage-tool-packages')
        self.assertEqual('.', packages['with']['path'])
        self.assertTrue(any(step.get('with', {}).get('name') == 'foundation-stage-starter-jvm'
                            for step in aggregate))

    def test_rootless_import_preserves_the_actual_manifest_and_refuses_remote_or_changed_images(self):
        report = self.fixture()
        for remote, imported_digest, accepted in ((False, report['imageDigest'], True),
                                                  (True, report['imageDigest'], False),
                                                  (False, 'sha256:' + 'f' * 64, False)):
            with self.subTest(remote=remote, imported_digest=imported_digest):
                calls = []
                def execute(arguments, **kwargs):
                    calls.append(arguments)
                    command = arguments[4:]
                    if command[0] == 'info':
                        return json.dumps({'host': {'security': {'rootless': True}, 'serviceIsRemote': remote}})
                    if command[0] == 'pull':return 'sha256:' + 'c' * 64
                    if command[0] == 'tag':return ''
                    if '--format={{.Digest}}' in command:return imported_digest
                    return '[]'
                reference_file = self.directory/'image-ref.txt'
                reference_file.unlink(missing_ok=True)
                with patch.object(image.os, 'geteuid', return_value=1000, create=True), \
                        patch.object(image.os, 'getuid', return_value=1000, create=True), \
                        patch.object(image.subprocess, 'check_output', side_effect=execute), \
                        patch.object(image, 'revision', return_value=report['revision']):
                    if accepted:
                        result = image.import_rootless(self.directory, str(self.directory/'podman'))
                        self.assertEqual('localhost/olo-toolgate-jvm-worker@' + report['imageDigest'], result)
                        self.assertEqual(result, reference_file.read_text().strip())
                    else:
                        with self.assertRaises(ValueError):image.import_rootless(self.directory, str(self.directory/'podman'))
                        self.assertFalse(reference_file.exists())
                    if remote:self.assertFalse(any('pull' in call for call in calls))

    def test_linux_containment_requires_the_shared_jvm_artifact_and_live_java_gate(self):
        job = yaml.safe_load((image.ROOT/'.github/workflows/foundation.yml').read_text())['jobs']['rust']
        self.assertIn('starter-jvm', job['needs'])
        script = '\n'.join(step.get('run', '') for step in job['steps'])
        self.assertIn('starter_jvm_image.py import', script)
        self.assertIn('--test jvm_sandbox', script)
        self.assertIn('--jvm-image "$(cat build/ci/starter-jvm/image-ref.txt)"', script)


if __name__ == '__main__':unittest.main()
