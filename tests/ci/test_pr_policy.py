# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
import copy
import json
import shlex
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys
import yaml
from tools.ci.pr_policy import check_paths
from tools.release import notes


class PullRequestPolicyTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.folder = self.root/'.changes/v0.1.0-beta.1'
        self.folder.mkdir(parents=True)
        (self.root/'.changes/config.json').write_text(json.dumps({'version': 'v0.1.0-beta.1'}))
        self.document = dict(schemaVersion=1, contributor=dict(name='Human contributor'),
                             changes=[dict(type='fixed', summary='Support OpenAI API responses.')])

    def write(self, document=None, name='1-human.yaml'):
        (self.folder/name).write_text(yaml.safe_dump(document or self.document), encoding='utf-8')

    def test_human_credit_and_ai_product_description_are_allowed(self):
        self.write()
        notes.load(self.root)
        check_paths(['CHANGELOG.md', 'apps/gateway/src/validation.rs'])

    def test_ai_filename_and_primary_attribution_are_rejected(self):
        self.write(name='3-OpenAI-Codex.yaml')
        with self.assertRaisesRegex(ValueError, 'AI identities'):
            notes.load(self.root)
        (self.folder/'3-OpenAI-Codex.yaml').unlink()
        for field, value in [('name', 'OpenAI Codex'), ('github', 'chatgpt')]:
            document = copy.deepcopy(self.document)
            document['contributor'][field] = value
            self.write(document)
            with self.assertRaisesRegex(ValueError, 'AI identities'):
                notes.load(self.root)

    def test_nested_ai_owner_reviewer_and_ticket_author_are_rejected(self):
        for change in [
                {'owners': [{'name': 'OpenAI Codex'}]},
                {'pullRequests': [{'number': 206, 'reviewers': [{'name': 'ChatGPT'}]}]},
                {'tickets': [{'system': 'github', 'id': '205', 'url': 'https://github.com/olo-labs/olo/issues/205',
                              'summaryAuthor': {'name': 'OpenAI Codex'}}]}]:
            document = copy.deepcopy(self.document)
            document['changes'][0].update(change)
            self.write(document)
            with self.assertRaisesRegex(ValueError, 'AI identities'):
                notes.load(self.root)

    def test_generated_notes_cannot_change_in_any_package(self):
        for path in ['RELEASE-NOTES.md', 'packages/contracts/php/RELEASE-NOTES.md']:
            with self.assertRaisesRegex(ValueError, 'only during release'):
                check_paths([path])

    def test_release_output_is_current_without_touching_source_snapshot(self):
        self.write()
        (self.root/'packages/contracts').mkdir(parents=True)
        (self.root/'VERSION').write_text('1.2.3\n')
        (self.root/'packages/contracts/VERSION').write_text('1.2.3\n')
        (self.root/'CHANGELOG.md').write_text('# Changelog\n\n- Current fix.\n')
        snapshot = self.root/'RELEASE-NOTES.md'
        snapshot.write_text('Old release snapshot\n')
        output = self.root/'build/release'
        notes.generate(self.root, output)
        rendered = (output/'RELEASE-NOTES.md').read_text(encoding='utf-8')
        self.assertIn('1.2.3 release notes', rendered)
        self.assertIn('Current fix.', rendered)
        self.assertEqual('Old release snapshot\n', snapshot.read_text(encoding='utf-8'))

    def test_pr_workflow_always_runs_read_only_and_checks_exact_commits(self):
        workflow = yaml.load((notes.ROOT/'.github/workflows/pr-policy.yml').read_text(encoding='utf-8'), Loader=yaml.BaseLoader)
        self.assertIn('pull_request', workflow['on'])
        self.assertNotIn('pull_request_target', workflow['on'])
        self.assertEqual({'contents': 'read'}, workflow['permissions'])
        steps = workflow['jobs']['contribution-policy']['steps']
        checkout = steps[0]['with']
        self.assertEqual('0', checkout['fetch-depth'])
        self.assertEqual('false', checkout['persist-credentials'])
        gate = next(step for step in steps if 'pr_policy.py --base' in step.get('run', ''))
        self.assertNotIn('if', gate)
        self.assertNotIn('continue-on-error', gate)
        preflight = yaml.load((notes.ROOT/'.github/workflows/preflight.yml').read_text(encoding='utf-8'), Loader=yaml.BaseLoader)
        regression = next(step for step in preflight['jobs']['metadata']['steps']
                          if step.get('name') == 'Verify CI regression tests')
        self.assertIn(regression, steps)
        quality = next(step for step in steps if step.get('run') == 'python tools/quality.py')
        self.assertNotIn('if', quality)
        self.assertNotIn('continue-on-error', quality)
        self.assertTrue(any(step.get('run') == 'python tools/workflows/bot_permissions.py --check'
                            for step in steps))
        self.assertTrue(any(step.get('run') == 'python tools/docs/check_links.py' for step in steps))

    def test_contribution_checks_configure_all_gradle_projects_on_every_pr(self):
        workflow = yaml.safe_load((notes.ROOT/'.github/workflows/pr-policy.yml').read_text())
        job = workflow['jobs']['contribution-policy']
        steps = job['steps']
        select = next(step for step in steps if step.get('run') == 'python tools/ci/select_java.py')
        gate = next(step for step in steps if step.get('name') == 'Validate root Gradle configuration and plugin resolution')
        self.assertNotIn('if', gate)
        self.assertNotIn('continue-on-error', gate)
        self.assertNotIn('working-directory', gate)
        self.assertNotIn('if', select)
        self.assertLess(steps.index(select), steps.index(gate))
        self.assertEqual(shlex.split(gate['run']), [
            'python', 'tools/ci/gradle_build.py', '--log-directory',
            'build/ci/gradle/contribution-configuration', '--', './gradlew',
            '--no-daemon', '--no-configuration-cache', 'help'])
        self.assertFalse(any('cache' in step.get('uses', '') for step in steps))
        self.assertLess(steps.index(gate), next(index for index, step in enumerate(steps)
                                               if step.get('name') == 'Verify CI regression tests'))

    def test_release_cli_generates_current_notes_from_another_directory(self):
        self.write()
        (self.root/'packages/contracts').mkdir(parents=True)
        (self.root/'VERSION').write_text('1.2.3\n')
        (self.root/'packages/contracts/VERSION').write_text('1.2.3\n')
        (self.root/'CHANGELOG.md').write_text('# Changelog\n\n- Current fix.\n')
        result = subprocess.run([sys.executable, str(notes.ROOT/'tools/release/notes.py'),
            '--source', str(self.root), '--output', str(self.root/'assets')],
            cwd=self.root, capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn('Current fix.', (self.root/'assets/RELEASE-NOTES.md').read_text(encoding='utf-8'))
