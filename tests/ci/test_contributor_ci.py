# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Keep contributor build/test coverage fork-only and shared with upstream."""
from pathlib import Path
import unittest
from tests.ci.native_matrix import default_rows

from tools.ci import local


ROOT = Path(__file__).resolve().parents[2]
FORK_ONLY = ("github.event.repository.fork == true && "
             "github.repository_owner != 'olo-labs' && !github.event.deleted")


class ContributorCiTests(unittest.TestCase):
    def setUp(self):
        self.workflows = local.load_workflows()
        self.workflow = self.workflows['fork-ci']
        self.jobs = self.workflow['jobs']

    def test_every_push_job_excludes_upstream_non_forks_and_deletions(self):
        self.assertEqual(self.workflow['on'], {'push': {'branches': ['**']}})
        self.assertEqual(self.workflow['permissions'],
                         {'contents': 'read', 'pull-requests': 'read', 'actions': 'write', 'checks': 'read'})
        for name, job in self.jobs.items():
            with self.subTest(job=name):
                self.assertEqual(job['if'], FORK_ONLY)
                for field in ('environment', 'secrets', 'continue-on-error'):
                    self.assertNotIn(field, job)

    def test_all_build_test_stages_use_current_shared_workflows(self):
        expected = {
            'preflight': {'uses': './.github/workflows/preflight.yml',
                          'with': {'shared_checks': True}},
            'build-and-unit-tests': {'needs': 'preflight',
                                     'uses': './.github/workflows/foundation.yml'},
            'native-build-and-unit-tests': {
                'needs': 'build-and-unit-tests',
                'uses': './.github/workflows/client.yml',
                'with': {'shared_checks': True, 'run_tests': True}},
        }
        self.assertEqual(set(self.jobs), {'checks', *expected})
        for name, fields in expected.items():
            if name in ('build-and-unit-tests', 'native-build-and-unit-tests'):
                fields['permissions'] = {'contents': 'write', 'pull-requests': 'read',
                                         'actions': 'write', 'checks': 'read'}
            with self.subTest(job=name):
                self.assertEqual(self.jobs[name], dict(fields, **{'if': FORK_ONLY}))
        inventory = {row['id']: row for row in local.inventory(self.workflows)}
        for name in expected:
            self.assertEqual(inventory['fork-ci.'+name]['kind'], 'reusable')

    def test_focused_checks_run_discovery_regressions_for_every_changed_path(self):
        steps = self.jobs['checks']['steps']
        command = 'python3 -m unittest discover -s tests/ci -p test_java_example_discovery.py -v'
        discovery = next(step for step in steps if step.get('run') == command)
        self.assertNotIn('if', discovery)
        self.assertNotIn('continue-on-error', discovery)
        self.assertLess(steps.index(discovery), next(index for index, step in enumerate(steps)
                                                   if step.get('id') == 'java'))

    def test_java_changes_validate_root_configuration_before_sdk_publication(self):
        steps = self.jobs['checks']['steps']
        gate = next(step for step in steps if step.get('name') == 'Validate root Gradle configuration and plugin resolution')
        self.assertEqual(gate['if'], "steps.java.outputs.run == 'true'")
        self.assertNotIn('continue-on-error', gate)
        self.assertNotIn('working-directory', gate)
        self.assertEqual(gate['run'], 'python3 tools/ci/gradle_build.py --log-directory '
                         'build/ci/gradle/contribution-configuration -- ./gradlew '
                         '--no-daemon --no-configuration-cache help')
        self.assertLess(next(index for index, step in enumerate(steps)
                             if step.get('run') == 'python3 tools/ci/select_java.py'), steps.index(gate))
        self.assertLess(steps.index(gate), next(index for index, step in enumerate(steps)
                                               if 'publishJavaSdkToMavenLocal' in step.get('run', '')))

    def test_reused_foundation_preserves_component_and_sdk_suites(self):
        jobs = self.workflows['foundation']['jobs']
        for component in ('python', 'ui', 'rust', 'java', 'examples', 'core-mcp',
                          'trigger-package-tests', 'python-sdk', 'dotnet-sdk'):
            with self.subTest(component=component):
                self.assertIn(component, jobs['check']['needs'])
        commands = '\n'.join(step.get('run', '') for step in jobs['python']['steps'])
        self.assertIn('python tools/check.py --ci-common --ci-part python', commands)
        # This entry point includes standalone runtime and Quickstart unit suites.
        checker = (ROOT/'tools/check.py').read_text(encoding='utf-8')
        self.assertIn("python('tools/workflows/check.py')", checker)
        self.assertIn("'-s','tests/quickstart'", checker)

    def test_native_coverage_keeps_all_six_platforms_and_reports_all_failures(self):
        native = self.workflows['client']['jobs']['native']
        targets = default_rows(native) + self.workflows['client']['jobs']['native-macos']['strategy']['matrix']['include']
        self.assertEqual(len(targets), 6)
        self.assertEqual({entry['target'] for entry in targets}, {
            'x86_64-unknown-linux-gnu', 'aarch64-unknown-linux-gnu',
            'x86_64-pc-windows-msvc', 'aarch64-pc-windows-msvc',
            'x86_64-apple-darwin', 'aarch64-apple-darwin'})
        self.assertFalse(native['strategy']['fail-fast'])

    def test_contributor_rust_gate_requires_unit_and_live_jvm_containment_checks(self):
        rust = self.workflows['foundation']['jobs']['rust']
        self.assertIn('rust', self.workflows['foundation']['jobs']['check']['needs'])
        self.assertIn('starter-jvm', rust['needs'])
        self.assertNotIn('continue-on-error', rust)
        for name, command in (
                ('Rust format, tests and clippy', 'tools/check.py --ci-common --ci-part rust'),
                ('Rootless OCI worker containment', '--jvm-image')):
            step = next(step for step in rust['steps'] if step.get('name') == name)
            self.assertIn(command, step['run'])
            self.assertNotIn('if', step)
            self.assertNotIn('continue-on-error', step)
        self.assertIn('--jvm-samples', step['run'])

    def test_contributor_gate_executes_native_business_dependency_regressions(self):
        python = self.workflows['foundation']['jobs']['python']
        gate = next(step for step in python['steps']
                    if step.get('name') == 'Business processor native dependency and OCR regressions')
        self.assertNotIn('if', gate)
        self.assertNotIn('continue-on-error', gate)
        self.assertIn('docker build -f bot/business/Dockerfile', gate['run'])
        self.assertIn('OLO_BUSINESS_SCAN_ACCEPTANCE=1', gate['run'])
        self.assertIn('OMP_THREAD_LIMIT=1', gate['run'])
        self.assertIn('tests.ci.test_business_scans -v', gate['run'])
        self.assertIn('--network=none', gate['run'])


if __name__ == '__main__':
    unittest.main()
