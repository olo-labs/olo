# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Publish development or tagged artifacts after the exact run's CI gates pass."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tarfile
import time
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT/'build/development'
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'tools/client'))
from publication import public_asset
WORKFLOWS = {'control':'control.yml', 'gateway':'gateway.yml', 'quickstart':'quickstart.yml',
             'foundation':'foundation.yml', 'client':'client.yml'}
IMAGES = {'control':('olo-toolgate-control:module05','olo-toolgate-control'),
          'gateway':('olo-toolgate-gateway:module05','olo-toolgate-gateway'),
          'quickstart':('olo-toolgate-quickstart:module11','olo-toolgate-quickstart'),
          'device':('olo-toolgate-device:module11','olo-toolgate-device'),
          'secured_device':('olo-toolgate-linux-secured-device:module11','olo-toolgate-linux-secured-device'),
          'langgraph_runtime':('olo-toolgate-langgraph-runtime:tested','olo-toolgate-langgraph-runtime')}


def run(*arguments, capture=False, input=None):
    return subprocess.run(arguments, cwd=ROOT, check=True, text=True,
                          capture_output=capture, input=input)


def api(path):
    return json.loads(run('gh','api',path,capture=True).stdout)


def validate_maven_repository():
    target=urlsplit(os.environ.get('MAVEN_REPOSITORY_URL',''))
    if target.scheme!='https' or not target.hostname or target.username or target.password or target.query or target.fragment:
        raise ValueError('Maven publication requires an HTTPS repository URL without embedded credentials')
    if target.hostname.lower() in ('central.sonatype.com','oss.sonatype.org','s01.oss.sonatype.org'):
        from tools.release.central import UPLOAD_URL
        if os.environ['MAVEN_REPOSITORY_URL'] != UPLOAD_URL:
            raise ValueError('Use the Central Portal upload URL: '+UPLOAD_URL)


def digest(path):
    checksum = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            checksum.update(block)
    return checksum.hexdigest()


def verify_checksums(folder):
    verified=set()
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',name) or digest(folder/name)!=expected:
            raise ValueError('Artifact checksum mismatch or unsafe filename')
        verified.add(name)
    if 'image.tar' not in verified:
        raise ValueError('Image archive must have a verified checksum')


def coordinates():
    sha=os.environ['RELEASE_SHA']; repo=os.environ['GITHUB_REPOSITORY']
    if not re.fullmatch(r'[0-9a-f]{40}',sha):raise ValueError('Invalid release SHA')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo):raise ValueError('Invalid release repository')
    if os.environ.get('GITHUB_REF','').startswith('refs/tags/'):
        from tools.release.tagged import version_tag
        version_tag()
        return repo,sha,repo.split('/')[0].lower()
    namespace=os.environ.get('DOCKERHUB_NAMESPACE') or os.environ.get('DOCKERHUB_USERNAME','')
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]*',namespace):raise ValueError('Set Docker Hub namespace/username')
    if not os.environ.get('DOCKERHUB_TOKEN'):raise ValueError('Set DOCKERHUB_TOKEN in development-release secrets')
    if not os.environ.get('DOCKERHUB_USERNAME'):raise ValueError('Set DOCKERHUB_USERNAME')
    return repo,sha,namespace


