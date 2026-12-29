# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Maintain portable JSON Schema field help and optional Rancher setup forms."""
import argparse
import copy
import json
from pathlib import Path
import re
import yaml

ROOT = Path(__file__).resolve().parents[2]
CHARTS = ROOT/'deploy/helm'
HELP = {
    'credentialsSecret': 'Existing Kubernetes Secret name in this release namespace. Enter a reference, never credential bytes; required keys are documented in README.md.',
    'caSecret': 'Existing CA certificate Secret reference. Use the documented key names and verified trust; never disable TLS to bypass a missing CA.',
    'tlsSecret': 'Existing TLS identity Secret in this namespace. Its certificate must cover the configured HTTPS service origin.',
    'storageClassName': 'Existing StorageClass. Empty selects the cluster default; no cloud-specific storage driver is installed.',
    'nodeSelector': 'Kubernetes node labels for scheduling. Use a suitable Linux node pool; no provider API or node provisioning is performed.',
    'tolerations': 'Standard Kubernetes tolerations for the selected node pool.',
    'affinity': 'Standard Kubernetes pod/node affinity rules for the target topology.',
    'className': 'Existing ingress class provided by your cluster. The chart does not install an ingress controller.',
    'allowedOrigins': 'Exact approved HTTPS model-router origins. Model IDs, ordered priority and vault credential references belong in ToolGate Admin.',
    'networkPolicy': 'Explicit ingress/egress peers; enforcement requires a NetworkPolicy-capable cluster plugin. Empty peers do not allow external traffic.',
    'imagePullSecrets': 'Existing Kubernetes registry credential Secret references for pulling pod images; these do not grant device tool execution.',
    'digest': 'Optional immutable sha256 image digest; when supplied it takes precedence over the tag.',
    'tag': 'Optional image version tag. Empty uses this chart release appVersion.',
    'replicaCount': 'Desired replicas. Every device ordinal retains its own volume, key and enrollment; scaling never clones a registered device identity.',
    'enabled': 'Enable this component or feature. Installation and readiness do not grant runtime or effect authority.',
    'tenantId': 'Actual configured tenant UUID; it must match the installation and current service credentials.',
    'gatewayUrls': 'Verified HTTPS discovery/enrollment origins for the existing Control installation; no credentials or URL paths.',
    'executionSecret': 'Existing Secret containing execution.json with current execution settings and public release/organization deployment trust.',
}


def merge(base, overlay):
    result = copy.deepcopy(base)
    for key, value in overlay.items():
        result[key] = merge(result[key], value) if isinstance(value, dict) and isinstance(result.get(key), dict) else copy.deepcopy(value)
    return result


def enrich(schema, values, path=()):
    for key, child in schema.get('properties', {}).items():
        child.setdefault('title', re.sub(r'(?<!^)(?=[A-Z])', ' ', key).replace('_',' ').capitalize())
        if key in HELP:
            child.setdefault('description', HELP[key])
        value = values.get(key) if isinstance(values, dict) else None
        if isinstance(value, (str, int, float, bool)):
            child['default'] = value
        enrich(child, value, (*path, key))
    return schema


def embedded_fields(value):
    # Parent lint validates user overrides before dependency defaults are merged.
    # Keep field types/help here; the dependency owns required/default validation.
    if isinstance(value, dict):
        return {key: embedded_fields(child) for key, child in value.items() if key != 'required'}
    if isinstance(value, list):
        return [embedded_fields(child) for child in value]
    return value


def question(schema, path):
    node = schema
    for key in path.split('.'):
        node = node['properties'][key]
    kind = {'boolean':'boolean','integer':'int','string':'string'}.get(node['type'])
    if kind is None:
        raise ValueError('Catalog form inputs must reference scalar values')
    item = dict(variable=path, label=node.get('title', path), type=kind,
                group=' / '.join(path.split('.')[:-1]), description=node.get('description','Set '+path+'; see the complete values schema and README.md.'))
    for source, target in (('minimum','min'),('maximum','max'),('minLength','min_length'),('maxLength','max_length'),('pattern','valid_chars')):
        if source in node:item[target]=node[source]
    if 'default' in node:
        item['default'] = str(node['default']).lower() if isinstance(node['default'], bool) else str(node['default'])
    return item


def outputs():
    result = {}
    core_path = CHARTS/'olo-toolgate/values.schema.json'
    core_values = yaml.safe_load((CHARTS/'olo-toolgate/values.yaml').read_text())
    core = enrich(json.loads(core_path.read_text()), core_values)
    for name in ('olo-toolgate','olo','olo-device'):
        folder = CHARTS/name
        values = yaml.safe_load((folder/'values.yaml').read_text())
        schema = copy.deepcopy(core) if name == 'olo-toolgate' else json.loads((folder/'values.schema.json').read_text())
        if name == 'olo':
            schema['properties']['core'] = embedded_fields(core)
            schema['properties']['core'].pop('$schema',None)
            values['core'] = merge(core_values, values['core'])
        enrich(schema, values)
        result[folder/'values.schema.json'] = json.dumps(schema,indent=2)+'\n'
        if name == 'olo':
            fields = ['runtime.tenantId','runtime.controlOrigin','runtime.gatewayOrigin','runtime.replicaCount','runtime.credentialsSecret','runtime.tlsSecret',
                      'core.gateway.publicOrigin','core.gateway.ingress.className','core.gateway.ingress.host','core.gateway.ingress.tlsSecret',
                      'core.gateway.control.tenantId','core.gateway.control.url','core.gateway.control.tokenSecret',
                      'core.control.database.host','core.control.database.name','core.control.database.credentialsSecret','core.control.database.caSecret',
                      'core.control.publicKeySecret','core.control.vaultKeyRingSecret','core.control.endpoint.serverId','core.control.endpoint.organization',
                      'core.control.endpoint.controlUrl','core.control.endpoint.gatewayUrl','listener.credentialsSecret','devices.enabled']
        elif name == 'olo-device':
            fields = ['replicaCount','caSecret','executionSecret','storage.size','storage.storageClassName','image.tag','networkPolicy.enabled']
        else:
            fields = ['gateway.enabled','gateway.publicOrigin','gateway.ingress.enabled','gateway.ingress.className','gateway.ingress.host',
                      'gateway.ingress.tlsSecret','gateway.control.tenantId','gateway.control.url','gateway.control.tokenSecret','gateway.credentialsSecret',
                      'control.enabled','control.database.host','control.database.name','control.database.credentialsSecret','control.database.caSecret','control.publicKeySecret','control.effect.signingSecret']
        result[folder/'questions.yaml'] = '# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0\n'+yaml.safe_dump(dict(questions=[question(schema,path) for path in fields]),sort_keys=False)
    return result


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    drift=[]
    for path, content in outputs().items():
        if not path.exists() or path.read_bytes()!=content.encode('utf-8'):
            drift.append(str(path.relative_to(ROOT)))
            if not args.check:path.write_text(content,encoding='utf-8',newline='\n')
    if args.check and drift:raise SystemExit('Catalog field-help drift: '+', '.join(drift))
    print('Chart schemas and setup forms verified' if args.check else 'Chart schemas and setup forms generated')
