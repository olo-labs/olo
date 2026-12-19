# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Digest/identity binding and denied chart publication effects."""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import tarfile
import io
import urllib.error
import urllib.request
import unittest
from unittest.mock import patch

from tools.release import artifacthub, chart_signing as signing, pipeline


class ChartSigningTests(unittest.TestCase):
    def setUp(self):
        self.info = dict(version='2.0.1', branch='release/2.x', commit='a'*40, channel='Stable')
        self.environment = dict(GITHUB_REPOSITORY='olo-labs/olo', GITHUB_EVENT_NAME='workflow_dispatch',
            GITHUB_REF='refs/heads/release/2.x', GITHUB_SHA='b'*40,
            GITHUB_WORKFLOW_REF='olo-labs/olo/.github/workflows/build-release.yml@refs/heads/release/2.x',
            GITHUB_ACTOR='publisher', GH_TOKEN='private-fixture', GITHUB_TOKEN='private-fixture',
            ACTIONS_ID_TOKEN_REQUEST_TOKEN='oidc-fixture', ACTIONS_ID_TOKEN_REQUEST_URL='https://example.invalid/oidc',
            COSIGN_REPOSITORY='attacker.invalid/elsewhere', SIGSTORE_ID_TOKEN='unreviewed-identity')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.assets = Path(self.temp.name)
        self.ownership = {name: artifacthub.metadata(repository_id, 'Fixture owner', 'owner@example.invalid')
                          for name, repository_id in artifacthub.REPOSITORIES.items()}
        ownership = patch.object(artifacthub, 'public_metadata', side_effect=lambda name: self.ownership[name])
        ownership.start()
        self.addCleanup(ownership.stop)
        self.raw = {}
        self.expected = {}
        for name in signing.CHARTS:
            content = ('qualified '+name).encode()
            (self.assets/f'{name}-2.0.1.tgz').write_bytes(content)
            digest = 'sha256:'+hashlib.sha256(content).hexdigest()
            raw = json.dumps(dict(schemaVersion=2, mediaType='application/vnd.oci.image.manifest.v1+json',
                config=dict(mediaType=signing.HELM_CONFIG),
                layers=[dict(mediaType=signing.HELM_LAYER, size=len(content), digest=digest)])).encode()
            self.raw[name] = raw
            self.expected[name] = dict(reference='ghcr.io/olo-labs/charts/'+name+'@sha256:'+hashlib.sha256(raw).hexdigest(), archiveSha256=digest)

    def read(self, url, maximum, token=None):
        if '/token?' in url:
            self.assertIsNone(token)
            return b'{"token":"anonymous-registry-token"}'
        self.assertEqual(token, 'anonymous-registry-token')
        name = url.split('/charts/')[1].split('/')[0]
        if '/manifests/' in url:
            return self.raw[name]
        self.assertIn('/blobs/sha256:', url)
        return (self.assets/f'{name}-2.0.1.tgz').read_bytes()

    def test_all_three_charts_are_signed_by_digest_and_verified_without_credentials(self):
        calls = []
        def execute(*args, **kwargs):
            if ':artifacthub.io' in ' '.join(args):
                document = json.loads((kwargs['cwd']/'artifacthub-repo.yml').read_text())
                name = args[4].split('/charts/')[1].split(':')[0]
                self.assertEqual(document, self.ownership[name])
                self.assertIn('config.yaml:'+artifacthub.CONFIG_TYPE, args)
                self.assertIn('artifacthub-repo.yml:'+artifacthub.LAYER_TYPE, args)
            calls.append((args, kwargs))
        with patch.dict(os.environ, self.environment, clear=True), patch.object(signing, 'public_read', side_effect=self.read), patch.object(signing, 'execute', side_effect=execute):
            receipt = signing.sign_release(self.info, self.assets)
            signing.verify_release(self.info, self.assets, receipt)
        self.assertEqual(receipt['charts'], self.expected)
        self.assertEqual(receipt['sourceCommit'], 'a'*40)
        sign = [args for args, _ in calls if args[:2] == ('cosign', 'sign')]
        self.assertEqual([args[-1] for args in sign], [item['reference'] for item in self.expected.values()])
        self.assertTrue(all('--new-bundle-format=true' in args for args in sign))
        checks = [(args, kwargs) for args, kwargs in calls if args[:2] == ('cosign', 'verify')]
        self.assertEqual(len(checks), 6)
        for args, kwargs in checks:
            self.assertIn('https://github.com/'+self.environment['GITHUB_WORKFLOW_REF'], args)
            self.assertEqual(args[args.index('--certificate-github-workflow-sha')+1], 'b'*40)
            self.assertIn('sourceCommit='+'a'*40, args)
            self.assertIn(signing.ISSUER, args)
            for key in self.environment:
                if key.startswith(('ACTIONS_ID_TOKEN_', 'COSIGN_', 'SIGSTORE_')) or key in ('GH_TOKEN', 'GITHUB_TOKEN'):
                    self.assertNotIn(key, kwargs['env'])
        for _, kwargs in calls:
            self.assertFalse(Path(kwargs['env']['DOCKER_CONFIG']).exists())
            self.assertNotIn('COSIGN_REPOSITORY', kwargs['env'])

    def test_foreign_workflow_fork_pr_ref_or_commits_never_reach_registry_or_signer(self):
        changes = [('GITHUB_REPOSITORY', 'fork/olo'), ('GITHUB_EVENT_NAME', 'pull_request'),
            ('GITHUB_REF', 'refs/pull/123/merge'), ('GITHUB_SHA', 'unknown'),
            ('GITHUB_WORKFLOW_REF', 'olo-labs/olo/.github/workflows/untrusted.yml@refs/heads/release/2.x')]
        for field, value in changes:
            with self.subTest(field=field), patch.dict(os.environ, {**self.environment, field:value}, clear=True), patch.object(signing, 'public_read') as read, patch.object(signing, 'execute') as execute:
                with self.assertRaises(ValueError):
                    signing.sign_release(self.info, self.assets)
                read.assert_not_called(); execute.assert_not_called()

    def test_new_versions_are_exposed_only_after_all_three_signatures_verify(self):
        calls = []; promoted = set()
        for name in signing.CHARTS:
            buffer = io.BytesIO()
            with tarfile.open(fileobj=buffer, mode='w:gz') as archive:
                content = ('name: '+name+'\nversion: 2.0.1\n').encode()
                item = tarfile.TarInfo(name+'/Chart.yaml'); item.size = len(content)
                archive.addfile(item, io.BytesIO(content))
            (self.assets/f'{name}-2.0.1.tgz').write_bytes(buffer.getvalue())
        def public(name, version, archive, *, tag=None):
            if tag is None and name not in promoted:
                url = 'https://ghcr.io/v2/olo-labs/charts/'+name+'/manifests/'+version
                raise urllib.error.HTTPError(url, 404, 'not found', {}, None)
            return self.expected[name]
        def execute(*args, **kwargs):
            calls.append(args)
            if args[:2] == ('oras', 'tag'):
                self.assertEqual(sum(call[:2] == ('cosign', 'verify') for call in calls), 3)
                self.assertEqual(sum(':artifacthub.io' in ' '.join(call) for call in calls), 3)
                self.assertEqual(artifacthub.public_metadata.call_count, 6)
                promoted.add(args[-2].split('/charts/')[1].split('@')[0])
        with patch.dict(os.environ, self.environment, clear=True), patch.object(signing, 'public_chart', side_effect=public), patch.object(signing, 'execute', side_effect=execute):
            signing.sign_release(self.info, self.assets)
        self.assertEqual(promoted, set(signing.CHARTS))
        stages = [args for args in calls if args[:2] == ('oras', 'push') and ':candidate-' in args[-2]]
        self.assertEqual(len(stages), 3)
        self.assertTrue(all(':candidate-' in args[-2] for args in stages))

    def test_metadata_failure_prevents_every_version_tag(self):
        for failure in ('read', 'push', 'readback'):
            calls = []
            reads = []
            def ownership(name):
                reads.append(name)
                if failure == 'read' and name == 'olo-device':
                    raise ValueError('metadata unavailable')
                if failure == 'readback' and len(reads) > 3:
                    return {**self.ownership[name], 'repositoryID': 'changed'}
                return self.ownership[name]
            def execute(*args, **kwargs):
                calls.append(args)
                if failure == 'push' and ':artifacthub.io' in ' '.join(args):
                    raise subprocess.CalledProcessError(1, args)
            with self.subTest(failure=failure), patch.dict(os.environ, self.environment, clear=True), \
                    patch.object(signing, 'public_read', side_effect=self.read), \
                    patch.object(artifacthub, 'public_metadata', side_effect=ownership), \
                    patch.object(signing, 'execute', side_effect=execute):
                with self.assertRaises((ValueError, subprocess.CalledProcessError)):
                    signing.sign_release(self.info, self.assets)
            self.assertFalse(any(args[:2] == ('oras', 'tag') for args in calls))
            if failure == 'read':
                self.assertFalse(any(':artifacthub.io' in ' '.join(args) for args in calls))

    def test_unauthorized_or_uncertain_registry_response_is_not_absence(self):
        url = 'https://ghcr.io/v2/olo-labs/charts/olo/manifests/2.0.1'
        for code, endpoint in ((401, url), (403, url), (500, url), (404, 'https://ghcr.io/token')):
            with self.subTest(code=code, endpoint=endpoint), patch.dict(os.environ, self.environment, clear=True), patch.object(signing, 'public_chart', side_effect=urllib.error.HTTPError(endpoint, code, 'fixture', {}, None)), patch.object(signing, 'execute') as execute:
                with self.assertRaises(urllib.error.HTTPError):
                    signing.sign_release(self.info, self.assets)
                execute.assert_not_called()

    def test_development_unknown_chart_and_missing_oidc_are_denied(self):
        with patch.dict(os.environ, self.environment, clear=True), patch.object(signing, 'execute') as execute:
            with self.assertRaises(ValueError):
                signing.authority({**self.info, 'version':'2.0.1-dev.1'})
            with self.assertRaises(ValueError):
                signing.public_chart('foreign', '2.0.1', self.assets/'missing')
            os.environ.pop('ACTIONS_ID_TOKEN_REQUEST_TOKEN')
            with self.assertRaises(ValueError):
                signing.sign_release(self.info, self.assets)
            execute.assert_not_called()

    def test_current_helm_manifest_may_omit_the_optional_root_media_type(self):
        document = json.loads(self.raw['olo']); document.pop('mediaType')
        self.raw['olo'] = json.dumps(document).encode()
        with patch.object(signing, 'public_read', side_effect=self.read):
            record = signing.public_chart('olo', '2.0.1', self.assets/'olo-2.0.1.tgz')
        self.assertTrue(record['reference'].endswith(hashlib.sha256(self.raw['olo']).hexdigest()))

    def test_public_registry_redirect_drops_authorization_and_refuses_http(self):
        request = urllib.request.Request('https://ghcr.io/blob', headers={'Authorization':'Bearer fixture'})
        handler = signing.PublicRedirects()
        redirected = handler.redirect_request(request, None, 302, 'found', {}, 'https://cdn.example.invalid/blob')
        self.assertIsNone(redirected.get_header('Authorization'))
        with self.assertRaises(ValueError):
            handler.redirect_request(request, None, 302, 'found', {}, 'http://cdn.example.invalid/blob')

    def test_any_different_remote_layer_prevents_every_signature(self):
        for change in ('digest', 'size', 'mediaType', 'extra-layer', 'config', 'content'):
            with self.subTest(change=change):
                def read(url, maximum, token=None):
                    raw = self.read(url, maximum, token)
                    if '/charts/olo-device/' in url and '/manifests/' in url:
                        doc = json.loads(raw)
                        if change in ('digest', 'size', 'mediaType'):
                            doc['layers'][0][change] = 'wrong'
                        elif change == 'extra-layer':
                            doc['layers'].append(doc['layers'][0])
                        elif change == 'config':
                            doc['config']['mediaType'] = 'not-helm'
                        raw = json.dumps(doc).encode()
                    if change == 'content' and '/charts/olo-device/blobs/' in url:
                        raw = b'tampered'
                    return raw
                with patch.dict(os.environ, self.environment, clear=True), patch.object(signing, 'public_read', side_effect=read), patch.object(signing, 'execute') as execute:
                    with self.assertRaises(ValueError):
                        signing.sign_release(self.info, self.assets)
                    execute.assert_not_called()

    def test_signature_failure_stops_later_charts_and_removes_private_configuration(self):
        calls = []
        def execute(*args, **kwargs):
            calls.append((args, kwargs))
            if args[:2] == ('cosign', 'verify'):
                raise subprocess.CalledProcessError(1, args)
        with patch.dict(os.environ, self.environment, clear=True), patch.object(signing, 'public_read', side_effect=self.read), patch.object(signing, 'execute', side_effect=execute):
            with self.assertRaises(subprocess.CalledProcessError):
                signing.sign_release(self.info, self.assets)
        self.assertEqual(sum(args[:2] == ('cosign', 'sign') for args, _ in calls), 1)
        self.assertFalse(Path(calls[0][1]['env']['DOCKER_CONFIG']).parent.exists())

    def test_missing_tampered_or_other_source_receipt_is_rejected(self):
        with patch.dict(os.environ, self.environment, clear=True), patch.object(signing, 'public_read', side_effect=self.read), patch.object(signing, 'execute'):
            receipt = signing.sign_release(self.info, self.assets)
        altered = []
        for key in ('version', 'identity', 'issuer', 'publisherCommit', 'sourceCommit', 'schemaVersion'):
            item = copy.deepcopy(receipt); item[key] = 'wrong'; altered.append(item)
        item = copy.deepcopy(receipt); item['charts'].pop('olo-device'); altered.append(item)
        item = copy.deepcopy(receipt); item['charts']['olo']['reference'] = 'ghcr.io/olo-labs/charts/olo:2.0.1'; altered.append(item)
        for candidate in [None, *altered]:
            with patch.dict(os.environ, self.environment, clear=True), patch.object(signing, 'public_read', side_effect=self.read), patch.object(signing, 'execute') as execute:
                with self.assertRaises(ValueError):
                    signing.verify_release(self.info, self.assets, candidate)
                execute.assert_not_called()

    def test_invalid_live_signature_prevents_release_tag_or_github_release(self):
        root = self.assets
        release = root/'build/publication/assets'; release.mkdir(parents=True)
        (release/'registry-publication.json').write_text(json.dumps(dict(commit=self.info['commit'], version=self.info['version'])))
        with patch.object(pipeline, 'ROOT', root), patch.object(pipeline, 'validate_bundle', return_value=self.info), patch.object(pipeline, 'verified_files'), patch.object(signing, 'verify_release', side_effect=ValueError('wrong signer')), patch.object(pipeline.prepare, 'create_tag') as tag, patch.object(pipeline.github_release, 'publish') as publish:
            with self.assertRaisesRegex(ValueError, 'wrong signer'):
                pipeline.finalize()
            tag.assert_not_called(); publish.assert_not_called()


if __name__ == '__main__':
    unittest.main()