def unified_run(repo, sha, run_id):
    if not re.fullmatch(r'[0-9]+', str(run_id)):raise ValueError('Invalid unified CI run ID')
    workflow=api(f'repos/{repo}/actions/runs/{run_id}')
    ref=os.environ.get('GITHUB_REF','refs/heads/main')
    branch='main'
    if ref.startswith('refs/tags/'):
        from tools.release.tagged import version_tag,verify_tag_commit,ensure_unpublished
        branch=version_tag()
        verify_tag_commit(repo,sha)
        ensure_unpublished(repo)
    elif ref!='refs/heads/main':raise ValueError('Only main or an exact version tag can publish')
    if (workflow.get('head_sha')!=sha or workflow.get('head_branch')!=branch
            or workflow.get('path') not in ('.github/workflows/ci.yml', '.github/workflows/ci-manual.yml')
            or workflow.get('event') not in ('push','workflow_dispatch')):
        raise ValueError('The unified CI run must match this branch/tag and checkout')
    jobs=api(f'repos/{repo}/actions/runs/{run_id}/jobs?filter=latest&per_page=100')['jobs']
    from tools.ci.macos_child import require_qualified
    require_qualified(jobs)
    required={'preflight / metadata','foundation / check','clients / public-bundle','images / verify'}
    if workflow['path'] == '.github/workflows/ci.yml': required.add('admission / admit')
    found={job['name'] for job in jobs if job.get('status')=='completed' and job.get('conclusion')=='success'}
    if not required<=found:raise ValueError('Every unified CI gate must complete successfully before release')
    targets={'x86_64-unknown-linux-gnu','aarch64-unknown-linux-gnu','x86_64-pc-windows-msvc','aarch64-pc-windows-msvc','x86_64-apple-darwin','aarch64-apple-darwin'}
    native=[job for job in jobs if job['name'].startswith('clients / native (')]
    if len(native)!=6 or any(job.get('status')!='completed' or job.get('conclusion')!='success' for job in native):
        raise ValueError('All six native platform gates must succeed before release')
    if any(not any(target in job['name'] for job in native) for target in targets):
        raise ValueError('A required native platform is missing')
    return dict.fromkeys(WORKFLOWS,int(run_id))


def same_run(repo, source_sha, controller_sha, run_id):
    """Only completed gates in this manual release may supply publication bytes."""
    if str(run_id) != os.environ['GITHUB_RUN_ID']:
        raise ValueError('Manual release must consume its own producing run')
    from tools.release import development_source
    info = development_source.load()
    development_source.verify(info)
    if info['commit'] != source_sha:
        raise ValueError('Selected source differs from publication source')
    workflow = api(f'repos/{repo}/actions/runs/{run_id}')
    if (workflow.get('head_sha') != controller_sha or workflow.get('event') != 'workflow_dispatch'
            or workflow.get('path') != '.github/workflows/manual-development-release.yml'):
        raise ValueError('Only the selected manual release controller may publish this run')
    jobs = api(f'repos/{repo}/actions/runs/{run_id}/jobs?filter=latest&per_page=100')['jobs']
    from tools.ci.macos_child import require_qualified
    require_qualified(jobs)
    required = {'preflight / metadata','foundation / check','native / public-bundle',
                'Build and qualify publication images / verify'}
    passed = {job['name'] for job in jobs if job.get('status') == 'completed' and job.get('conclusion') == 'success'}
    if not required <= passed:
        raise ValueError('Every same-run release gate must pass before publication; missing successful gates: '
                         + ', '.join(sorted(required - passed)))
    targets = {'x86_64-unknown-linux-gnu','aarch64-unknown-linux-gnu','x86_64-pc-windows-msvc',
               'aarch64-pc-windows-msvc','x86_64-apple-darwin','aarch64-apple-darwin'}
    native = [job for job in jobs if job['name'].startswith('native / native (')]
    if (len(native) != 6 or any(job['name'] not in passed for job in native)
            or any(not any(target in job['name'] for job in native) for target in targets)):
        raise ValueError('All six same-run native platforms must pass')
    return dict.fromkeys(WORKFLOWS, int(run_id))


def prepare_development_java_assets(version):
    """Copy the checked Java distribution without changing versions or invoking Gradle."""
    from tools.release.tagged import verified_files
    folder=OUTPUT/'foundation/build/release'
    required={f'toolgate-contracts-{version}{classifier}.jar' for classifier in ('','-sources','-javadoc')}
    required.update(f'toolgate-contracts-{version}.{extension}' for extension in ('pom','module'))
    if not required<=verified_files(folder):
        raise ValueError('Development release is missing checked foundation Java artifacts')
    for name in sorted(required):
        shutil.copyfile(folder/name,OUTPUT/'assets'/name)
    return version


