# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Publish Artifact Hub ownership metadata after a chart is publicly available."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import uuid

CONFIG_TYPE = 'application/vnd.cncf.artifacthub.config.v1+yaml'
LAYER_TYPE = 'application/vnd.cncf.artifacthub.repository-metadata.layer.v1.yaml'


def metadata(repository_id, owner_name, owner_email):
    if str(uuid.UUID(repository_id)) != repository_id:
        raise ValueError('Artifact Hub repository ID must be a canonical UUID')
    if (not owner_name.strip() or len(owner_name) > 128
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
