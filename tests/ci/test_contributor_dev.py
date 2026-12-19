# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Contributor startup fails visibly and retains installation state on errors."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.dev import manage


class ContributorDevTests(unittest.TestCase):
    def installation(self, directory, services=None):
        path = Path(directory) / 'state/compose.json'
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({'services': services or {
            'quickstart': {'image': 'owned-quickstart:source'}, 'device': {}, 'langgraph': {}}}), encoding='utf-8')
        return path

    def test_failed_build_does_not_report_ready_or_attempt_recovery(self):
        output = io.StringIO()
        with patch.object(manage, 'stack', side_effect=subprocess.CalledProcessError(1, ['docker', 'build'])) as stack, \
                patch.object(manage, 'run') as run, contextlib.redirect_stdout(output):
            with self.assertRaises(subprocess.CalledProcessError):
                manage.main(['start'])
        stack.assert_called_once_with('start')
        run.assert_not_called()
        self.assertNotIn('ToolGate is ready:', output.getvalue())

    def test_failed_health_gate_retains_state_without_reset_or_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.installation(directory)
            before = path.read_bytes()
            with patch.object(manage, 'INSTALLATION', Path(directory)), patch.object(manage, 'stack'), \
                    patch.object(manage, 'run', side_effect=subprocess.CalledProcessError(1, ['docker', 'compose'])) as run, \
                    patch.object(manage.urllib.request, 'build_opener') as opener:
                with self.assertRaises(subprocess.CalledProcessError):
                    manage.main(['start'])
            self.assertEqual(before, path.read_bytes())
            self.assertEqual(1, run.call_count)
            opener.assert_not_called()

    def test_unsupported_composition_is_preserved_and_never_stopped(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.installation(directory, {'obsolete': {}})
            before = path.read_bytes()
            with patch.object(manage, 'INSTALLATION', Path(directory)), patch.object(manage, 'stack') as stack:
                with self.assertRaisesRegex(ValueError, 'Unsupported'):
                    manage.main(['stop'])
            self.assertEqual(before, path.read_bytes())
            stack.assert_not_called()

    def test_stop_before_first_start_needs_no_docker_and_creates_no_state(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(manage, 'INSTALLATION', Path(directory)), patch.object(manage, 'run') as run:
                manage.main(['stop'])
            run.assert_not_called()
            self.assertEqual([], list(Path(directory).iterdir()))

    def test_check_uses_disposable_gateway_gate_without_changing_installation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.installation(directory)
            before = path.read_bytes()
            with patch.object(manage, 'INSTALLATION', Path(directory)), patch.object(manage, 'run') as run:
                manage.main(['check'])
            self.assertEqual(2, run.call_count)
            self.assertEqual(['node', str(manage.ROOT / 'tools/dev/browser-check.mjs')], run.call_args_list[0].args[0])
            self.assertIn('--hello-world-only', run.call_args.args[0])
            self.assertIn('owned-quickstart:source', run.call_args.args[0])
            self.assertEqual(before, path.read_bytes())

    def test_failed_browser_check_stops_before_effect_qualification(self):
        with tempfile.TemporaryDirectory() as directory:
            self.installation(directory)
            with patch.object(manage, 'INSTALLATION', Path(directory)), \
                    patch.object(manage, 'run', side_effect=subprocess.CalledProcessError(1, ['node'])) as run:
                with self.assertRaises(subprocess.CalledProcessError):
                    manage.main(['check'])
            self.assertEqual(1, run.call_count)

    def test_inherited_installation_selection_cannot_target_another_stack(self):
        with patch.dict(manage.os.environ, {'OLO_STACK_HOME': '/foreign', 'OLO_STACK_PROJECT': 'foreign',
                                           'OLO_STACK_IMAGE_MODE': 'published'}):
            selected = manage.environment()
            self.assertEqual(str(manage.INSTALLATION), selected['OLO_STACK_HOME'])
            self.assertEqual('toolgate-contributor', selected['OLO_STACK_PROJECT'])
            self.assertEqual('source', selected['OLO_STACK_IMAGE_MODE'])
            self.assertEqual('/foreign', manage.os.environ['OLO_STACK_HOME'])


if __name__ == '__main__':
    unittest.main()