def prepare(run_id=None, same_release=False):
    repo,sha,namespace=coordinates()
    if run('git','rev-parse','HEAD',capture=True).stdout.strip()!=sha:raise ValueError('Checkout SHA mismatch')
    tagged=os.environ.get('GITHUB_REF','').startswith('refs/tags/')
    if tagged and run_id is None:raise ValueError('Tagged publication requires a single verified CI run')
    selection = {}
    controller_sha = sha
    if same_release:
        from tools.release import development_source
        selection = development_source.load()
        sha = selection['commit']
        selected = same_run(repo, sha, controller_sha, run_id)
    else:
        selected=unified_run(repo,sha,run_id) if run_id is not None else {}
    deadline=time.monotonic()+1800
    while run_id is None:
        selected={}
        for name,workflow in WORKFLOWS.items():
            response=api(f'repos/{repo}/actions/workflows/{workflow}/runs?branch=main&event=push&per_page=100')
            matches=[r for r in response['workflow_runs'] if r['head_sha']==sha]
            if not matches:continue
            latest=max(matches,key=lambda r:r['id'])
            if latest['status']=='completed':
                if latest['conclusion']!='success':raise ValueError(f'{name} CI gate failed for release SHA')
                selected[name]=latest['id']
        if len(selected)==len(WORKFLOWS):break
        if time.monotonic()>deadline:raise TimeoutError('All release CI gates must complete successfully')
        print('Waiting for same-commit CI gates',flush=True);time.sleep(15)
    OUTPUT.mkdir(parents=True,exist_ok=True)
    assets=OUTPUT/'assets';assets.mkdir()
    for name,artifact in [('control','control-evidence'),('gateway','gateway-evidence'),
                          ('quickstart','quickstart-evidence'),('foundation','foundation-evidence'),
                          ('client','public-client-bundle')]:
        run('gh','run','download',str(selected[name]),'--repo',repo,'--name',artifact,'--dir',str(OUTPUT/name))
    run('gh','run','download',str(selected['quickstart']),'--repo',repo,'--name','device-evidence','--dir',str(OUTPUT/'device'))
    run('gh','run','download',str(selected['quickstart']),'--repo',repo,'--name','secured-device-evidence','--dir',str(OUTPUT/'secured_device'))
    run('gh','run','download',str(selected['quickstart']),'--repo',repo,'--name','langgraph-runtime-evidence','--dir',str(OUTPUT/'langgraph_runtime'))
    run(sys.executable,'tools/client/manifest.py','--source',str(OUTPUT/'client'),'--output',str(assets),
        *(['--version',selection['binaryVersion']] if same_release else []))
    if not (assets/'installers.json').exists():raise ValueError('Native installers required for release')
    # ZIP archives remain CI build inputs, never public Windows installation assets.
    for path in assets.iterdir():
        if not public_asset(path):path.unlink()
    manifest=json.loads((assets/'manifest.json').read_text())
    if len(manifest['artifacts'])!=6:raise ValueError('All six native OS/architecture packages are required')
    for component in IMAGES:
        folder=OUTPUT/component;verify_checksums(folder)
        for path in folder.glob('*sbom.cdx.json'):shutil.copyfile(path,assets/path.name)
    contracts=list((OUTPUT/'foundation').rglob('olo-toolgate-contracts-*.tar.gz'))
    if len(contracts)!=1:raise ValueError('Exactly one validated raw contract bundle is required')
    for path in contracts:
        shutil.copyfile(path,assets/path.name)
    from tools.release.profiles import collect as collect_profiles
    collect_profiles(OUTPUT/'foundation/build/release',assets,commit=sha)
    from tools.release.tool_packages import validate as validate_tools
    foundation=OUTPUT/'foundation/build/release'
    indexes=list(foundation.glob('olo-tools-*.json'))
    if len(indexes)!=1:raise ValueError('Exactly one complete tool release inventory is required')
    tool_version=json.loads(indexes[0].read_text(encoding='utf-8'))['version']
    tool_names=validate_tools(foundation,tool_version,sha)
    for name in tool_names|{indexes[0].name}:shutil.copyfile(foundation/name,assets/name)
    if tagged:
        from tools.release.tagged import prepare_assets
        prepare_assets(selected)
        return
    java_version=prepare_development_java_assets(tool_version)
    version=java_version
    if manifest['version'] != version or tool_version != version:
        raise ValueError('Every tested first-party component must use the same release version')
    from tools.release.tagged import verified_files
    verified_files(foundation)
    for path in foundation.iterdir():
        if path.is_file() and path.name != 'SHA256SUMS': shutil.copyfile(path, assets/path.name)
    from tools.release import isolated_images
    isolated_images.collect(run,repo,selected['foundation'],OUTPUT,OUTPUT/'foundation',sha,version)
    if same_release:
        from tools.release.compiled_chart import verify
        verify(assets/("olo-toolgate-"+version+".tgz"), version, namespace)
    materials={path.relative_to(OUTPUT).as_posix():digest(path) for path in sorted(OUTPUT.rglob('*'))
               if path.is_file() and (path.is_relative_to(assets) or path.name in ('image.tar','promotion.json')
                                     or path.name.endswith('.oci.tar'))}
    material_digest=hashlib.sha256(json.dumps(materials,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    (OUTPUT/'MAVEN_VERSION').write_text(version+'\n')
    (assets/'development-release.json').write_text(json.dumps({**selection,'schemaVersion':1,'version':version,'sourceCommit':sha,'commit':sha,'ciRuns':selected,'materialDigest':material_digest,
        'publisherCommit':controller_sha,'publisherRef':os.environ['GITHUB_REF'],'verification':'passed','tests':'passed',
        'mavenVersion':version,'javaAssetVersion':java_version,'binaryVersion':manifest['version'],'releaseTag':'v'+version,
        'dockerTag':version},indent=2)+'\n')
    # Keep the producing gate's versioned notes and package bytes unchanged.


def publication_source(metadata, controller_sha):
    from tools.release import development_source
    selected=development_source.load()
    development_source.verify(selected)
    fields=('commit','sourceCommit','sourceBranch','version','runId','runAttempt','branchAlias')
    if (any(metadata.get(field)!=selected[field] for field in fields)
            or metadata.get('publisherCommit')!=controller_sha
            or metadata.get('verification')!='passed' or metadata.get('tests')!='passed'):
        raise ValueError('Publication identity differs from the immutable same-run source selection')
    return selected['commit']


def publish():
    if os.environ.get('GITHUB_REF','').startswith('refs/tags/'):
        from tools.release.tagged import publish
        publish()
        return
    repo,sha,namespace=coordinates();assets=OUTPUT/'assets'
    metadata=json.loads((assets/'development-release.json').read_text())
    sha=publication_source(metadata,sha)
    from tools.release import github_release
    existing=github_release.release(run,repo,metadata['releaseTag'])
    if existing:
        with tempfile.TemporaryDirectory() as temporary:
            run('gh','release','download',metadata['releaseTag'],'--repo',repo,'--pattern','development-release.json','--dir',temporary)
            previous=json.loads((Path(temporary)/'development-release.json').read_text())
        if any(previous.get(key)!=metadata[key] for key in ('commit','version','materialDigest')):
            raise ValueError('Existing release uses different source or artifact bytes; refusing registry writes')
    from tools.release.olo_chart import verify as verify_olo_chart
    verify_olo_chart(OUTPUT/'assets'/f'olo-{metadata["version"]}.tgz', metadata['version'], namespace)
    verify_olo_chart(OUTPUT/'assets'/f'olo-device-{metadata["version"]}.tgz', metadata['version'], namespace, name='olo-device')
    from tools.release import images as image_publication
    def prepare_image(component):
        folder=OUTPUT/component
        verify_checksums(folder)
        run('docker','load','-i',str(folder/'image.tar'))
    from tools.release import isolated_images
    isolated = isolated_images.verify(OUTPUT/'isolated',sha,metadata['version'])
    images=isolated_images.publish(OUTPUT/'isolated',sha,metadata['version'],namespace)
    images.update(image_publication.publish(run,repo,sha,namespace,IMAGES,metadata['dockerTag'],prepare=prepare_image,
        source_branch=metadata['sourceBranch'],branch_alias='dev-'+metadata['branchAlias']))
    owner=repo.split('/')[0].lower()
    from tools.release.chart_registry import registry as chart_registry
    registry=chart_registry(owner,metadata['version'])
    run('docker','run','--rm','--env','GH_TOKEN','--env','GITHUB_ACTOR',
        '--env','HELM_REGISTRY='+registry,'--env','HELM_VERSION='+metadata['version'],
        '-v',str(OUTPUT.resolve())+':/work','-w','/work','--entrypoint','sh','alpine/helm:3.17.3','-c',
        'printf %s "$GH_TOKEN" | helm registry login ghcr.io --username "$GITHUB_ACTOR" --password-stdin && '
        'helm push "assets/olo-toolgate-${HELM_VERSION}.tgz" "$HELM_REGISTRY"')
    metadata['helm']=registry+'/olo-toolgate:'+metadata['version']
    from tools.release.olo_chart import publish as publish_olo_chart
    metadata['helmOlo']=publish_olo_chart(OUTPUT/'assets'/f'olo-{metadata["version"]}.tgz', metadata['version'], run=run)
    metadata['helmDevice']=publish_olo_chart(OUTPUT/'assets'/f'olo-device-{metadata["version"]}.tgz', metadata['version'], run=run, name='olo-device')
    metadata['images']=images
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'],'a',encoding='utf-8') as output:
            for component,reference in images.items():
                image,image_digest=reference.rsplit('@',1)
                output.write(f'{component}_image={image}\n{component}_digest={image_digest}\n')
    metadata['isolatedJava']=isolated_images.compatibility(isolated,images)
    (assets/'demo3-runtime.json').write_text(json.dumps(dict(version=metadata['version'],sourceCommit=sha,
        **metadata['isolatedJava']),indent=2)+'\n')
    compatibility=assets/'compatibility.json'
    distribution=json.loads(compatibility.read_text())
    distribution.update(gatewayImage=images['gateway'],controlImage=images['control'],quickstartImage=images['quickstart'],
                        securedDeviceImage=images['secured_device'],isolatedJava=metadata['isolatedJava'],helmOci=metadata['helm'])
    compatibility.write_text(json.dumps(distribution,indent=2)+'\n')
    for name,relative in [('demo3-producer-conformance.json','sandbox/conformance.json'),
                          ('demo3-producer-deployment.json','deployment/conformance.json'),
                          ('demo3-managed-runtime-image.json','managed-runtime-image/image.json')]:
        shutil.copyfile(OUTPUT/'isolated/evidence'/relative,assets/name)
    (assets/'development-release.json').write_text(json.dumps(metadata,indent=2)+'\n')
    for document in ('LICENSE', 'NOTICE.md'):
        shutil.copyfile(ROOT/document, assets/document)
    checksums=''.join(f'{digest(path)}  {path.name}\n' for path in sorted(assets.iterdir()) if path.is_file() and path.name!='SHA256SUMS')
    (assets/'SHA256SUMS').write_text(checksums)
    notes=OUTPUT/'notes.md'
    notes.write_text(f'Development artifacts for commit `{sha}`.\n\nMaven: `io.github.olo-labs:toolgate-contracts:{metadata["mavenVersion"]}`.\n\nSix native client packages retain the tested source version `{metadata["binaryVersion"]}`; their commit identity is recorded in development-release.json.\n\nContainer digests and checksums are included.\n')
    notes.write_text(notes.read_text()+'\n'+(assets/'RELEASE-NOTES.md').read_text(), encoding='utf-8', newline='\n')
    tag=metadata['releaseTag']
    from tools.release import github_release
    github_release.publish(run, repo, tag, sha, assets, 'ToolGate development '+sha[:12], notes,finalize=False)


def finalize_development():
    repo,sha,_=coordinates()
    metadata=json.loads((OUTPUT/'assets/development-release.json').read_text())
    sha=publication_source(metadata,sha)
    from tools.release import github_release
    github_release.publish(run,repo,metadata['releaseTag'],sha,OUTPUT/'assets',
                           'ToolGate development '+sha[:12],OUTPUT/'notes.md')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('operation',choices=('prepare','publish','publish-maven','finalize','finalize-development','validate-maven'));parser.add_argument('--run-id',type=int);parser.add_argument('--same-release',action='store_true');args=parser.parse_args()
    if args.operation=='prepare':prepare(args.run_id,args.same_release)
    else:
        if args.run_id is not None:parser.error('--run-id applies only to prepare')
        if args.operation=='publish':publish()
        elif args.operation=='finalize-development':finalize_development()
        elif args.operation=='validate-maven':validate_maven_repository()
        else:
            from tools.release import tagged
            if args.operation=='publish-maven':tagged.publish_maven()
            else:tagged.finalize()
