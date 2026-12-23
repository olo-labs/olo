# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Catalog ownership publication requires public chart access and explicit metadata."""
import os
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import yaml
from tools.release import artifacthub


class ArtifactHubMetadataTests(unittest.TestCase):
    def test_manual_metadata_publication_does_not_require_rc_admission(self):
        root = Path(__file__).resolve().parents[2]
        workflow = yaml.load((root/'.github/workflows/artifacthub.yml').read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(set(workflow['on']), {'workflow_dispatch'})
        self.assertEqual(set(workflow['jobs']), {'metadata'})
        job = workflow['jobs']['metadata']
        self.assertNotIn('needs', job)
        self.assertEqual(job['if'], "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && vars.TOOLGATE_CI_ENABLED == 'true'")
        self.assertEqual(job['environment'], 'production-release')
        self.assertEqual(job['permissions'], {'contents': 'read', 'packages': 'write'})
        self.assertEqual(workflow['permissions'], {'contents': 'read'})
        self.assertEqual(workflow['concurrency']['cancel-in-progress'], 'false')
        release = yaml.load((root/'.github/workflows/build-release.yml').read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(workflow['concurrency']['group'], release['jobs']['publish']['concurrency']['group'])
        self.assertFalse(any('admission.py' in step.get('run', '') for step in job['steps']))

    def test_each_chart_uses_anonymous_pull_before_authenticated_metadata_publication(self):
        for chart in ('olo','olo-toolgate','olo-device'):
            with self.subTest(chart=chart),patch.dict(os.environ,GITHUB_REPOSITORY='olo-labs/olo',GITHUB_ACTOR='fixture',GH_TOKEN='private-fixture'),patch.object(artifacthub.subprocess,'run') as run:
                artifacthub.publish('12345678-1234-4234-8234-123456789abc','Fixture owner','owner@example.invalid','2.0.0-beta.5',chart)
                calls=run.call_args_list
                self.assertEqual(calls[0].args[0][:3],['helm','pull','oci://ghcr.io/olo-labs/charts/'+chart])
                self.assertTrue(calls[0].kwargs['env']['HELM_REGISTRY_CONFIG'].endswith('anonymous-helm.json'))
                self.assertTrue(calls[0].kwargs['env']['DOCKER_CONFIG'].endswith('anonymous-docker'))
                self.assertIn('ghcr.io/olo-labs/charts/'+chart+':artifacthub.io',calls[2].args[0])
                self.assertTrue(calls[3].args[0][:2]==['oras','logout'])

    def test_invalid_chart_or_owner_never_reaches_a_registry(self):
        with patch.object(artifacthub.subprocess,'run') as run:
            with self.assertRaises(ValueError):artifacthub.publish('not-issued','owner','owner@example.invalid','2.0.0','outside')
            with self.assertRaises(ValueError):artifacthub.metadata('12345678-1234-4234-8234-123456789abc','owner\nother','owner@example.invalid')
            run.assert_not_called()

    def test_development_chart_is_excluded_from_public_catalog(self):
        for version in ('2.0.0-dev.123', '2.0.0-dev-branch-fix-x.123'):
            with self.subTest(version=version), patch.dict(os.environ, GITHUB_REPOSITORY='olo-labs/olo'), \
                    patch.object(artifacthub.subprocess, 'run') as run:
                with self.assertRaisesRegex(ValueError, 'Development charts'):
                    artifacthub.publish('12345678-1234-4234-8234-123456789abc',
                                        'Fixture owner', 'owner@example.invalid', version)
                run.assert_not_called()

    def test_public_metadata_requires_anonymous_access_correct_media_digest_id_and_owners(self):
        from tools.release import chart_signing
        for chart, repository_id in artifacthub.REPOSITORIES.items():
            for change in ('none', 'id', 'owners', 'owner', 'owner-type', 'digest', 'size', 'media', 'config', 'root-media'):
                with self.subTest(chart=chart, change=change):
                    document = artifacthub.metadata(repository_id, 'Fixture owner', 'owner@example.invalid')
                    if change == 'id':
                        document['repositoryID'] = artifacthub.REPOSITORIES['olo' if chart != 'olo' else 'olo-device']
                    if change == 'owners':
                        document['owners'] = []
                    if change == 'owner':
                        document['owners'][0]['email'] = 'invalid'
                    if change == 'owner-type':
                        document['owners'][0]['name'] = ['invalid']
                    raw = json.dumps(document).encode()
                    digest = 'sha256:'+hashlib.sha256(raw).hexdigest()
                    manifest = dict(schemaVersion=2, config=dict(mediaType=artifacthub.CONFIG_TYPE),
                                    layers=[dict(mediaType=artifacthub.LAYER_TYPE, digest=digest, size=len(raw))])
                    if change in ('digest', 'size', 'media'):
                        key = 'mediaType' if change == 'media' else change
                        manifest['layers'][0][key] = {'digest':'sha256:'+'0'*64, 'size':len(raw)+1, 'mediaType':'wrong'}[key]
                    if change == 'config':
                        manifest['config']['mediaType'] = 'wrong'
                    if change == 'root-media':
                        manifest['mediaType'] = 'application/vnd.oci.image.index.v1+json'
                    def read(url, maximum, token=None):
                        self.assertIn('olo-labs/charts/'+chart, url)
                        if '/token?' in url:
                            self.assertIsNone(token)
                            return b'{"token":"anonymous"}'
                        self.assertEqual(token, 'anonymous')
                        return json.dumps(manifest).encode() if '/manifests/' in url else raw
                    with patch.object(chart_signing, 'public_read', side_effect=read):
                        if change == 'none':
                            self.assertEqual(artifacthub.public_metadata(chart), document)
                        else:
                            with self.assertRaises(ValueError):
                                artifacthub.public_metadata(chart)


if __name__=='__main__':unittest.main()
