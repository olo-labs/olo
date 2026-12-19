# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Current, non-exempt SDK pins must exclude the Windows cross-spawn advisory."""
import json
from pathlib import Path
import unittest
import yaml

from tools import source_scan

ROOT = Path(__file__).resolve().parents[2]
LOCK = 'tool-sdk/spec/sdk-compat/2026-10-10/pins/typescript/package-lock.json'


class SdkPinSecurityTests(unittest.TestCase):
    def test_every_resolved_cross_spawn_uses_the_patched_supported_major(self):
        packages = json.loads((ROOT / LOCK).read_text(encoding='utf-8'))['packages']
        versions = [value['version'] for name, value in packages.items()
                    if name == 'node_modules/cross-spawn' or name.endswith('/node_modules/cross-spawn')]
        self.assertTrue(versions, 'The resolved MCP client dependency must remain in the audit inventory')
        for version in versions:
            with self.subTest(version=version):
                major, minor, patch = map(int, version.split('.'))
                self.assertEqual(7, major)
                self.assertGreaterEqual((minor, patch), (1, 0), 'CVE-2026-137199 / GHSA-ghv9-86vm-4v8m')

    def test_current_typescript_lock_remains_blocking_and_is_not_a_historical_exemption(self):
        self.assertNotIn(LOCK, source_scan.FROZEN_MANIFESTS)
        result = dict(Target=LOCK, Vulnerabilities=[dict(VulnerabilityID='CVE-2026-137199', Severity='CRITICAL')])
        blocking, historical = source_scan.split_findings(dict(SchemaVersion=2, Results=[result]), set())
        self.assertEqual(1, len(blocking))
        self.assertEqual(LOCK, blocking[0]['Target'])
        self.assertEqual(result['Vulnerabilities'], blocking[0]['Vulnerabilities'])
        self.assertEqual([], historical)

    def test_windows_ci_executes_the_real_batch_argument_regressions(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/foundation.yml').read_text(encoding='utf-8'))
        steps = workflow['jobs']['python-sdk']['steps']
        checks = [step for step in steps if 'node --test tests/security/cross_spawn_windows.cjs' in step.get('run', '')]
        self.assertEqual(1, len(checks), 'The Windows behavioral tests must run in the existing Windows matrix')
        check = checks[0]
        self.assertIn("runner.os == 'Windows'", check.get('if', ''))
        self.assertIn('npm.cmd ci --ignore-scripts', check['run'])
        self.assertIn('--prefix tool-sdk/spec/sdk-compat/2026-10-10/pins/typescript', check['run'])
        self.assertNotIn('continue-on-error', check)
        setup = [step for step in steps[:steps.index(check)] if step.get('uses', '').startswith('actions/setup-node@')]
        self.assertTrue(setup)
        self.assertEqual('22', setup[-1]['with']['node-version'])


if __name__ == '__main__':
    unittest.main()
