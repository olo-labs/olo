# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""OLO topology, device identity persistence and packaged publication boundaries."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import yaml
from tools.release import olo_chart

ROOT = Path(__file__).resolve().parents[2]
CHART = ROOT/'deploy/helm/olo'
HELM = os.environ.get('HELM_BINARY') or shutil.which('helm')


@unittest.skipUnless(HELM, 'Helm is required for actual chart rendering')
class OloRenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([HELM, 'dependency', 'build', str(CHART)], check=True, capture_output=True)

    def render(self, changes=None, *, upgrade=False, valid=True):
        args = [HELM, 'template', 'acceptance', str(CHART), '-f', str(CHART/'examples/installation.yaml')]
        for name, value in (changes or {}).items():
            args += ['--set', name+'='+value]
        if upgrade:
            args.append('--is-upgrade')
        result = subprocess.run(args, capture_output=True, text=True, encoding='utf-8')
        if not valid:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return [row for row in yaml.safe_load_all(result.stdout) if row]

    def test_configured_defaults_wire_the_actual_runtime_protocols(self):
        for upgrade in (False, True):
            docs = self.render(upgrade=upgrade)
            deployments = {row['metadata']['name']:row for row in docs if row['kind']=='Deployment'}
            self.assertEqual(len(deployments), 4)
            self.assertFalse(any(row['kind']=='StatefulSet' for row in docs))
            self.assertFalse(any(container.get('securityContext',{}).get('privileged') for row in deployments.values()
                                 for container in row['spec']['template']['spec']['containers']))
            runtime = deployments['acceptance-olo-runtime']['spec']['template']['spec']
            worker, compiler = runtime['containers']
            self.assertIn('toolgate_runtime.worker', worker['command'])
            self.assertIn('--graph-directory', worker['args'])
            self.assertIn('toolgate_runtime.graph_server', compiler['command'])
            self.assertFalse(runtime['automountServiceAccountToken'])
            for container in runtime['containers']:
                self.assertTrue(container['securityContext']['readOnlyRootFilesystem'])
                self.assertFalse(container['securityContext']['allowPrivilegeEscalation'])
            listener = deployments['acceptance-olo-listener']['spec']
            self.assertEqual(listener['replicas'], 1)
            self.assertEqual(listener['strategy']['type'], 'Recreate')
            self.assertIn('--follow-subscriptions', listener['template']['spec']['containers'][0]['args'])
            core = next(row for row in docs if row['kind']=='ConfigMap' and row['metadata']['name']=='acceptance-core-control')['data']
            self.assertEqual(core['TOOLGATE_CONTROL_RUNTIME_BUILDER_ORIGIN'], 'https://acceptance-olo-runtime:19460')
            config = next(row for row in docs if row['kind']=='ConfigMap' and row['metadata']['name']=='acceptance-olo-runtime')['data']
            graph = json.loads(config['graph.json'])
            self.assertEqual(graph['clientNames'], ['olo-control'])
            self.assertEqual(graph['readers']['10000000-0000-4000-8000-000000000001']['tokenFile'], '/custody/worker.token')
            self.assertFalse(any(row['kind']=='Secret' for row in docs))

    def test_each_device_ordinal_owns_its_identity_journals_and_engine(self):
        docs = self.render({'devices.enabled':'true','devices.replicaCount':'3'})
        stateful = next(row for row in docs if row['kind']=='StatefulSet')['spec']
        self.assertEqual(stateful['replicas'], 3)
        self.assertEqual(stateful['podManagementPolicy'], 'Parallel')
        self.assertEqual(stateful['updateStrategy']['type'], 'OnDelete')
        self.assertEqual(stateful['persistentVolumeClaimRetentionPolicy'], dict(whenDeleted='Retain', whenScaled='Retain'))
        self.assertEqual(stateful['volumeClaimTemplates'][0]['metadata']['name'], 'data')
        pod = stateful['template']['spec']
        self.assertFalse(any('hostPath' in volume for volume in pod['volumes']))
        device, engine = pod['containers']
        mounts = {row['mountPath']:row for row in device['volumeMounts']}
        self.assertEqual(mounts['/etc/olo-toolgate']['subPath'], 'config')
        self.assertEqual(mounts['/var/lib/olo-toolgate']['subPath'], 'state')
        self.assertEqual(mounts['/var/run']['name'], 'engine-socket')
        self.assertEqual(mounts['/execution/execution.json']['subPath'], 'execution.json')
        self.assertTrue(engine['securityContext']['privileged'])
        self.assertEqual(engine['args'][0], 'dockerd')
        self.assertEqual([arg for arg in engine['args'] if arg.startswith('--host=')], ['--host=unix:///var/run/docker.sock'])
        self.assertNotIn('hostNetwork', pod)
        self.assertNotIn('hostPID', pod)
        self.assertFalse(any(row['kind']=='HorizontalPodAutoscaler' and 'devices' in row['metadata']['name'] for row in docs))

    def test_runtime_hpa_and_fail_closed_configuration(self):
        docs = self.render({'runtime.autoscaling.enabled':'true'})
        self.assertTrue(any(row['kind']=='HorizontalPodAutoscaler' and row['spec']['scaleTargetRef']['name']=='acceptance-olo-runtime' for row in docs))
        for values in ({'runtime.tenantId':''}, {'core.control.enabled':'false'},
                       {'core.gateway.enabled':'false'},
                       {'devices.replicaCount':'0'}, {'runtime.gatewayOrigin':'http://insecure.example'},
                       {'runtime.unknownSetting':'true'}, {'devices.storage.size':'0Gi'}):
            with self.subTest(values=values):
                self.render(values, valid=False)

    def test_cloud_ingress_uses_one_resource_and_optional_control_tls_load_balancer(self):
        docs=self.render({'controlService.enabled':'true'})
        ingress=[row for row in docs if row['kind']=='Ingress']
        self.assertEqual(len(ingress),1)
        paths=ingress[0]['spec']['rules'][0]['http']['paths']
        self.assertEqual({path['path'] for path in paths},{'/','/v1/health/ready'})
        self.assertEqual(next(path for path in paths if path['path']=='/v1/health/ready')['pathType'],'Exact')
        service=next(row for row in docs if row['kind']=='Service' and row['spec'].get('type')=='LoadBalancer')
        self.assertEqual(service['spec']['ports'],[dict(name='https',port=443,targetPort='runtime',protocol='TCP')])
        self.render({'controlService.enabled':'true','core.control.endpoint.enabled':'false'},valid=False)

    def test_router_connectivity_is_separate_from_admin_model_priority(self):
        settings = {'core.gateway.models.allowedOrigins[0]':'https://ROUTER.example.com:443',
                    'core.gateway.models.caSecret':'router-ca',
                    'core.gateway.networkPolicy.modelTo[0].ipBlock.cidr':'203.0.113.10/32'}
        docs = self.render(settings)
        gateway = next(row for row in docs if row['kind']=='Deployment' and row['metadata']['name']=='acceptance-core-gateway')
        container = gateway['spec']['template']['spec']['containers'][0]
        environment = {entry['name']:entry.get('value') for entry in container['env']}
        self.assertEqual(environment['TOOLGATE_WORKFLOW_MODEL_ORIGINS'], 'https://router.example.com')
        self.assertEqual(environment['TOOLGATE_WORKFLOW_MODEL_CA_FILE'], '/etc/toolgate/model-ca/ca.pem')
        self.assertFalse(any('API_KEY' in name or 'MODEL_ID' in name for name in environment))
        policy = next(row for row in docs if row['kind']=='NetworkPolicy' and row['metadata']['name']=='acceptance-core-gateway')
        self.assertTrue(any(rule.get('to')==[{'ipBlock':{'cidr':'203.0.113.10/32'}}] for rule in policy['spec']['egress']))
        for invalid in ({'core.gateway.models.allowedOrigins[0]':'http://router.example.com'},
                        {'core.gateway.models.allowedOrigins[0]':'https://router.example.com/v1'},
                        {'core.gateway.models.priority':'fast'},
                        {'core.gateway.models.allowedOrigins[0]':'https://router.example.com'}):
            self.render(invalid, valid=False)

    def test_package_vendors_core_and_keeps_gateway_chart_source_unchanged(self):
        original = (ROOT/'deploy/helm/olo-toolgate/Chart.yaml').read_bytes()
        with tempfile.TemporaryDirectory() as temporary:
            archive = olo_chart.package(temporary, '2.0.0-beta.99', 'example', helm=HELM)
            entries = olo_chart.verify(archive, '2.0.0-beta.99', 'example')
            self.assertIn('olo/charts/olo-device/templates/devices.yaml', entries)
            with self.assertRaisesRegex(ValueError, 'registry'):
                olo_chart.verify(archive, '2.0.0-beta.99', 'different')
        self.assertEqual((ROOT/'deploy/helm/olo-toolgate/Chart.yaml').read_bytes(), original)


