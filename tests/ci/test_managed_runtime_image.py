# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.ci import managed_runtime_image as runtime


class ManagedRuntimeImageTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.broker = self.root/'broker'
        self.broker.mkdir()
        self.output = self.root/'runtime'
        self.binary = self.broker/'olo-toolgate-tool-host'
        self.binary.write_bytes(b'current static binary')
        archive = self.broker/'broker.oci.tar'
        archive.write_bytes(b'broker OCI bytes')
        self.revision = 'c'*40
        self.broker_pin = 'sha256:'+'a'*64
        self.runtime_pin = 'sha256:'+'b'*64
        report = dict(revision=self.revision, binarySha256=runtime.sha(self.binary),
                      archiveSha256=runtime.sha(archive), image='localhost/broker@'+self.broker_pin)
        (self.broker/'image.json').write_text(json.dumps(report))
        for patcher in (patch.object(runtime.sys, 'platform', 'linux'),
                        patch.object(runtime.os, 'geteuid', return_value=1000, create=True),
                        patch.object(runtime, 'image_digest', side_effect=lambda p:
                            self.broker_pin if p.name == 'broker.oci.tar' else self.runtime_pin)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def query(self, command, **kwargs):
        if 'info' in command:
            return json.dumps(dict(host=dict(security=dict(rootless=True), serviceIsRemote=False))).encode()
        if 'rev-parse' in command: return self.revision
        if 'inspect' in command: return json.dumps([dict(Digest=self.runtime_pin)])
        if 'pull' in command: return 'd'*64+'\n'
        raise AssertionError(command)

    def test_build_uses_retained_binary_and_exports_candidate_without_qualification_claim(self):
        copied = []
        def execute(command, **kwargs):
            if 'build' in command:
                context = Path(command[-1])
                copied.append((context/'olo-toolgate-tool-host').read_bytes())
                self.assertIn('TOOL_HOST_SHA256='+runtime.sha(self.binary), command)
            elif 'save' in command:
                Path(command[command.index('--output')+1]).write_bytes(b'exported runtime OCI bytes')
        with patch.object(runtime.subprocess, 'check_output', side_effect=self.query), \
                patch.object(runtime.subprocess, 'run', side_effect=execute):
            runtime.build(self.broker, self.output, engine=str(self.root/'podman'))
        self.assertEqual([self.binary.read_bytes()], copied)
        report = json.loads((self.output/'image.json').read_text())
        self.assertEqual(self.runtime_pin, report['imageDigest'])
        self.assertEqual('not-qualified', report['qualification'])
        self.assertEqual(runtime.sha(self.output/'tool-host.oci.tar'), report['archiveSha256'])

    def test_tampered_retained_binary_never_reaches_the_builder(self):
        self.binary.write_bytes(b'substituted binary')
        with patch.object(runtime.subprocess, 'check_output', side_effect=self.query), \
                patch.object(runtime.subprocess, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'retained current-source'):
                runtime.build(self.broker, self.output, engine=str(self.root/'podman'))
        run.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_remote_engine_is_refused_before_build(self):
        info = json.dumps(dict(host=dict(security=dict(rootless=True), serviceIsRemote=True))).encode()
        with patch.object(runtime.subprocess, 'check_output', return_value=info), \
                patch.object(runtime.subprocess, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'local rootless'):
                runtime.build(self.broker, self.output, engine=str(self.root/'podman'))
        run.assert_not_called()


if __name__ == '__main__': unittest.main()
