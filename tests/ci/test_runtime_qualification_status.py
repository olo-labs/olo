# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('qualification_status', ROOT/'apps/tool-host/packaging/runtime-container/qualification_status.py')
status = importlib.util.module_from_spec(spec)
spec.loader.exec_module(status)


@unittest.skipIf(os.name == 'nt', 'requires POSIX evidence permissions')
class QualificationStatusTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.proc = self.root/'proc'
        process = self.proc/'42'
        process.mkdir(parents=True)
        (process/'exe').write_bytes(b'actual running binary')
        (process/'stat').write_text('42 (name with ) parentheses) '+' '.join(['S']+['0']*18+['1234']))
        self.config = dict(control=dict(tenantId='tenant'),hostId='host',workDir=str(self.root/'work'),
                           limits=dict(maxConcurrent=2),sandbox=dict(cgroupParent='/dedicated',
                           pythonImage='python@sha256:python',jvmImage='java@sha256:java',brokerImage='broker@sha256:broker'))
        self.report = dict(schemaVersion=1,tier='OCI_SANDBOX',qualified=True,
            supervisor=dict(pid=42),supervisorStartTicks='1234',
            binarySha256='sha256:'+hashlib.sha256(b'actual running binary').hexdigest(),
            hostBinding='tenant:host',configuration=self.config['sandbox'],maxConcurrent=2,
            completedAtUnixMs=100,runtimes=[dict(runtimeId=name,workerImage=self.config['sandbox'][name+'Image'],
                brokerImage=self.config['sandbox']['brokerImage'],pairedCleanupConfirmed=True) for name in ('python','jvm')])
        directory = self.root/'work/qualifications'
        directory.mkdir(parents=True)
        self.path = directory/'qualification-42-test.json'
        self.write()

    def write(self):
        self.path.write_text(json.dumps(self.report))
        self.path.chmod(0o600)

    def query(self, command, **kwargs):
        return 'MainPID=42\nActiveState=active\nControlGroup=/dedicated\nDelegate=yes\nKillMode=control-group\nKillSignal=9\nSendSIGKILL=yes\n'

    def check(self):
        return status.qualification(self.config,proc=self.proc,query=self.query)

    def test_exact_live_binary_identity_configuration_and_cleanup(self):
        self.assertEqual(self.check()['jvmImageDigest'],'sha256:java')
        for field,value in [('hostBinding','foreign:host'),('binarySha256','foreign'),('maxConcurrent',3),('supervisorStartTicks','stale')]:
            with self.subTest(field=field):
                original=self.report[field]
                self.report[field]=value
                self.write()
                with self.assertRaises(ValueError): self.check()
                self.report[field]=original
        self.report['runtimes'][0]['pairedCleanupConfirmed']=False
        self.write()
        with self.assertRaises(ValueError): self.check()

    def test_public_evidence_or_ambiguous_live_reports_are_rejected(self):
        self.path.chmod(0o644)
        with self.assertRaises(ValueError): self.check()
        self.write()
        duplicate=self.path.with_name('qualification-42-duplicate.json')
        duplicate.write_bytes(self.path.read_bytes())
        duplicate.chmod(0o600)
        with self.assertRaises(ValueError): self.check()
