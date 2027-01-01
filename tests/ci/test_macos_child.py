# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Exercise child dispatch, strict classification and source-bound artifact import."""
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import yaml
from tools.ci import macos_child as child
from tools.ci.macos_capacity import ACQUISITION_ERROR


ROOT = Path(__file__).resolve().parents[2]


def request(**changes):
    return dict(dict(request_id='f'*32, parent_id='123', parent_attempt='2',
                     controller_sha='a'*40, source_sha='b'*40, ref='refs/heads/main',
                     kind='sdk', runner='macos-latest', target='', build_number='',
                     version_build='7', development_source=False, run_tests=True,
                     shared_checks=False), **changes)


def run(**changes):
    return dict(dict(id=456, path=child.WORKFLOW, event='workflow_dispatch', head_sha='a'*40,
                     head_branch=child.dispatch_ref(request()).split('/', 2)[2],
                     display_title='macos-'+'f'*32, run_attempt=1,
                     repository=dict(full_name='olo-labs/olo'), status='completed', conclusion='success'),
                **changes)


class ChildControllerTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.environment = dict(GITHUB_REPOSITORY='olo-labs/olo', GITHUB_RUN_ID='123',
            GITHUB_REF=child.dispatch_ref(request()),
            GITHUB_RUN_ATTEMPT='2', GITHUB_SHA='a'*40, GITHUB_OUTPUT=str(self.root/'output'),
            MACOS_KIND='sdk', MACOS_RUNNER='macos-latest', MACOS_TARGET='',
            MACOS_SOURCE_SHA='b'*40, MACOS_CONTROLLER_SHA='a'*40,
            MACOS_REF='refs/heads/main', MACOS_BUILD_NUMBER='', MACOS_VERSION_BUILD='7',
            MACOS_DEVELOPMENT_SOURCE='false', MACOS_SHARED_CHECKS='false', MACOS_RUN_TESTS='true')
        self.patch_env = patch.dict(os.environ, self.environment, clear=True)
        self.patch_env.start(); self.addCleanup(self.patch_env.stop)
        self.patch_output = patch.object(child, 'OUTPUT', self.root/'result')
        self.patch_output.start(); self.addCleanup(self.patch_output.stop)
        self.mac = dict(id=789, status='completed', conclusion='success',
                        labels=['macos-latest'], runner_id=42, runner_name='hosted-mac',
                        steps=[dict(name='Tests', conclusion='success')])
        self.validation = dict(id=788, status='completed', conclusion='success', labels=['ubuntu-24.04'])
        self.annotations = [dict(annotation_level='failure', message=ACQUISITION_ERROR)]

    def execute(self, workflow_run, jobs, *, uncertain=False):
        def pages(path, key=None):
            if '/jobs' in path: return jobs
            if '/annotations' in path: return self.annotations
            return [workflow_run]
        def api(path, **kwargs):
            if '/git/refs' in path: return None
            if '/git/ref/' in path:
                return dict(ref=child.dispatch_ref(request()), object=dict(type='commit', sha='a'*40))
            if uncertain: raise ValueError('uncertain dispatch')
        with patch.object(child, 'api', side_effect=api) as calls, \
                patch.object(child, 'pages', side_effect=pages), \
                patch.object(child.uuid, 'uuid4', return_value=SimpleNamespace(hex='f'*32)):
            child.run_child()
        dispatches = [call for call in calls.call_args_list if call.args[0].endswith('/dispatches')]
        self.assertEqual(len(dispatches), 1)
        self.assertEqual(dispatches[0].kwargs['data']['ref'], child.dispatch_ref(request()))

    def test_success_keeps_parent_build_identity_and_succeeds(self):
        self.execute(run(), [self.validation, self.mac])
        receipt = json.loads((child.OUTPUT/'receipt.json').read_text())
        self.assertEqual(receipt['request'], request())
        self.assertEqual(receipt['state'], 'success')
        self.assertEqual(receipt['child_id'], 456)
        self.assertIn('available=true', (self.root/'output').read_text())

    def test_controller_pin_is_created_once_at_the_parent_commit_and_read_back(self):
        ref = child.dispatch_ref(request())
        observed = dict(ref=ref, object=dict(type='commit', sha='a'*40))
        for creation in (None, child.GitHubAPIError('create', 503), ValueError('uncertain'),
                         subprocess.TimeoutExpired('create', 90)):
            with self.subTest(creation=creation), \
                    patch.object(child, 'api', side_effect=[creation, observed]) as calls:
                child.pin_controller('olo-labs/olo', request())
                self.assertEqual(calls.call_count, 2)
                self.assertEqual(calls.call_args_list[0].kwargs,
                                 dict(method='POST', data=dict(ref=ref, sha='a'*40)))
                self.assertEqual(calls.call_args_list[1].args,
                                 ('repos/olo-labs/olo/git/ref/'+ref.removeprefix('refs/'),))

    def test_unconfirmed_or_foreign_controller_pin_never_dispatches_or_replays(self):
        ref = child.dispatch_ref(request())
        for observed in (None, dict(ref='refs/tags/other', object=dict(type='commit', sha='a'*40)),
                         dict(ref=ref, object=dict(type='commit', sha='c'*40)),
                         dict(ref=ref, object=dict(type='tag', sha='a'*40)),
                         child.GitHubAPIError('read', 404)):
            with self.subTest(observed=observed), \
                    patch.object(child, 'api', side_effect=[ValueError('uncertain'), observed]) as calls, \
                    self.assertRaises(ValueError):
                child.run_child()
            self.assertEqual(calls.call_count, 2)
            self.assertTrue(all('/actions/' not in call.args[0] for call in calls.call_args_list))
        with patch.object(child, 'api', side_effect=child.GitHubAPIError('create', 403)) as calls, \
                self.assertRaisesRegex(ValueError, 'creation rejected'):
            child.run_child()
        self.assertEqual(calls.call_count, 1)

    def test_original_mutable_branch_cannot_substitute_for_the_controller_pin(self):
        with self.assertRaisesRegex(ValueError, 'identity'):
            child.verify_child(run(head_branch='main'), request(), 'olo-labs/olo')
        self.assertNotEqual(child.dispatch_ref(request()), child.dispatch_ref(request(parent_attempt='3')))

    def test_skipped_mac_labelled_sdk_does_not_count_as_native_execution(self):
        skipped = dict(id=790, status='completed', conclusion='skipped',
                       labels=['macos-15'], runner_id=None, runner_name=None, steps=[])
        native = dict(self.mac, labels=['macos-15'])
        self.assertTrue(child.child_result(run(), [self.validation, native, skipped], lambda job: []))
        native.update(conclusion='cancelled', runner_id=0, runner_name='', steps=[])
        self.assertFalse(child.child_result(run(conclusion='failure'),
            [self.validation, native, skipped], lambda job: self.annotations if job['id']==789 else []))

    def test_a_mac_label_alone_does_not_prove_execution_or_availability(self):
        skipped = dict(self.mac, conclusion='skipped', runner_id=None, runner_name=None, steps=[])
        with self.assertRaisesRegex(ValueError, 'exactly one'):
            child.child_result(run(), [self.validation, skipped], lambda job: [])
        for change in (dict(runner_id=42), dict(runner_name='assigned-runner'),
                       dict(steps=[dict(name='Tests', conclusion='failure')])):
            changed = dict(skipped, **change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                child.child_result(run(), [self.validation, self.mac, changed], lambda job: [])

    def test_only_confirmed_never_assigned_capacity_returns_warning_success(self):
        mac = dict(self.mac, conclusion='cancelled', runner_id=0, runner_name='', steps=[])
        for conclusion in ('cancelled', 'failure'):
            with self.subTest(workflow_conclusion=conclusion):
                self.execute(run(conclusion=conclusion), [self.validation, mac])
                self.assertIn('available=false', (self.root/'output').read_text())
                self.assertEqual(json.loads((child.OUTPUT/'receipt.json').read_text())['state'], 'unavailable')

    def test_capacity_never_masks_another_job_failure_or_unknown_aggregate(self):
        mac = dict(self.mac, conclusion='cancelled', runner_id=0, runner_name='', steps=[])
        for conclusion in ('failure', 'cancelled', 'timed_out', None):
            with self.subTest(other_job=conclusion), self.assertRaises(ValueError):
                self.execute(run(conclusion='failure'), [dict(self.validation, conclusion=conclusion), mac])
        for conclusion in ('success', 'neutral', 'timed_out', 'action_required', None):
            with self.subTest(workflow_conclusion=conclusion), self.assertRaises(ValueError):
                self.execute(run(conclusion=conclusion), [self.validation, mac])

    def test_started_mac_failure_cannot_use_capacity_annotation_to_pass(self):
        for change in (dict(runner_id=42), dict(runner_name='assigned-mac'),
                       dict(steps=[dict(name='Unit tests', conclusion='failure')])):
            mac = dict(self.mac, conclusion='cancelled', runner_id=0, runner_name='', steps=[])
            mac.update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.execute(run(conclusion='failure'), [self.validation, mac])

    def test_an_uncertain_dispatch_is_discovered_without_replay(self):
        self.execute(run(), [self.validation, self.mac], uncertain=True)

    def test_rejected_dispatch_reports_configuration_error_without_lookup_or_replay(self):
        for status in (401, 403, 404, 422):
            with self.subTest(status=status), \
                    patch.object(child, 'api', side_effect=child.GitHubAPIError('dispatch', status)) as calls, \
                    patch.object(child, 'pin_controller'), \
                    patch.object(child, 'pages') as lookup, self.assertRaises(ValueError) as error:
                child.run_child()
            self.assertEqual(calls.call_count, 1)
            lookup.assert_not_called()
            if status == 404:
                self.assertIn('not registered or accessible', str(error.exception))
            else:
                self.assertIn(str(status), str(error.exception))
            receipt = json.loads((child.OUTPUT/'receipt.json').read_text())
            self.assertEqual(receipt['state'], 'dispatch-rejected')
            self.assertEqual(receipt['http_status'], status)

    def test_api_preserves_http_status_without_echoing_server_error_content(self):
        result = SimpleNamespace(returncode=1, stdout=b'',
                                 stderr=b'gh: private-server-message (HTTP 404)')
        with patch.object(child.subprocess, 'run', return_value=result), \
                self.assertRaises(child.GitHubAPIError) as error:
            child.api('repos/olo-labs/olo/actions/workflows/macos-worker.yml')
        self.assertEqual(error.exception.status, 404)
        self.assertNotIn('private-server-message', str(error.exception))

    def test_binary_artifact_bytes_are_captured_without_terminal_escape_filtering(self):
        raw = b'PK\x03\x04\x1bZIP-payload'
        result = SimpleNamespace(returncode=0, stdout=raw, stderr=b'')
        with patch.object(child.subprocess, 'run', return_value=result) as process:
            self.assertEqual(child.api('repos/olo-labs/olo/actions/artifacts/1/zip', binary=True), raw)
        self.assertIn('--allow-escape-sequences', process.call_args.args[0])
        self.assertTrue(process.call_args.kwargs['capture_output'])

    def test_unconfirmed_dispatch_and_observation_timeout_never_replay(self):
        with patch.object(child, 'api', side_effect=ValueError('uncertain')) as calls, \
                patch.object(child, 'pin_controller'), \
                patch.object(child, 'pages', return_value=[]), self.assertRaises(ValueError):
            child.run_child()
        self.assertEqual(calls.call_count, 1)
        with patch.object(child, 'api', return_value=None) as calls, \
                patch.object(child, 'pin_controller'), \
                patch.object(child.time, 'monotonic', side_effect=[0, 5000]), self.assertRaises(ValueError):
            child.run_child()
        self.assertEqual(calls.call_count, 1)

    def test_parent_cancellation_only_cancels_its_bound_child(self):
        child.write_receipt(request(), state='waiting', child_id=456, child_attempt=1)
        with patch.object(child, 'api', side_effect=[run(status='in_progress'), None]) as calls:
            child.cancel_child()
        self.assertEqual(calls.call_args_list[-1].args, ('repos/olo-labs/olo/actions/runs/456/cancel',))
        self.assertEqual(calls.call_args_list[-1].kwargs, dict(method='POST'))
        with patch.dict(os.environ, GITHUB_RUN_ATTEMPT='3'), \
                patch.object(child, 'api') as calls, self.assertRaises(ValueError):
            child.cancel_child()
        calls.assert_not_called()

    def test_started_errors_and_non_mac_errors_fail_the_parent(self):
        for jobs in ([dict(self.mac, conclusion='failure')],
                     [dict(self.mac, conclusion='cancelled')],
                     [dict(self.mac, steps=[dict(name='Tests', conclusion='failure')])],
                     [self.mac, dict(self.validation, conclusion='failure')]):
            with self.subTest(jobs=jobs), self.assertRaises(ValueError):
                self.execute(run(conclusion='failure'), jobs)

    def test_child_source_controller_ref_attempt_and_repository_cannot_drift(self):
        for changes in (dict(head_sha='c'*40), dict(head_branch='other'), dict(run_attempt=2),
                        dict(path='.github/workflows/ci.yml'), dict(event='push'),
                        dict(repository=dict(full_name='other/repo')), dict(display_title='other')):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                child.verify_child(run(**changes), request(), 'olo-labs/olo')

    def test_worker_requires_current_live_parent_attempt(self):
        event = self.root/'event.json'
        event.write_text(json.dumps(dict(inputs=dict(request=json.dumps(request())))))
        os.environ['GITHUB_EVENT_PATH'] = str(event)
        parent = dict(head_sha='a'*40, run_attempt=2, status='in_progress',
                      repository=dict(full_name='olo-labs/olo'))
        with patch.object(child, 'api', return_value=parent): child.validate_child()
        with patch.dict(os.environ, GITHUB_REF='refs/heads/main'), \
                patch.object(child, 'api', return_value=parent), self.assertRaises(ValueError):
            child.validate_child()
        for change in (dict(head_sha='c'*40), dict(run_attempt=1), dict(status='completed'),
                       dict(repository=dict(full_name='other/repo'))):
            with self.subTest(change=change), patch.object(child, 'api', return_value=dict(parent, **change)), \
                    self.assertRaises(ValueError):
                child.validate_child()

    def test_public_bundle_requires_both_current_receipts_and_reports_exact_missing_mac(self):
        folder = self.root/'receipts'
        for target, runner in child.RUNNERS.items():
            destination = folder/target; destination.mkdir(parents=True)
            receipt = dict(schemaVersion=1, request=request(kind='native', target=target, runner=runner),
                           state='success', child_id=456, child_attempt=1)
            (destination/'receipt.json').write_text(json.dumps(receipt))
        self.assertTrue(child.completeness(folder))
        path = next(folder.glob('*/receipt.json'))
        receipt = json.loads(path.read_text()); receipt['state'] = 'unavailable'
        path.write_text(json.dumps(receipt))
        self.assertFalse(child.completeness(folder))
        self.assertIn('unavailable_targets='+receipt['request']['target'],Path(os.environ['GITHUB_OUTPUT']).read_text())
        receipt['request']['parent_attempt'] = '1'; path.write_text(json.dumps(receipt))
        with self.assertRaises(ValueError): child.completeness(folder)
        path.unlink()
        with self.assertRaises(ValueError): child.completeness(folder)

    def test_release_gate_rejects_warning_green_qualification(self):
        job = dict(steps=[dict(name=child.WARNING_STEP, conclusion='success')])
        with self.assertRaises(ValueError): child.require_qualified([job])
        job['steps'][0]['conclusion'] = 'skipped'
        child.require_qualified([job])

    def test_native_artifacts_require_exact_names_and_are_imported_outside_source(self):
        req = request(kind='native', target='aarch64-apple-darwin', runner='macos-15')
        names = ['endpoint-client-'+req['target'], 'native-qualification-'+req['target']]
        raw = io.BytesIO()
        with zipfile.ZipFile(raw, 'w') as archive: archive.writestr('package.bin', b'checked bytes')
        with patch.object(child, 'pages', return_value=[dict(name=name, id=i+1, expired=False)
                                                      for i, name in enumerate(names)]), \
                patch.object(child, 'api', return_value=raw.getvalue()):
            child.import_native('olo-labs/olo', 456, req)
        for name in names:
            self.assertEqual((child.OUTPUT/'artifacts'/name/'package.bin').read_bytes(), b'checked bytes')
        with patch.object(child, 'pages', return_value=[]), self.assertRaises(ValueError):
            child.import_native('olo-labs/olo', 456, req)

    def test_zip_traversal_absolute_paths_and_symlinks_are_rejected(self):
        for name in ('../escape', '/escape', 'C:/escape', 'folder\\escape', 'link'):
            raw = io.BytesIO()
            with zipfile.ZipFile(raw, 'w') as archive:
                # Preserve malicious ZIP header bytes even on a Windows test host.
                with patch.object(zipfile.os, 'sep', '/'):
                    item = zipfile.ZipInfo(name)
                if name == 'link': item.external_attr = 0o120777 << 16
                archive.writestr(item, b'private')
            with self.subTest(name=name), self.assertRaises(ValueError):
                child.extract_artifact(raw.getvalue(), self.root/'untrusted')


class MacosWorkflowTests(unittest.TestCase):
    def workflow(self, name):
        return yaml.safe_load((ROOT/'.github/workflows'/f'{name}.yml').read_text())

    def test_only_dispatch_controllers_receive_repository_write_tokens(self):
        client = self.workflow('client')['jobs']
        foundation = self.workflow('foundation')['jobs']
        worker = self.workflow('macos-worker')['jobs']
        for job in (client['native-macos'], foundation['python-sdk-macos']):
            self.assertEqual(job['runs-on'], 'ubuntu-24.04')
            self.assertEqual(job['permissions']['contents'], 'write')
            checkout = next(step for step in job['steps'] if step.get('uses', '').startswith('actions/checkout@'))
            self.assertEqual(checkout['with']['ref'], '${{ github.workflow_sha }}')
            self.assertFalse(checkout['with']['persist-credentials'])
        for job in (client['native'], worker['sdk'], worker['validate']):
            self.assertEqual(job['permissions']['contents'], 'read')
        for path in (ROOT/'.github/workflows').glob('*.yml'):
            workflow = yaml.safe_load(path.read_text())
            for name, job in workflow['jobs'].items():
                if job.get('uses') in ('./.github/workflows/foundation.yml', './.github/workflows/client.yml'):
                    with self.subTest(workflow=path.stem, job=name):
                        self.assertEqual(job['permissions']['contents'], 'write')
        source = worker['native']['with']['source_ref']
        self.assertEqual(source, '${{ fromJSON(needs.validate.outputs.request).ref }}')

    def test_native_version_step_uses_bash_and_preserves_parent_or_child_build_number(self):
        steps = self.workflow('client')['jobs']['native']['steps']
        step = next(item for item in steps if item.get('name') == 'Derive build versions from version.json')
        self.assertEqual(step['shell'], 'bash')
        version_command = next(line for line in step['run'].splitlines()
                               if line.startswith('python tools/release/config.py'))
        bash = 'C:/Program Files/Git/bin/bash.exe' if os.name == 'nt' else shutil.which('bash')
        self.assertTrue(bash and Path(bash).is_file(), 'Bash is required for the native workflow shell check')
        with tempfile.TemporaryDirectory() as temporary:
            fixture = Path(temporary)/'version.py'
            fixture.write_text('import argparse\np=argparse.ArgumentParser()\n'
                               'p.add_argument("--build",type=int,required=True)\n'
                               'p.add_argument("--source-ref",required=True)\n'
                               'print(p.parse_args().build)\n', encoding='utf-8')
            command = version_command.replace('python tools/release/config.py',
                shlex.quote(Path(sys.executable).as_posix())+' '+shlex.quote(fixture.as_posix()), 1)
            for provided, expected in (('', '937'), ('42', '42')):
                with self.subTest(provided=provided):
                    env = dict(os.environ, GITHUB_RUN_NUMBER='937', MACOS_VERSION_BUILD=provided,
                               BUILD_SOURCE_REF='refs/heads/feature/native')
                    result = subprocess.run([bash, '-e', '-c', command], env=env,
                                            capture_output=True, text=True, timeout=15)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.strip(), expected)

    def test_only_child_can_schedule_mac_native_jobs(self):
        client = self.workflow('client')
        include = client['jobs']['native']['strategy']['matrix']['include']
        self.assertIn('inputs.macos_worker', include)
        self.assertIn('inputs.macos_target', include)
        self.assertNotIn('exclude', client['jobs']['native']['strategy']['matrix'])
        from tests.ci.native_matrix import default_rows
        self.assertEqual(len(default_rows(client['jobs']['native'])), 4)
        self.assertFalse(any(row['runner'].startswith('macos') for row in default_rows(client['jobs']['native'])))
        self.assertEqual(client['jobs']['native-macos']['runs-on'], 'ubuntu-24.04')
        self.assertEqual(client['jobs']['native']['permissions']['actions'], 'read')
        self.assertEqual(client['jobs']['native-macos']['permissions']['actions'], 'write')
        self.assertEqual(client['jobs']['native-macos']['permissions']['checks'], 'read')
        self.assertIn('!inputs.macos_worker', client['jobs']['native-macos']['if'])
        self.assertIn('!inputs.macos_worker', client['jobs']['public-bundle']['if'])
        foundation = self.workflow('foundation')
        self.assertNotIn('macos-latest', str(foundation['jobs']['python-sdk']['strategy']))
        self.assertEqual(foundation['jobs']['python-sdk-macos']['runs-on'], 'ubuntu-24.04')
        self.assertIn('python-sdk-macos', foundation['jobs']['check']['needs'])

    def test_all_declared_mac_stages_use_the_common_child_boundary(self):
        for path in (ROOT/'.github/workflows').glob('*.yml'):
            workflow = yaml.safe_load(path.read_text())
            for name, job in workflow['jobs'].items():
                declaration = str(job.get('strategy', {}))+' '+str(job.get('runs-on', ''))
                if 'macos-' in declaration.lower():
                    with self.subTest(workflow=path.stem, job=name):
                        self.assertIn((path.stem, name), {('client', 'native'), ('client', 'native-macos')})
        worker = self.workflow('macos-worker')
        self.assertEqual(worker['jobs']['native']['with']['macos_worker'], True)
        self.assertEqual(worker['jobs']['native']['needs'], 'validate')
        self.assertEqual(worker['jobs']['sdk']['needs'], 'validate')
        self.assertEqual(worker['jobs']['sdk']['permissions']['actions'], 'read')
        self.assertEqual(worker['jobs']['validate']['permissions']['actions'], 'read')

    def test_registration_push_never_executes_mac_or_unvalidated_request_data(self):
        worker = self.workflow('macos-worker')
        self.assertEqual(worker['on']['push'], {'paths':['.github/workflows/macos-worker.yml']})
        registration = worker['jobs']['register']
        self.assertEqual(registration['if'], "github.event_name == 'push'")
        self.assertEqual(registration['runs-on'], 'ubuntu-24.04')
        self.assertEqual(registration['permissions'], {'contents':'read'})
        self.assertEqual(len(registration['steps']), 1)
        self.assertNotIn('uses', registration['steps'][0])
        self.assertEqual(worker['jobs']['validate']['if'], "github.event_name == 'workflow_dispatch'")
        for name in ('native', 'sdk'):
            self.assertTrue(worker['jobs'][name]['if'].startswith("github.event_name == 'workflow_dispatch' && "))

    def test_available_platforms_continue_while_full_release_stays_gated(self):
        for name in ('ci', 'ci-manual', 'build-release'):
            self.assertIn("needs.clients.outputs.ready == 'true'", self.workflow(name)['jobs']['images']['if'])
        for name, job in (('control', 'container-and-replicas'), ('quickstart', 'image')):
            self.assertIn("needs.clients.outputs.ready == 'true'", self.workflow(name)['jobs'][job]['if'])
        self.assertIn('needs.native.outputs.complete', self.workflow('tenant-qualification')['jobs']['evidence']['if'])
        self.assertIn('needs.native.outputs.ready', self.workflow('manual-development-release')['jobs']['build']['if'])
        self.assertIn('needs.foundation.outputs.macos_complete', self.workflow('manual-development-release')['jobs']['publish']['if'])
        self.assertIn('needs.foundation.outputs.macos_complete', self.workflow('build-release')['jobs']['collect']['if'])
        bundle=self.workflow('client')['jobs']['public-bundle']
        for step in bundle['steps']:
            if step.get('name') in ('Assemble anonymous client download manifest','Package Chrome Connect extension') or step.get('id')=='bundle':
                self.assertNotIn('if',step)
            if step.get('name')=='Assemble anonymous client download manifest':
                self.assertEqual(step['env']['UNAVAILABLE_TARGETS'],'${{ steps.completeness.outputs.unavailable_targets }}')
                self.assertEqual(step['run'],'python tools/client/manifest.py --unavailable-targets "$UNAVAILABLE_TARGETS"')
        self.assertEqual(bundle['outputs']['complete'],'${{ steps.completeness.outputs.complete }}')
        self.assertEqual(bundle['outputs']['ready'],"${{ steps.bundle.outcome == 'success' }}")


if __name__ == '__main__':
    unittest.main()
