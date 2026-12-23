# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import copy
import hashlib
import json
import os
import io
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import yaml

from tools.release import development, development_source


class SameRunReleaseTests(unittest.TestCase):
    def test_publisher_refuses_substituted_source_version_or_controller(self):
        selected=dict(commit='a'*40,sourceCommit='a'*40,sourceBranch='feature/test',version='3.0.0-dev.test.1',
                      runId='123',runAttempt='1',branchAlias='test')
        metadata=dict(**selected,publisherCommit='c'*40,verification='passed',tests='passed')
        with patch.object(development_source,'load',return_value=selected),patch.object(development_source,'verify'):
            self.assertEqual(development.publication_source(metadata,'c'*40),'a'*40)
            for field in ('commit','sourceCommit','sourceBranch','version','runId','runAttempt','branchAlias','publisherCommit','verification','tests'):
                with self.subTest(field=field):
                    with self.assertRaisesRegex(ValueError,'immutable same-run'):
                        development.publication_source({**metadata,field:'substituted'},'c'*40)

    def test_development_chart_registry_is_prepared_before_qualification(self):
        from tools.release import compiled_chart as helm
        source = helm.ROOT/'deploy/helm/olo-toolgate'
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            import shutil
            shutil.copytree(source, root/'deploy/helm/olo-toolgate')
            with patch.object(helm, 'ROOT', root):
                chart = helm.prepare('ololab')
            for name in ('values.yaml',):
                self.assertEqual(yaml.safe_load((chart/name).read_text())['global']['imageRegistry'], 'ololab')
                self.assertNotEqual((chart/name).read_bytes(), (source/name).read_bytes())

    def test_invalid_registry_is_rejected_before_preparing_a_chart(self):
        from tools.release import compiled_chart as helm
        with tempfile.TemporaryDirectory() as temporary, patch.object(helm, 'ROOT', Path(temporary)):
            for registry in ('', '../escape', 'https://private.invalid', 'registry/user'):
                with self.subTest(registry=registry), self.assertRaisesRegex(ValueError, 'public Docker Hub'):
                    helm.prepare(registry)
            self.assertFalse((Path(temporary)/'build').exists())

    def test_chart_traversal_is_rejected_without_extraction(self):
        from tools.release import compiled_chart
        with tempfile.TemporaryDirectory() as temporary:
            archive = Path(temporary)/'chart.tgz'
            with tarfile.open(archive, 'w:gz') as output:
                member = tarfile.TarInfo('olo-toolgate/../../escaped')
                member.size = 1
                output.addfile(member, io.BytesIO(b'x'))
            with self.assertRaisesRegex(ValueError, 'Unsafe Helm'):
                compiled_chart.verify(archive, '3.0.0-dev.1', 'ololab')
            self.assertFalse((Path(temporary)/'escaped').exists())

    def setUp(self):
        self.controller='c'*40
        self.source='a'*40
        self.workflow=dict(head_sha=self.controller,event='workflow_dispatch',
                           path='.github/workflows/manual-development-release.yml')
        workflow=yaml.safe_load((Path(__file__).resolve().parents[2]/
            '.github/workflows/manual-development-release.yml').read_text(encoding='utf-8'))
        image_job=workflow['jobs']['build']
        self.image_gate=image_job.get('name','build')+' / verify'
        required=['preflight / metadata','foundation / check','native / public-bundle',self.image_gate]
        platforms=['x86_64-unknown-linux-gnu','aarch64-unknown-linux-gnu','x86_64-pc-windows-msvc',
                   'aarch64-pc-windows-msvc','x86_64-apple-darwin','aarch64-apple-darwin']
        self.jobs=[dict(name=name,status='completed',conclusion='success') for name in
                   required+['native / native (runner, '+target+', binary)' for target in platforms]]

    def select(self, run_id=123):
        with patch.dict(os.environ,GITHUB_RUN_ID='123'), \
                patch.object(development_source,'load',return_value=dict(commit=self.source)), \
                patch.object(development_source,'verify'), \
                patch.object(development,'api',side_effect=[self.workflow,dict(jobs=self.jobs)]):
            return development.same_run('olo-labs/olo',self.source,self.controller,run_id)

    def test_only_this_controllers_qualified_artifacts_are_selected(self):
        self.assertEqual(set(self.select().values()),{123})
        with self.assertRaisesRegex(ValueError,'own producing run'): self.select(124)
        for field,value in [('head_sha','d'*40),('path','.github/workflows/ci-manual.yml'),('event','push')]:
            with self.subTest(field=field):
                original=self.workflow[field];self.workflow[field]=value
                with self.assertRaisesRegex(ValueError,'manual release controller'): self.select()
                self.workflow[field]=original

    def test_failed_missing_or_foreign_platforms_stop_publication(self):
        good=copy.deepcopy(self.jobs)
        for index in (0,1,2,3,4):
            with self.subTest(index=index):
                self.jobs=copy.deepcopy(good);self.jobs[index]['conclusion']='failure'
                with self.assertRaises(ValueError): self.select()
        self.jobs=good[:-1]
        with self.assertRaisesRegex(ValueError,'six same-run'): self.select()
        self.jobs=copy.deepcopy(good);self.jobs[-1]['name']=self.jobs[-2]['name']
        with self.assertRaisesRegex(ValueError,'six same-run'): self.select()

    def test_image_gate_must_use_github_display_name_and_complete_successfully(self):
        good=copy.deepcopy(self.jobs)
        image=next(job for job in self.jobs if job['name']==self.image_gate)
        for status,conclusion in [('completed','failure'),('completed','skipped'),('in_progress',None)]:
            with self.subTest(status=status,conclusion=conclusion):
                image.update(status=status,conclusion=conclusion)
                with self.assertRaisesRegex(ValueError,self.image_gate):self.select()
        self.jobs=good
        next(job for job in self.jobs if job['name']==self.image_gate)['name']='build / verify'
        with self.assertRaisesRegex(ValueError,self.image_gate):self.select()

    def test_collector_passes_immutable_binary_version_to_client_validation(self):
        version='3.0.0-dev.96'
        class ReachedClientValidation(Exception):pass
        with tempfile.TemporaryDirectory() as temporary:
            output=Path(temporary)/'publication'
            def run(*args,**kwargs):
                if args[:3]==('git','rev-parse','HEAD'):
                    from types import SimpleNamespace
                    return SimpleNamespace(stdout=self.controller+'\n')
                if 'tools/client/manifest.py' in args:
                    self.assertEqual(args[-2:],('--version',version))
                    raise ReachedClientValidation
            with patch.object(development,'OUTPUT',output), \
                 patch.object(development,'coordinates',return_value=('owner/repo',self.controller,'owner')), \
                 patch.object(development_source,'load',return_value=dict(commit=self.source,binaryVersion=version)), \
                 patch.object(development,'same_run',return_value=dict.fromkeys(development.WORKFLOWS,123)), \
                 patch.object(development,'run',side_effect=run), \
                 patch.dict(os.environ,GITHUB_REF='refs/heads/main'):
                with self.assertRaises(ReachedClientValidation):development.prepare(123,same_release=True)

    def test_publication_hashes_final_assets_after_emitting_registry_digests(self):
        from tools.release import github_release, images, isolated_images
        version='3.0.0-dev.96'
        selected=dict(commit=self.source,sourceCommit=self.source,sourceBranch='main',
                      version=version,runId='123',runAttempt='1',branchAlias='main-fixture')
        metadata=dict(**selected,publisherCommit=self.controller,verification='passed',tests='passed',
                      releaseTag='v'+version,dockerTag=version,mavenVersion=version,binaryVersion=version)
        core={name:'registry.invalid/'+name+'@sha256:'+'b'*64 for name in development.IMAGES}
        isolated={name:'registry.invalid/'+name+'@sha256:'+'d'*64
                  for name in ('tool_host','jvm_worker','invocation_broker')}
        promotion=dict(version=version,pythonImage='registry.invalid/python@sha256:'+'e'*64,
                       producerRun=dict(id=123))
        for emit_outputs in (True,False):
            with self.subTest(emit_outputs=emit_outputs),tempfile.TemporaryDirectory() as temporary:
                output=Path(temporary);assets=output/'assets';assets.mkdir()
                (assets/'development-release.json').write_text(json.dumps(metadata),encoding='utf-8')
                (assets/'compatibility.json').write_text('{}',encoding='utf-8')
                (assets/'RELEASE-NOTES.md').write_text('Tested release notes',encoding='utf-8')
                (assets/'sample.olo').write_bytes(b'checked portable bot bytes')
                (assets/f'olo-{version}.tgz').write_bytes(b'checked OLO chart bytes')
                (assets/f'olo-device-{version}.tgz').write_bytes(b'checked device chart bytes')
                evidence=output/'isolated/evidence'
                for relative in ('sandbox/conformance.json','deployment/conformance.json',
                                 'managed-runtime-image/image.json'):
                    path=evidence/relative;path.parent.mkdir(parents=True,exist_ok=True)
                    path.write_text('{}',encoding='utf-8')
                github_output=output/'github-output'
                with patch.object(development,'OUTPUT',output), \
                     patch.object(development,'coordinates',return_value=('owner/repo',self.controller,'owner')), \
                     patch.object(development_source,'load',return_value=selected), \
                     patch.object(development,'run') as execute, \
                     patch('tools.release.olo_chart.verify') as verify_olo_chart, \
                     patch('tools.release.olo_chart.publish',return_value='oci://ghcr.io/owner/charts-dev/olo:'+version) as publish_olo_chart, \
                     patch.object(github_release,'release',return_value=None), \
                     patch.object(github_release,'publish') as publish_release, \
                     patch.object(isolated_images,'verify',return_value=promotion), \
                     patch.object(isolated_images,'publish',return_value=isolated), \
                     patch.object(images,'publish',return_value=core), \
                     patch.dict(os.environ,GITHUB_RUN_ID='123',GITHUB_RUN_ATTEMPT='1',
                                GITHUB_REF='refs/heads/main',GITHUB_OUTPUT=str(github_output) if emit_outputs else ''):
                    development.publish()
                    self.assertEqual(publish_release.call_count,1)
                    self.assertIs(publish_release.call_args.kwargs['finalize'],False)
                    self.assertEqual(publish_release.call_args.args[3],self.source)
                    sums=dict(line.split(maxsplit=1)[::-1] for line in (assets/'SHA256SUMS').read_text().splitlines())
                    self.assertEqual(set(sums),{p.name for p in assets.iterdir() if p.name!='SHA256SUMS'})
                    for name,checksum in sums.items():
                        self.assertEqual(checksum,hashlib.sha256((assets/name).read_bytes()).hexdigest())
                    published=json.loads((assets/'development-release.json').read_text())
                    self.assertEqual(published['images'],core|isolated)
                    self.assertEqual(published['helm'], 'oci://ghcr.io/owner/charts-dev/olo-toolgate:'+version)
                    self.assertIn('--env', execute.call_args.args)
                    self.assertIn('HELM_REGISTRY=oci://ghcr.io/owner/charts-dev', execute.call_args.args)
                    self.assertEqual(published['isolatedJava']['marketplaceAcceptance'],'pending')
                    self.assertEqual(json.loads((assets/'compatibility.json').read_text())['gatewayImage'],core['gateway'])
                    if emit_outputs:
                        expected=''.join(f'{name}_image={ref.split("@")[0]}\n{name}_digest={ref.split("@")[1]}\n'
                                         for name,ref in (isolated|core).items())
                        self.assertEqual(github_output.read_text(),expected)
                    else:self.assertFalse(github_output.exists())
                    self.assertEqual(execute.call_count,1)  # Existing Gateway chart publisher is retained.
                    self.assertEqual(verify_olo_chart.call_count,2)
                    self.assertEqual(publish_olo_chart.call_count,2)
                    development.finalize_development()
                    self.assertEqual(publish_release.call_count,2)
                    self.assertNotIn('finalize',publish_release.call_args.kwargs)
