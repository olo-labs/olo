# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Verify shared workflow calls retain tested automatic and build-only manual paths."""
from pathlib import Path
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[2]


def workflow(name):
    return yaml.safe_load((ROOT/'.github/workflows'/f'{name}.yml').read_text())


class SharedReleaseJobTests(unittest.TestCase):
    def test_both_paths_share_native_build_image_build_and_publisher_bodies(self):
        automatic = workflow('ci')['jobs']
        manual = workflow('manual-development-release')['jobs']
        verified = workflow('development-release')['jobs']
        self.assertEqual(automatic['clients']['uses'],manual['native']['uses'])
        self.assertEqual(automatic['images']['uses'],manual['build']['uses'])
        self.assertEqual(manual['publish']['uses'],'./.github/workflows/development-release.yml')
        self.assertEqual(verified['publish']['uses'],'./.github/workflows/release-images.yml')
        self.assertNotIn('manual',verified['publish']['with'])
        self.assertNotIn('steps',verified['publish'])
        self.assertNotIn('steps',manual['publish'])

    def test_automatic_tests_cannot_be_bypassed_by_default_inputs_or_dependencies(self):
        automatic = workflow('ci')['jobs']
        self.assertIs(automatic['clients']['with']['run_tests'],True)
        self.assertIs(automatic['images']['with']['run_tests'],True)
        self.assertNotIn('release',automatic)
        self.assertEqual(set(automatic['images']['needs']),{'foundation','clients','coverage','zero-trust-diagnostics'})
        for name in ('client','images'):
            self.assertIs(workflow(name)['on']['workflow_call']['inputs']['run_tests']['default'],True)

    def test_manual_requires_complete_same_run_gates_and_one_publication_contract(self):
        manual=workflow('manual-development-release')['jobs']
        for name in ('native','build'):
            self.assertIs(manual[name]['with']['run_tests'],True)
        self.assertEqual(manual['foundation']['uses'],'./.github/workflows/foundation.yml')
        self.assertNotIn('admission',manual)
        self.assertEqual(set(manual['publish']['needs']),{'select','preflight','foundation','native','build'})
        helper=workflow('development-release')
        self.assertEqual(set(helper['on']),{'workflow_call'})
        collector=next(s for s in helper['jobs']['prepare']['steps'] if '--same-release' in s.get('run',''))
        self.assertEqual(collector['env']['CI_RUN_ID'],'${{ github.run_id }}')
        publisher=workflow('release-images')['jobs']['publish']
        downloads=[s['with'].get('name') for s in publisher['steps'] if s.get('uses','').startswith('actions/download-artifact@')]
        self.assertIn('verified-release-packages',downloads)
        self.assertIn('verified-release-images',downloads)
        self.assertNotIn('manual-development-images',downloads)

    def test_nested_reusable_workflows_never_request_more_permissions_than_callers(self):
        levels = {'none':0,'read':1,'write':2}
        def check(name):
            document = workflow(name)
            for job_name,job in document['jobs'].items():
                if not job.get('uses','').startswith('./.github/workflows/'):
                    continue
                child_name = Path(job['uses']).stem
                child = workflow(child_name)
                granted = job.get('permissions',document.get('permissions',{}))
                requested = [child.get('permissions',{})]+[j.get('permissions',{}) for j in child['jobs'].values()]
                for scopes in requested:
                    for scope,level in scopes.items():
                        self.assertGreaterEqual(levels[granted.get(scope,'none')],levels[level],
                            f'{name}/{job_name} exceeds {scope} permission')
                check(child_name)
        check('ci')
        check('manual-development-release')

    def test_all_reusable_call_inputs_exist_and_have_matching_types(self):
        for path in (ROOT/'.github/workflows').glob('*.yml'):
            document=yaml.safe_load(path.read_text())
            for job in document['jobs'].values():
                if not job.get('uses','').startswith('./.github/workflows/'):
                    continue
                called=workflow(Path(job['uses']).stem)
                schema=(called.get('on',called.get(True,{})).get('workflow_call') or {}).get('inputs',{})
                for key,value in job.get('with',{}).items():
                    self.assertIn(key,schema,f'{path.name}: unsupported input {key}')
                    if schema[key]['type']=='boolean':
                        if isinstance(value,str) and value.startswith('${{') and value.endswith('}}'):
                            self.assertIn('fromJSON(needs.validate.outputs.request)',value)
                        else: self.assertIsInstance(value,bool)
