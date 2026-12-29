# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Core MCP dependency reuse must preserve pinned builds and all qualification gates."""
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]


class CoreMcpCacheTests(unittest.TestCase):
    def setUp(self):
        self.job = yaml.safe_load((ROOT/'.github/workflows/foundation.yml').read_text(encoding='utf-8'))['jobs']['core-mcp']
        self.steps = self.job['steps']
        self.restore = next(step for step in self.steps if step.get('id') == 'java-downloads')
        self.save = next(step for step in self.steps if step.get('name') == 'Save Java dependency downloads')

    def test_cache_contains_only_downloads_and_resolution_metadata(self):
        self.assertTrue(self.job['env']['GRADLE_USER_HOME'].endswith('/.dev/core-mcp-gradle'))
        for step in (self.restore, self.save):
            self.assertEqual(step['uses'], './.github/actions/java-dependency-cache')
            self.assertEqual(step['with']['gradle-home'], '${{ env.GRADLE_USER_HOME }}')
        self.assertEqual(self.restore['with']['seed'], 'true')
        self.assertIn('trigger-package-sdk', self.job['needs'])

    def test_cache_key_tracks_pins_before_build_version_stamping(self):
        self.assertEqual(self.restore['with']['scope'], 'foundation-core-mcp')
        self.assertEqual(self.save['with']['scope'], self.restore['with']['scope'])
        self.assertEqual(self.save['with']['key'], '${{ steps.java-downloads.outputs.key }}')
        stamp = next(step for step in self.steps if step.get('name') == 'Derive build versions from version.json')
        self.assertLess(self.steps.index(self.restore), self.steps.index(stamp))

    def test_cache_hit_and_miss_keep_checks_and_preserve_downloads_on_failure(self):
        build = next(step for step in self.steps if step.get('name') == 'Build configured core MCP packages')
        profiles = next(step for step in self.steps if step.get('name') == 'Build versioned profiles including their tool and trigger archives')
        for step in (build, profiles):
            self.assertNotIn('if', step)
            self.assertNotIn('continue-on-error', step)
        for gate in ('core-mcp/test_build.py', 'core-mcp/build.py --cli', ':control-plane:sdkWorkerTest',
                     'unittest discover -s tool-sdk/python-sdk/tests'):
            self.assertIn(gate, build['run'])
        self.assertNotIn('--without-tests', build['run'])
        self.assertIn('test_profiles.py', profiles['run'])
        self.assertIn('profilesBuiltAcceptance.test.ts', profiles['run'])
        self.assertLess(self.steps.index(profiles), self.steps.index(self.save))
        self.assertIn('always()', self.save['if'])
        self.assertIn('!inputs.development_source', self.save['if'])
        self.assertIn('inputs.source_sha == github.sha', self.save['if'])

    def test_sdk_worker_keeps_bounded_metadata_recovery_and_failure_diagnostics(self):
        build = next(step for step in self.steps if step.get('name') == 'Build configured core MCP packages')
        command = next(line for line in build['run'].splitlines() if ':control-plane:sdkWorkerTest' in line)
        self.assertIn('TOOLGATE_CLI="$PWD/target/debug/toolgate"', command)
        self.assertIn('python tools/ci/gradle_build.py --log-directory build/ci/gradle/core-mcp-sdk-worker -- ./gradlew', command)
        self.assertNotIn('continue-on-error', build)
        diagnostic = next(step for step in self.steps if step.get('name') == 'Retain Core MCP Gradle resolution diagnostics')
        self.assertEqual('always()', diagnostic['if'])
        self.assertEqual('build/ci/gradle/core-mcp-sdk-worker/', diagnostic['with']['path'])
        self.assertTrue(diagnostic['uses'].startswith('actions/upload-artifact@'))


if __name__ == '__main__':
    unittest.main()
