# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Guard the credential boundary around selected-source macOS SDK builds."""
import base64
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from tests.ci.test_macos_child import request
from tools.ci import macos_sdk as sdk
from tools.ci import local


class MacosSdkTests(unittest.TestCase):
    def test_sdk_job_executes_only_the_controller_checkout(self):
        job = local.load_workflows()['macos-worker']['jobs']['sdk']
        self.assertEqual(job['needs'], 'validate')
        checkout = next(step for step in job['steps'] if step.get('uses', '').startswith('actions/checkout@'))
        self.assertEqual(checkout['with']['ref'], '${{ github.workflow_sha }}')
        self.assertFalse(checkout['with']['persist-credentials'])
        self.assertFalse(any('cache@' in step.get('uses', '') for step in job['steps']))
        commands = [step for step in job['steps'] if 'run' in step]
        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0]['run'], 'python tools/ci/macos_sdk.py')
        self.assertEqual(commands[0]['env']['MACOS_REQUEST'], '${{ needs.validate.outputs.request }}')

    def test_worker_environment_cannot_inherit_repository_or_cache_tokens(self):
        credentials = dict(GH_TOKEN='repository-secret', GITHUB_TOKEN='other-secret',
                           ACTIONS_RUNTIME_TOKEN='cache-secret', ACTIONS_CACHE_URL='https://cache',
                           ACTIONS_RESULTS_URL='https://results', PYTHONPATH='untrusted')
        with patch.dict(os.environ, credentials):
            environment = sdk.worker_environment(Path('/private/tmp/owned'), request())
        self.assertTrue(set(credentials).isdisjoint(environment))
        self.assertEqual(environment['PIP_NO_CACHE_DIR'], '1')
        self.assertEqual(environment['GITHUB_RUN_NUMBER'], '7')
        result = subprocess.check_output([sys.executable, '-c', 'import os,json; print(json.dumps(dict(os.environ)))'],
                                         env=environment, text=True)
        self.assertNotIn('secret', result)

    def test_every_install_test_and_wheel_command_uses_the_private_venv(self):
        commands = sdk.worker_commands('/opt/python/bin/python', PurePosixPath('/private/tmp/owned'), request())
        self.assertEqual(commands[0], ['/opt/python/bin/python', '-m', 'venv', '/private/tmp/owned/venv'])
        self.assertTrue(all(command[0] == '/private/tmp/owned/venv/bin/python' for command in commands[1:]))
        self.assertIn(['tools/release/config.py', '--build', '7'], [command[1:] for command in commands])
        self.assertIn('-e', commands[3])
        self.assertIn('unittest', commands[4])
        self.assertIn('wheel', commands[5])

    def test_source_fetch_keeps_the_token_out_of_arguments_and_rejects_wrong_commit(self):
        with tempfile.TemporaryDirectory() as temporary:
            with patch.object(sdk.subprocess, 'run') as run, \
                    patch.object(sdk.subprocess, 'check_output', return_value='c'*40+'\n'):
                with self.assertRaisesRegex(ValueError, 'differs'):
                    sdk.checkout(Path(temporary), request(), 'olo-labs/olo', 'repository-secret')
            encoded = base64.b64encode(b'x-access-token:repository-secret').decode()
            for call in run.call_args_list:
                self.assertNotIn('repository-secret', str(call.args))
                self.assertNotIn(encoded, str(call.args))
                self.assertIn(encoded, call.kwargs['env']['GIT_CONFIG_VALUE_0'])
                self.assertTrue(call.kwargs['capture_output'])

    def test_source_selection_and_bound_overlay_are_mandatory(self):
        with tempfile.TemporaryDirectory() as temporary, \
                patch.object(sdk.subprocess, 'run'), \
                patch.object(sdk.subprocess, 'check_output', return_value='b'*40+'\n'), \
                patch.object(sdk, 'pages', return_value=[]) as pages:
            with self.assertRaisesRegex(ValueError, 'bound development overlay'):
                sdk.checkout(Path(temporary), request(development_source=True), 'olo-labs/olo', 'token')
            self.assertIn('/runs/123/artifacts', pages.call_args.args[0])

    def test_build_commands_change_uid_clear_environment_and_always_clean_up(self):
        for fail in (False, True):
            with self.subTest(fail=fail), tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary)
                source = directory/'source'
                source.mkdir()
                environment = dict(MACOS_REQUEST=json.dumps(request()), GH_TOKEN='repository-secret',
                                   GITHUB_REPOSITORY='olo-labs/olo', ACTIONS_RUNTIME_TOKEN='cache-secret')
                def execute(command, **kwargs):
                    if fail and 'unittest' in command:
                        raise subprocess.CalledProcessError(1, command)
                    return SimpleNamespace(returncode=1 if 'pgrep' in command else 0)
                with patch.dict(os.environ, environment), \
                        patch.object(sdk.sys, 'platform', 'darwin'), \
                        patch.object(sdk.os, 'geteuid', return_value=501, create=True), \
                        patch.object(sdk.tempfile, 'mkdtemp', return_value=temporary), \
                        patch.object(sdk, 'checkout', return_value=source), \
                        patch.object(sdk.subprocess, 'check_output', return_value='runner 501\n'), \
                        patch.object(sdk.subprocess, 'run', side_effect=execute) as runs:
                    if fail:
                        with self.assertRaises(subprocess.CalledProcessError): sdk.main()
                    else:
                        sdk.main()
                calls = [call.args[0] for call in runs.call_args_list]
                builds = [command for command in calls if '/usr/bin/env' in command]
                self.assertTrue(builds)
                ownership = next(command for command in calls if 'chown' in command)
                self.assertEqual(ownership[2:6], ['chown', '-h', '-R', '-P'])
                for command in builds:
                    self.assertEqual(command[:4], ['sudo', '-n', '-H', '-u'])
                    self.assertTrue(command[4].startswith('_olo_sdk_'))
                    self.assertEqual(command[5:7], ['/usr/bin/env', '-i'])
                    self.assertNotIn('secret', ' '.join(command))
                    shell = command.index('/bin/sh')
                    self.assertEqual(command[shell:shell+5], [
                        '/bin/sh', '-c', 'cd "$1" && shift && exec "$@"', 'olo-sdk', str(source)])
                for call in runs.call_args_list:
                    if '/usr/bin/env' in call.args[0]:
                        self.assertEqual(call.kwargs['cwd'], '/',
                                         'Both identities must be able to traverse the initial directory')
                self.assertEqual(calls[-5], ['sudo', '-n', 'launchctl', 'bootout', 'user/60000'])
                self.assertEqual(calls[-4], ['sudo', '-n', 'pkill', '-KILL', '-u', '60000'])
                self.assertEqual(calls[-3], ['sudo', '-n', 'pgrep', '-u', '60000'])
                self.assertTrue(calls[-2][-1].startswith('/Users/_olo_sdk_'))
                self.assertTrue(calls[-1][-1].startswith('/Groups/_olo_sdk_'))
                self.assertEqual(calls[-1][:5], ['sudo', '-n', 'dscl', '.', '-delete'])

    def test_uncertain_cleanup_is_bounded_and_never_replays_the_kill(self):
        for status in (0, 2):
            with self.subTest(status=status), \
                    patch.object(sdk.subprocess, 'run', side_effect=[
                        SimpleNamespace(returncode=0), SimpleNamespace(returncode=0),
                        SimpleNamespace(returncode=status),
                        SimpleNamespace(returncode=0, stdout='123 1 60000 S worker\n')]) as run, \
                    patch.object(sdk.time, 'monotonic', side_effect=[0, 6]):
                with self.assertRaisesRegex(RuntimeError, 'unconfirmed; account retained'):
                    sdk.stop_worker(['sudo', '-n'], 60000)
                self.assertEqual(len(run.call_args_list), 4)
                self.assertEqual(run.call_args_list[0].args[0][2:], ['launchctl', 'bootout', 'user/60000'])
                self.assertEqual(run.call_args_list[1].args[0][2], 'pkill')
                self.assertEqual(run.call_args_list[2].args[0][2], 'pgrep')
                self.assertEqual(run.call_args_list[3].args[0][2:], [
                    'ps', '-U', '60000', '-o', 'pid=,ppid=,uid=,stat=,comm='])

    def test_absent_user_domain_still_requires_process_absence(self):
        with patch.object(sdk.subprocess, 'run', side_effect=[
                SimpleNamespace(returncode=3), SimpleNamespace(returncode=1),
                SimpleNamespace(returncode=1)]) as run:
            sdk.stop_worker(['sudo', '-n'], 60000)
        self.assertEqual([call.args[0][2] for call in run.call_args_list], ['launchctl', 'pkill', 'pgrep'])

    def test_domain_teardown_failure_does_not_excuse_lingering_processes(self):
        with patch.object(sdk.subprocess, 'run', side_effect=[
                SimpleNamespace(returncode=3), SimpleNamespace(returncode=0),
                SimpleNamespace(returncode=0), SimpleNamespace(returncode=0, stdout='123 1 60000 S worker\n')]), \
                patch.object(sdk.time, 'monotonic', side_effect=[0, 6]):
            with self.assertRaisesRegex(RuntimeError, 'unconfirmed; account retained'):
                sdk.stop_worker(['sudo', '-n'], 60000)


if __name__ == '__main__':
    unittest.main()
