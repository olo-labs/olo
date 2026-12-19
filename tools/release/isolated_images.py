# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Collect and promote source-bound OCI inputs without changing their manifests.

Producer containment evidence does not qualify a destination deployment.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from tools.ci import demo3_packages, starter_jvm_image

NAMES = {'tool_host': 'olo-toolgate-tool-host', 'jvm_worker': 'olo-toolgate-jvm-worker',
         'invocation_broker': 'olo-toolgate-invocation-broker'}


def sha(path):
    with path.open('rb') as stream: return hashlib.file_digest(stream, 'sha256').hexdigest()


def collect(run, repo, run_id, output, source, commit, version):
    directory = output/'isolated'
    evidence = directory/'evidence'
    for artifact, target in [('rootless-containment-evidence', evidence),
                             ('foundation-stage-starter-jvm', directory/'jvm')]:
        run('gh', 'run', 'download', str(run_id), '--repo', repo, '--name', artifact, '--dir', str(target))
    broker = json.loads((evidence/'broker-image/image.json').read_text())
    runtime = json.loads((evidence/'managed-runtime-image/image.json').read_text())
    jvm = json.loads((directory/'jvm/image.json').read_text())
    conformance = json.loads((evidence/'sandbox/conformance.json').read_text())
    deployment = json.loads((evidence/'deployment/conformance.json').read_text())
    containment = json.loads((evidence/'containment/conformance.json').read_text())
    for report in (broker, runtime, jvm, conformance, deployment, containment):
        if report['revision'] != commit:
            raise ValueError('Isolated producer source revision mismatch')
    if (not all(report['passed'] is True for report in (conformance, deployment, containment))
            or runtime['version'] != version or runtime['qualification'] != 'not-qualified'
            or jvm['qualification'] != 'not-qualified'
            or conformance['jvmImage'].split('@')[1] != jvm['imageDigest']
            or conformance['brokerImage'] != broker['image']
            or deployment['brokerImage'] != broker['image']
            or deployment['workerImage'] != conformance['image']
            or any(report['brokerBinarySha256'] != broker['binarySha256']
                   or report['sourceSha256'] != broker['sourceSha256']
                   for report in (conformance, deployment, containment))
            or runtime['binarySha256'] != broker['binarySha256']
            or sha(evidence/'broker-image/olo-toolgate-tool-host') != broker['binarySha256']):
        raise ValueError('Isolated images, binaries and producer qualification are inconsistent')
    expected = {name+'/'+sample[0] for name, sample in demo3_packages.SAMPLES.items()}
    if (len(conformance['executedJvmSamples']) != 7 or set(conformance['executedJvmSamples']) != expected
            or sha(evidence/'jvm-samples/samples.json') != conformance['jvmSamplesSha256']):
        raise ValueError('All seven actual SDK execution witnesses are required')
    index = json.loads((source/'build/release'/('olo-tools-'+version+'.json')).read_text())
    if index['version'] != version or index['sourceCommit'] != commit:
        raise ValueError('Demo 3 package inventory is for another source or version')
    paths = []
    for row in index['packages']:
        if row['packageId'] in demo3_packages.SAMPLES:
            if Path(row['filename']).name != row['filename']:
                raise ValueError('Unsafe Demo 3 package path')
            paths.append(source/'build/release'/row['filename'])
    with tempfile.TemporaryDirectory() as temporary:
        staged = demo3_packages.stage(paths, Path(temporary), jvm['imageDigest'], version)
    witnessed = json.loads((evidence/'jvm-samples/samples.json').read_text())
    fields = ('packageId','packageVersion','packageDigest','artifactDigest','toolId','arguments','runtimeImageDigest')
    def inputs(rows):
        return sorted(({field: row[field] for field in fields} for row in rows), key=lambda row:row['packageId'])
    if inputs(staged) != inputs(witnessed):
        raise ValueError('Published packages differ from the exact seven executed SDK inputs')
    rows = {}
    for component, folder, report in [('tool_host', evidence/'managed-runtime-image', runtime),
                                      ('jvm_worker', directory/'jvm', jvm),
                                      ('invocation_broker', evidence/'broker-image', broker)]:
        archive = folder/report['archive']
        selected = report.get('imageDigest') or report['image'].split('@')[1]
        if (Path(report['archive']).name != report['archive'] or archive.is_symlink()
                or sha(archive) != report['archiveSha256'].removeprefix('sha256:')
                or starter_jvm_image.image_digest(archive) != selected):
            raise ValueError('OCI promotion input differs from its retained platform manifest')
        target = directory/(component+'.oci.tar')
        shutil.copyfile(archive, target)
        rows[component] = dict(archive=target.name, sha256=sha(target), imageDigest=selected)
    manifest = dict(schemaVersion=1, sourceCommit=commit, version=version, producerRun=str(run_id),
                    images=rows, pythonImage=conformance['image'],
                    deploymentQualificationRequired=True, marketplaceAcceptance='pending')
    (directory/'promotion.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    for name in ('jvm-worker', 'invocation-broker', 'tool-host'):
        sbom=evidence/'runtime-scans'/(name+'-sbom.cdx.json')
        if sbom.is_symlink() or json.loads(sbom.read_text()).get('bomFormat') != 'CycloneDX':
            raise ValueError('All isolated images require their actual producing-gate SBOM')
        shutil.copyfile(sbom,output/'assets'/sbom.name)
    return directory


def verify(directory, commit, version):
    manifest = json.loads((directory/'promotion.json').read_text())
    if (manifest['schemaVersion'] != 1 or manifest['sourceCommit'] != commit or manifest['version'] != version
            or set(manifest['images']) != set(NAMES) or manifest['deploymentQualificationRequired'] is not True
            or manifest['marketplaceAcceptance'] != 'pending'):
        raise ValueError('Isolated promotion manifest differs from selected release')
    for row in manifest['images'].values():
        if Path(row['archive']).name != row['archive']:
            raise ValueError('Unsafe OCI archive path')
        path = directory/row['archive']
        if path.is_symlink() or sha(path) != row['sha256'] or starter_jvm_image.image_digest(path) != row['imageDigest']:
            raise ValueError('Isolated promotion bytes changed')
    return manifest


def publish(directory, commit, version, namespace, *, execute=subprocess.run):
    manifest = verify(directory, commit, version)
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]*', namespace):
        raise ValueError('An explicit registry namespace is required')
    result = {}
    with tempfile.TemporaryDirectory(prefix='toolgate-registry-') as temporary:
        auth = Path(temporary)/'auth.json'
        auth.touch(mode=0o600)
        auth.write_text('{"auths":{}}',encoding='utf-8')
        def run(*args, **kwargs):
            return execute(['skopeo', args[0], '--authfile', str(auth), *args[1:]], check=True, capture_output=True, **kwargs)
        run('login', '--username', os.environ['DOCKERHUB_USERNAME'], '--password-stdin', 'docker.io',
            input=os.environ['DOCKERHUB_TOKEN'].encode())
        for component, name in NAMES.items():
            row = manifest['images'][component]
            image = 'docker.io/'+namespace+'/'+name
            # Content-addressed tags do not move between builds or retries.
            tag = image+':sha256-'+row['imageDigest'][7:]
            run('copy', '--preserve-digests', 'oci-archive:'+str((directory/row['archive']).resolve()), 'docker://'+tag)
            raw = run('inspect', '--raw', 'docker://'+tag).stdout
            if 'sha256:'+hashlib.sha256(raw).hexdigest() != row['imageDigest']:
                raise ValueError('Registry changed the promoted OCI platform manifest')
            result[component] = image+'@'+row['imageDigest']
            if os.environ.get('GITHUB_OUTPUT'):
                with open(os.environ['GITHUB_OUTPUT'],'a',encoding='utf-8') as output:
                    output.write(f'{component}_image={image}\n{component}_digest={row["imageDigest"]}\n')
    return result


def compatibility(manifest, images):
    return dict(schemaVersion=1, protocol=2, tier='OCI_SANDBOX',
        toolHostImage=images['tool_host'], jvmWorkerImage=images['jvm_worker'],
        brokerImage=images['invocation_broker'], pythonImage=manifest['pythonImage'],
        packageVersion=manifest['version'], packageIds=sorted(demo3_packages.SAMPLES),
        producerRun=manifest['producerRun'], deploymentQualificationRequired=True, marketplaceAcceptance='pending')