class OloArchiveTests(unittest.TestCase):
    def test_archive_rejects_traversal_links_duplicates_and_foreign_roots(self):
        for name, kind in [('olo/../escape', None), ('foreign/Chart.yaml', None), ('olo/link', tarfile.SYMTYPE)]:
            buffer = io.BytesIO()
            with tarfile.open(fileobj=buffer, mode='w:gz') as archive:
                entry = tarfile.TarInfo(name)
                if kind:
                    entry.type = kind
                    entry.linkname = '/outside'
                archive.addfile(entry, io.BytesIO(b''))
            with self.assertRaises(ValueError):
                olo_chart.files(buffer.getvalue(), 'olo')

    def test_manual_publication_rejects_invalid_olo_bytes_before_registry_writes(self):
        from tools.release import manual_development as manual
        with tempfile.TemporaryDirectory() as temporary:
            assets = Path(temporary)
            (assets/'development-release.json').write_text(json.dumps(dict(binaryVersion='2.0.0',libraryVersion='2.0.0',commit='a'*40)))
            (assets/'olo-2.0.0.tgz').write_bytes(b'invalid chart archive')
            with patch.object(manual, 'ASSETS', assets), patch.object(manual.development_source, 'verify'), \
                    patch('tools.release.tool_packages.validate'), patch.object(manual.image_publication, 'publish') as images, \
                    patch.object(manual, 'run') as remote, patch.dict(os.environ, GITHUB_REPOSITORY='owner/repo', DOCKERHUB_NAMESPACE='owner'):
                with self.assertRaises(tarfile.ReadError):
                    manual.publish()
            images.assert_not_called()
            remote.assert_not_called()

    def test_existing_remote_chart_is_compared_and_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temporary:
            archive = Path(temporary)/'olo-2.0.0.tgz'
            archive.write_bytes(b'expected chart')
            calls = []
            def run(*args, **kwargs):
                calls.append(args)
                if args[:2] == ('helm', 'pull'):
                    (Path(args[-1])/archive.name).write_bytes(b'different chart')
            with patch.object(olo_chart, 'verify'), patch.dict(os.environ, GITHUB_REPOSITORY='olo-labs/olo', GITHUB_ACTOR='test', GH_TOKEN='private-fixture'):
                with self.assertRaisesRegex(ValueError, 'different bytes'):
                    olo_chart.publish(archive, '2.0.0', run=run)
            self.assertFalse(any(args[:2] == ('helm', 'push') for args in calls))
            self.assertEqual(calls[-1][:3], ('helm','registry','logout'))


if __name__ == '__main__':
    unittest.main()
