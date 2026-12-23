# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Sign the exact publicly readable, qualified Helm OCI manifests."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import urllib.parse
import urllib.request
import urllib.error

CHARTS = ('olo', 'olo-toolgate', 'olo-device')
ISSUER = 'https://token.actions.githubusercontent.com'
WORKFLOW = '.github/workflows/build-release.yml'
HELM_CONFIG = 'application/vnd.cncf.helm.config.v1+json'
HELM_LAYER = 'application/vnd.cncf.helm.chart.content.v1.tar+gzip'
SHA = re.compile(r'[0-9a-f]{40}')


def authority(info):
    """Only the protected production publisher may create chart signatures."""
    repository = os.environ.get('GITHUB_REPOSITORY', '')
    ref = os.environ.get('GITHUB_REF', '')
    workflow = repository+'/'+WORKFLOW+'@'+ref
    if (repository.lower() != 'olo-labs/olo'
            or os.environ.get('GITHUB_EVENT_NAME') != 'workflow_dispatch'
            or not re.fullmatch(r'release/[A-Za-z0-9._-]+', info['branch'])
            or ref != 'refs/heads/'+info['branch']
            or os.environ.get('GITHUB_WORKFLOW_REF') != workflow
            or not SHA.fullmatch(os.environ.get('GITHUB_SHA', ''))
            or not SHA.fullmatch(info['commit'])):
        raise ValueError('Chart signing requires the protected production release workflow')
    from tools.release.chart_registry import registry
    if registry('olo-labs', info['version']) != 'oci://ghcr.io/olo-labs/charts':
        raise ValueError('Only public release charts may use production chart signing')
    return dict(identity='https://github.com/'+workflow, issuer=ISSUER,
                publisherCommit=os.environ['GITHUB_SHA'], sourceCommit=info['commit'])


class PublicRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, url):
        if urllib.parse.urlsplit(url).scheme != 'https':
            raise ValueError('Insecure public registry redirect')
        redirected = super().redirect_request(request, response, code, message, headers, url)
        if redirected is not None and urllib.parse.urlsplit(url).netloc != urllib.parse.urlsplit(request.full_url).netloc:
            redirected.remove_header('Authorization')
        return redirected


def public_read(url, maximum, token=None):
    headers = {'Accept': 'application/vnd.oci.image.manifest.v1+json'}
    if token:
        headers['Authorization'] = 'Bearer '+token
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.build_opener(PublicRedirects()).open(request, timeout=60) as response:
        data = response.read(maximum+1)
    if len(data) > maximum:
        raise ValueError('Public registry response exceeds its expected size')
    return data


def public_chart(name, version, archive, *, tag=None):
    if name not in CHARTS:
        raise ValueError('Unknown public chart')
    from tools.release.chart_registry import registry
    if registry('olo-labs', version) != 'oci://ghcr.io/olo-labs/charts':
        raise ValueError('Not a public chart version')
    repository = 'olo-labs/charts/'+name
    # No ambient registry credentials: private artifacts must fail this check.
    token = json.loads(public_read('https://ghcr.io/token?service=ghcr.io&scope=repository:'+repository+':pull', 65536))['token']
    base = 'https://ghcr.io/v2/'+repository
    if tag is not None and not re.fullmatch(r'candidate-[0-9a-f]{64}', tag):
        raise ValueError('Invalid staged chart tag')
    raw = public_read(base+'/manifests/'+(tag or version.replace('+', '_')), 1024*1024, token)
    manifest = json.loads(raw)
    layers = manifest.get('layers', [])
    if (manifest.get('schemaVersion') != 2
            or manifest.get('mediaType', 'application/vnd.oci.image.manifest.v1+json') != 'application/vnd.oci.image.manifest.v1+json'
            or manifest.get('config', {}).get('mediaType') != HELM_CONFIG
            or len(layers) != 1 or layers[0].get('mediaType') != HELM_LAYER):
        raise ValueError('Expected a single Helm chart content layer')
    qualified = Path(archive).read_bytes()
    checksum = 'sha256:'+hashlib.sha256(qualified).hexdigest()
    if layers[0].get('digest') != checksum or layers[0].get('size') != len(qualified):
        raise ValueError('Public chart layer differs from the qualified archive')
    content = public_read(base+'/blobs/'+checksum, len(qualified), token)
    if content != qualified:
        raise ValueError('Public chart bytes differ from the qualified archive')
    digest = 'sha256:'+hashlib.sha256(raw).hexdigest()
    return dict(reference='ghcr.io/'+repository+'@'+digest, archiveSha256=checksum)


def execute(*args, **kwargs):
    return subprocess.run(args, check=True, text=True, capture_output=True, timeout=180, **kwargs)


def verify_signature(record, trust, *, env):
    reference = record['reference']
    if not re.fullmatch(r'ghcr\.io/olo-labs/charts/(?:olo|olo-toolgate|olo-device)@sha256:[0-9a-f]{64}', reference):
        raise ValueError('Chart verification requires an immutable public OCI digest')
    execute('cosign', 'verify', '--certificate-identity', trust['identity'],
            '--certificate-oidc-issuer', ISSUER,
            '--certificate-github-workflow-sha', trust['publisherCommit'],
            '--certificate-github-workflow-trigger', 'workflow_dispatch',
            '-a', 'sourceCommit='+trust['sourceCommit'], '--output', 'json', reference, env=env)


