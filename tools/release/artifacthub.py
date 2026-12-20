# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Publish and verify Artifact Hub ownership metadata before chart discovery."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import uuid

CONFIG_TYPE = 'application/vnd.cncf.artifacthub.config.v1+yaml'
LAYER_TYPE = 'application/vnd.cncf.artifacthub.repository-metadata.layer.v1.yaml'
REPOSITORIES = {
    'olo': '28c7e43b-3cf2-4d1d-99ec-3e84f49b0530',
    'olo-toolgate': '46da9e0e-f328-4caf-969a-efffbd47f22d',
    'olo-device': 'fce6428a-bda2-43f7-a397-f46cf415a434',
}


def public_metadata(chart):
    """Read existing ownership metadata anonymously, bound to its issued ID."""
    from tools.release.chart_signing import public_read
    import yaml
    repository = 'olo-labs/charts/'+chart
    expected_id = REPOSITORIES[chart]
    token = json.loads(public_read('https://ghcr.io/token?service=ghcr.io&scope=repository:'+repository+':pull', 65536))['token']
    base = 'https://ghcr.io/v2/'+repository
    manifest = json.loads(public_read(base+'/manifests/artifacthub.io', 1024*1024, token))
    layers = manifest.get('layers', [])
    if (manifest.get('schemaVersion') != 2
            or manifest.get('mediaType', 'application/vnd.oci.image.manifest.v1+json') != 'application/vnd.oci.image.manifest.v1+json'
            or manifest.get('config', {}).get('mediaType') != CONFIG_TYPE
            or len(layers) != 1 or layers[0].get('mediaType') != LAYER_TYPE
            or not re.fullmatch(r'sha256:[0-9a-f]{64}', layers[0].get('digest', ''))
            or type(layers[0].get('size')) is not int
            or not 0 < layers[0]['size'] <= 1024*1024):
        raise ValueError('Invalid Artifact Hub metadata manifest: '+chart)
    layer = layers[0]
    raw = public_read(base+'/blobs/'+layer['digest'], layer['size'], token)
    if len(raw) != layer['size'] or 'sha256:'+hashlib.sha256(raw).hexdigest() != layer['digest']:
        raise ValueError('Artifact Hub metadata layer differs from its manifest: '+chart)
    document = yaml.safe_load(raw)
    if (not isinstance(document, dict) or document.get('repositoryID') != expected_id
            or not isinstance(document.get('owners'), list) or not document['owners']):
        raise ValueError('Artifact Hub metadata must retain the issued repository ID and owners: '+chart)
    for owner in document['owners']:
        if not isinstance(owner, dict):
            raise ValueError('Invalid Artifact Hub owner: '+chart)
        metadata(expected_id, owner.get('name', ''), owner.get('email', ''))
    return document


def publish_release(folder, *, execute, env):
    """Refresh all three existing registrations before exposing any SemVer tag."""
    # Read all registrations before writing any. Never invent IDs or account
    # details, and never use a new chart version to bootstrap ownership metadata.
    documents = {chart: public_metadata(chart) for chart in REPOSITORIES}
    for chart, document in documents.items():
        staging = Path(folder)/('artifacthub-'+chart)
        staging.mkdir()
        (staging/'artifacthub-repo.yml').write_text(json.dumps(document, indent=2)+'\n', encoding='utf-8')
        (staging/'config.yaml').write_bytes(b'')
        execute('oras', 'push', '--registry-config', str(Path(env['DOCKER_CONFIG'])/'config.json'),
                'ghcr.io/olo-labs/charts/'+chart+':artifacthub.io',
                '--config', 'config.yaml:'+CONFIG_TYPE, 'artifacthub-repo.yml:'+LAYER_TYPE,
                cwd=staging, env=env)
        if public_metadata(chart) != document:
            raise ValueError('Published Artifact Hub ownership metadata differs: '+chart)


def metadata(repository_id, owner_name, owner_email):
    if str(uuid.UUID(repository_id)) != repository_id:
        raise ValueError('Artifact Hub repository ID must be a canonical UUID')
    if (not isinstance(owner_name, str) or not isinstance(owner_email, str)
            or not owner_name.strip() or len(owner_name) > 128
            or any(ord(char) < 32 for char in owner_name)
            or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', owner_email)
            or len(owner_email) > 254):
        raise ValueError('Supply the public Artifact Hub owner name and account email')
    return dict(repositoryID=repository_id, owners=[dict(name=owner_name, email=owner_email)])


def publish(repository_id, owner_name, owner_email, version, chart='olo'):
    if chart not in ('olo-toolgate','olo','olo-device'):
        raise ValueError('Select a published OLO chart')
    document = metadata(repository_id, owner_name, owner_email)
    owner = os.environ['GITHUB_REPOSITORY'].split('/')[0].lower()
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', owner):
        raise ValueError('Invalid GitHub repository owner')
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?', version):
        raise ValueError('Supply a published chart version')
    if re.search(r'-dev(?:[.-])', version):
        raise ValueError('Development charts are excluded from public catalog ownership publication')
    target = f'ghcr.io/{owner}/charts/{chart}'
    with tempfile.TemporaryDirectory(prefix='toolgate-artifacthub-') as directory:
        folder = Path(directory)
        # JSON is valid YAML; no manual escaping or placeholders in published metadata.
        (folder/'artifacthub-repo.yml').write_text(json.dumps(document, indent=2)+'\n', encoding='utf-8')
        (folder/'config.yaml').write_bytes(b'')
        # Indexing requires public access. Do not let ambient registry credentials
        # make a private chart look publicly installable.
        environment = dict(os.environ, HELM_REGISTRY_CONFIG=str(folder/'anonymous-helm.json'),
                           DOCKER_CONFIG=str(folder/'anonymous-docker'))
        subprocess.run(['helm', 'pull', 'oci://'+target, '--version', version,
                        '--destination', directory], env=environment, check=True)
        config = str(folder/'oras-auth.json')
        subprocess.run(['oras', 'login', '--registry-config', config, 'ghcr.io',
                        '--username', os.environ['GITHUB_ACTOR'], '--password-stdin'],
                       input=os.environ['GH_TOKEN'], text=True, check=True)
        try:
            subprocess.run(['oras', 'push', '--registry-config', config, target+':artifacthub.io',
                            '--config', 'config.yaml:'+CONFIG_TYPE, 'artifacthub-repo.yml:'+LAYER_TYPE],
                           cwd=folder, check=True)
        finally:
            subprocess.run(['oras', 'logout', '--registry-config', config, 'ghcr.io'], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository-id', required=True)
    parser.add_argument('--owner-name', required=True)
    parser.add_argument('--owner-email', required=True)
    parser.add_argument('--version', required=True)
    parser.add_argument('--chart',choices=('olo-toolgate','olo','olo-device'),default='olo')
    args = parser.parse_args()
    publish(args.repository_id, args.owner_name, args.owner_email, args.version,args.chart)
