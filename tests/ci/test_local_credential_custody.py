# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Actual POSIX custody modes; no encrypted-at-rest or compromised-host claim."""
import importlib.util
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@unittest.skipUnless(os.name == 'posix', 'Actual POSIX permission check; run in Linux')
class LocalCredentialCustodyTests(unittest.TestCase):
    def test_workflow_secret_replacement_stays_private_with_permissive_umask(self):
        installation = load('custody_installation', 'apps/quickstart/workflow_installation.py')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'runtime' / 'worker.token'
            previous = os.umask(0)
            try:
                installation.private(path, 'fictional-first', uid=os.getuid())
                installation.private(path, 'fictional-current', uid=os.getuid())
            finally:
                os.umask(previous)
            self.assertEqual('fictional-current', path.read_text())
            self.assertEqual(0o700, stat.S_IMODE(path.parent.stat().st_mode))
            self.assertEqual(0o600, stat.S_IMODE(path.stat().st_mode))
            self.assertEqual(os.getuid(), path.stat().st_uid)
            self.assertEqual([path], list(path.parent.iterdir()))

    @unittest.skipUnless(hasattr(os, 'getuid') and os.getuid() == 0, 'Provider provisioning requires root')
    def test_demo_provider_only_makes_its_public_ca_readable(self):
        provider = load('custody_provider', 'tools/workflows/demo_provider.py')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'provider'
            with patch.object(provider, 'ROOT', root):
                provider.initialize()
            self.assertEqual(0o700, stat.S_IMODE(root.stat().st_mode))
            self.assertEqual(65532, root.stat().st_uid)
            for name in ('server.key', 'token', 'server.crt'):
                self.assertEqual(0o600, stat.S_IMODE((root / name).stat().st_mode))
                self.assertEqual(65532, (root / name).stat().st_uid)
            self.assertEqual(0o644, stat.S_IMODE((root / 'ca.crt').stat().st_mode))
            self.assertTrue((root / 'ca.crt').read_bytes().startswith(b'-----BEGIN CERTIFICATE-----'))
