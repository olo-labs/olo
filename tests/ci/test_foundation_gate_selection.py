# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Shared gate selection must execute current Quickstart tests locally and in CI."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('foundation_check',ROOT/'tools/check.py')
check=importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class FoundationGateSelectionTests(unittest.TestCase):
    def selected(self, *arguments):
        with patch.object(sys,'argv',['check.py',*arguments]), patch.object(check,'helm_checks'), patch.object(
                check,'run',return_value=subprocess.CompletedProcess([],0)) as run, contextlib.redirect_stdout(io.StringIO()):
            check.main()
        return [call for call in run.call_args_list if 'tests/quickstart' in call.args[0]]

    def test_python_group_runs_current_quickstart_tests_once_with_import_path(self):
        with patch.dict(os.environ,{'PYTHONPATH':'existing-import-path'}):
            calls=self.selected('--ci-common','--ci-part','python')
            self.assertEqual(1,len(calls))
            self.assertEqual(['-m','unittest','discover','-s','tests/quickstart','-v'],calls[0].args[0][-6:])
            if os.name=='nt':
                self.assertEqual('docker',calls[0].args[0][0])
                self.assertIn('--read-only',calls[0].args[0])
                self.assertIn('none',calls[0].args[0])
            else:
                self.assertEqual(str(ROOT/'apps/quickstart')+os.pathsep+'existing-import-path',
                                 calls[0].kwargs['env']['PYTHONPATH'])
            self.assertEqual('existing-import-path',os.environ['PYTHONPATH'])

    def test_rust_group_does_not_select_python_runtime_tests(self):
        self.assertEqual([],self.selected('--ci-common','--ci-part','rust'))

    def test_posix_quickstart_runner_preserves_the_host_import_path(self):
        with patch.dict(os.environ,PYTHONPATH='existing-import-path'),patch.object(check,'run') as run:
            check.quickstart_tests(windows=False)
            self.assertEqual(str(ROOT/'apps/quickstart')+os.pathsep+'existing-import-path',
                             run.call_args.kwargs['env']['PYTHONPATH'])

    def test_contract_only_mode_does_not_select_runtime_tests(self):
        self.assertEqual([],self.selected('--ci-common','--ci-part','python','--contracts-only'))

    def test_missing_native_tool_reports_foundation_guide(self):
        for executable in ('php', 'helm'):
            with self.subTest(executable=executable), patch.object(check, 'DOCKER', False), \
                    patch.object(check.shutil, 'which', return_value=None) as which, \
                    patch.object(subprocess, 'run', side_effect=AssertionError('unexpected subprocess')) as run:
                with self.assertRaises(SystemExit) as error:
                    check.command([executable, '--version'])
                self.assertEqual(f'Required tool missing: {executable}; see docs/development/foundation.md',
                                 str(error.exception))
                which.assert_called_once_with(executable)
                run.assert_not_called()

    def test_available_native_tool_preserves_arguments(self):
        args = ['helm', 'template', 'demo', '--', 'charts/example directory']
        with patch.object(check, 'DOCKER', False), \
                patch.object(check.shutil, 'which', return_value='mock-helm') as which, \
                patch.object(subprocess, 'run', side_effect=AssertionError('unexpected subprocess')) as run:
            self.assertEqual(args, check.command(args.copy()))
            which.assert_called_once_with('helm')
            run.assert_not_called()

    def test_docker_php_preserves_script_path(self):
        path = 'fixtures/sample file.php'
        with patch.object(check, 'DOCKER', True), \
                patch.object(subprocess, 'run', side_effect=AssertionError('unexpected subprocess')) as run:
            argv = check.command(['php', path])
        self.assertEqual(['docker', 'run', '--rm', '-v', f'{ROOT.as_posix()}:/work', '-w', '/work'], argv[:7])
        self.assertTrue(argv[7].startswith('php:'), argv)
        self.assertEqual(['php', path], argv[8:])
        run.assert_not_called()

    def test_docker_helm_preserves_value_and_uses_entrypoint(self):
        args = ['template', 'demo', '--set-string', 'label=sample value']
        with patch.object(check, 'DOCKER', True), \
                patch.object(subprocess, 'run', side_effect=AssertionError('unexpected subprocess')) as run:
            argv = check.command(['helm', *args])
        self.assertEqual(['docker', 'run', '--rm', '-v', f'{ROOT.as_posix()}:/work', '-w', '/work'], argv[:7])
        self.assertEqual(['--entrypoint', 'helm'], argv[7:9])
        self.assertTrue(argv[9].startswith('alpine/helm:'), argv)
        self.assertEqual(args, argv[10:])
        run.assert_not_called()

    def test_probes_match_selected_tools_and_precede_suites(self):
        for docker, contracts, expected in (
                (False, False, ['php', 'helm', 'docker']),
                (True, False, ['docker', 'php', 'helm']),
                (False, True, ['php']),
                (True, True, ['docker', 'php'])):
            args = ['check.py', '--ci-common', '--ci-part', 'python']
            if contracts:
                args.append('--contracts-only')
            with self.subTest(docker=docker, contracts=contracts), patch.object(
                    check, 'DOCKER', docker), patch.object(sys, 'argv', args), patch.object(
                    check, 'run') as run, patch.object(check, 'helm_checks'):
                check.main()
                commands = [call.args[0] for call in run.call_args_list]
                self.assertEqual(expected, [cmd[0] for cmd in commands[:len(expected)]])
                self.assertEqual(sys.executable, commands[len(expected)][0])
                self.assertIn(['php', 'packages/contracts/php/tests/roundtrip.php'], commands)
                self.assertIn(['php', 'packages/contracts/php/tests/roundtrip_v2.php'], commands)

    def test_unavailable_prerequisite_stops_before_suites(self):
        for docker, failed in ((False, 'php'), (False, 'helm'), (True, 'docker'), (True, 'php')):
            def probe(args, **kwargs):
                self.assertIn(args[0], ('php', 'helm', 'docker'))
                if args[0] == failed:
                    raise SystemExit(1)

            with self.subTest(docker=docker, failed=failed), patch.object(check, 'DOCKER', docker), \
                    patch.object(check, 'run', side_effect=probe), \
                    patch.object(sys, 'argv', ['check.py', '--ci-common', '--ci-part', 'python']):
                with self.assertRaisesRegex(SystemExit, 'prerequisite failed.*docs/development/foundation.md'):
                    check.main()

    def test_unrelated_group_does_not_probe_python_tools(self):
        with patch.object(check, 'python_prerequisites') as probe:
            self.selected('--ci-common', '--ci-part', 'rust')
            probe.assert_not_called()