def anonymous_environment(folder):
    environment = dict(os.environ, DOCKER_CONFIG=str(folder))
    # Public verification has neither registry credentials nor signing authority.
    for key in list(environment):
        if key.startswith(('COSIGN_', 'SIGSTORE_', 'ACTIONS_ID_TOKEN_')) or key in ('GH_TOKEN', 'GITHUB_TOKEN'):
            environment.pop(key)
    return environment


def published_chart(name, version, archive):
    try:
        return public_chart(name, version, archive)
    except urllib.error.HTTPError as error:
        expected = 'https://ghcr.io/v2/olo-labs/charts/'+name+'/manifests/'+version.replace('+', '_')
        if error.code != 404 or error.url != expected:
            raise
        return None


def sign_release(info, assets):
    trust = authority(info)
    token = os.environ.get('GH_TOKEN', '')
    if not token or not os.environ.get('ACTIONS_ID_TOKEN_REQUEST_TOKEN') or not os.environ.get('ACTIONS_ID_TOKEN_REQUEST_URL'):
        raise ValueError('Protected registry and OIDC signing authority are required')
    assets = Path(assets)
    # A conflicting existing public version must fail before any remote write.
    records = {name: published_chart(name, info['version'], assets/f'{name}-{info["version"]}.tgz') for name in CHARTS}
    with tempfile.TemporaryDirectory(prefix='olo-chart-signing-') as temporary:
        folder = Path(temporary)
        environment = dict(os.environ, DOCKER_CONFIG=str(folder/'publisher'))
        for key in list(environment):
            if key.startswith(('COSIGN_', 'SIGSTORE_')):
                environment.pop(key)
        execute('cosign', 'login', 'ghcr.io', '--username', os.environ['GITHUB_ACTOR'],
                '--password-stdin', input=token, env=environment)
        for name in CHARTS:
            if records[name] is not None:
                continue
            from tools.release.olo_chart import files
            import yaml
            archive = assets/f'{name}-{info["version"]}.tgz'
            metadata = yaml.safe_load(files(archive.read_bytes(), name)[name+'/Chart.yaml'])
            if metadata['name'] != name or metadata['version'] != info['version']:
                raise ValueError('Staged chart identity differs from the qualified release')
            staging = folder/name
            staging.mkdir()
            (staging/'config.json').write_text(json.dumps(metadata), encoding='utf-8')
            shutil.copyfile(archive, staging/archive.name)
            tag = 'candidate-'+hashlib.sha256(archive.read_bytes()).hexdigest()
            # The config and layer follow Helm's OCI media types. ORAS records
            # the actual publication time; only the qualified archive is reused.
            execute('oras', 'push', '--registry-config', str(folder/'publisher/config.json'),
                    '--config', 'config.json:'+HELM_CONFIG, '--artifact-type', HELM_CONFIG,
                    'ghcr.io/olo-labs/charts/'+name+':'+tag, archive.name+':'+HELM_LAYER,
                    cwd=staging, env=environment)
            records[name] = public_chart(name, info['version'], archive, tag=tag)
        for record in records.values():
            execute('cosign', 'sign', '--yes', '--new-bundle-format=true',
                    '-a', 'sourceCommit='+trust['sourceCommit'], record['reference'], env=environment)
            verify_signature(record, trust, env=anonymous_environment(folder/'anonymous'))
        from tools.release.artifacthub import publish_release
        publish_release(folder, execute=execute, env=environment)
        # Artifact Hub ignores candidate tags. Make version tags discoverable
        # only after all three signatures and ownership metadata are verified.
        for name in CHARTS:
            current = published_chart(name, info['version'], assets/f'{name}-{info["version"]}.tgz')
            if current is not None:
                if current != records[name]:
                    raise ValueError('Existing chart version has a different manifest')
                continue
            execute('oras', 'tag', '--registry-config', str(folder/'publisher/config.json'),
                    records[name]['reference'], info['version'].replace('+', '_'), env=environment)
            if public_chart(name, info['version'], assets/f'{name}-{info["version"]}.tgz') != records[name]:
                raise ValueError('Published chart version differs from its signed manifest')
        # The temporary Docker configuration (including credentials) is removed
        # on success, command failure, or verification failure.
    return dict(schemaVersion=1, version=info['version'], **trust, charts=records)


def verify_release(info, assets, receipt):
    trust = authority(info)
    if (not isinstance(receipt, dict) or type(receipt.get('schemaVersion')) is not int or receipt.get('schemaVersion') != 1
            or receipt.get('version') != info['version']
            or any(receipt.get(key) != value for key, value in trust.items())
            or not isinstance(receipt.get('charts'), dict) or set(receipt['charts']) != set(CHARTS)):
        raise ValueError('Missing or mismatched chart signature receipt')
    with tempfile.TemporaryDirectory(prefix='olo-chart-verification-') as temporary:
        for name in CHARTS:
            expected = public_chart(name, info['version'], Path(assets)/f'{name}-{info["version"]}.tgz')
            if receipt['charts'][name] != expected:
                raise ValueError('Chart signature receipt differs from the public qualified chart')
            verify_signature(expected, trust, env=anonymous_environment(Path(temporary)/'anonymous'))
