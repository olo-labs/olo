# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Build production candidates once, then archive/load their exact image bytes.

Compilation and fixture generation belong to build(). Packaging and verification
have no source-build fallback. These receipts bind same-run handoffs, not trust
in arbitrary artifacts from another run.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.release.development import IMAGES

OUTPUT = ROOT/'build/ci/production'
COMPILED = ROOT/'build/ci/compiled'
EXTRA_IMAGES = {
    'langgraph-verification': 'olo-toolgate-langgraph-runtime:verification',
    'langchain-agent': 'olo-toolgate-langchain-agent:compiled',
    'langchain-triggers': 'toolgate-langchain-quickstart-triggers:local',
}
FIXTURES = {'fixtures/starter.olotool', 'fixtures/toolgate', 'fixtures/authorization',
            'fixtures/langchain-package/hotfolder.olotool',
            'fixtures/langchain-package/hotfolder-watch.olotool',
            'fixtures/langchain-package/core-packages.lock.json'}


def run(*args, capture=False, **kwargs):
    return subprocess.run([str(arg) for arg in args], cwd=ROOT, check=True,
                          text=True, capture_output=capture, **kwargs)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def identity():
    return dict(revision=os.environ.get('RELEASE_SHA') or run('git', 'rev-parse', 'HEAD', capture=True).stdout.strip(),
                version=(ROOT/'VERSION').read_text().strip())


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n', encoding='utf-8')


def capture_java(profile):
    destination = COMPILED/f'control-{profile}'/'apps/control-plane/build/quarkus-app'
    if destination.exists():
        raise ValueError('Compiled profile already captured: '+profile)
    shutil.copytree(ROOT/'apps/control-plane/build/quarkus-app', destination)
    if not (destination/'quarkus-run.jar').is_file():
        raise ValueError('Missing Quarkus application: '+profile)


def java_quickstart():
    from tools.ci.gradle_build import build as gradle
    gradle([str(ROOT/('gradlew.bat' if os.name == 'nt' else 'gradlew')), '--no-daemon',
            '--console=plain', '-PprebuiltAdminUi=true', '-Dquarkus.profile=quickstart',
            ':control-plane:quarkusBuild', ':sdk-json:installDist'],
           ROOT/'build/ci/gradle/production-quickstart', cwd=ROOT)
    capture_java('quickstart')
    for profile in ('prod', 'quickstart'):
        shutil.copytree(ROOT/'tool-sdk/json-sdk/build/install/toolgate-json-sdk',
                        COMPILED/f'control-{profile}'/'tool-sdk/json-sdk/build/install/toolgate-json-sdk')
    write_json(COMPILED/'java.json', identity())
    with tarfile.open(ROOT/'build/ci/compiled-java.tar', 'w') as archive:
        for name in ('control-prod', 'control-quickstart', 'java.json'):
            archive.add(COMPILED/name, arcname=name)


def restore_java():
    COMPILED.mkdir(parents=True, exist_ok=True)
    with tarfile.open(ROOT/'build/ci/compiled-java.tar') as archive:
        archive.extractall(COMPILED, filter='data')
    if json.loads((COMPILED/'java.json').read_text()) != identity():
        raise ValueError('Compiled Java source/version differs from selected source')


def image_id(tag):
    return run('docker', 'image', 'inspect', tag, '--format', '{{.Id}}', capture=True).stdout.strip()


def build():
    """All production compilation and test-fixture builds end here."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    restore_java()
    common = ['--build-arg', 'VERSION='+identity()['version'],
              '--build-arg', 'REVISION='+identity()['revision']]
    # One musl release build supplies Gateway, Tool Host and CLI to every image.
    run('docker', 'build', '-f', 'tools/ci/production-rust.Dockerfile',
        '--output', 'type=local,dest=build/ci/compiled/rust', '.')
    for profile, tag in [('prod', IMAGES['control'][0]),
                         ('quickstart', 'olo-toolgate-control:enterprise-validation')]:
        run('docker', 'build', '-f', 'apps/control-plane/Dockerfile', *common,
            '--build-arg', 'CONTROL_SOURCE=control-prebuilt',
            '--build-arg', 'PACKAGE_CLI_SOURCE=package-cli-prebuilt',
            '--build-arg', 'QUARKUS_PROFILE='+profile,
            '--build-arg', 'CLIENT_ASSETS_DIR=deploy/client-assets/release',
            '--build-arg', 'CLIENT_DOWNLOADS_DIRECTORY=/opt/toolgate/client-downloads', '-t', tag, '.')
    run('docker', 'build', '-f', 'apps/quickstart/Dockerfile', *common,
        '--build-arg', 'RUST_SOURCE=rust-prebuilt',
        '--build-arg', 'CONTROL_IMAGE=olo-toolgate-control:enterprise-validation',
        '-t', IMAGES['quickstart'][0], '.')
    run('docker', 'build', '-f', 'apps/gateway/Dockerfile', *common,
        '--build-arg', 'GATEWAY_SOURCE=gateway-prebuilt', '-t', IMAGES['gateway'][0], '.')
    run('docker', 'build', '-f', 'apps/device/Dockerfile', *common,
        '--build-arg', 'QUICKSTART_IMAGE='+IMAGES['quickstart'][0], '-t', IMAGES['device'][0], '.')
    run('docker', 'build', '-f', 'apps/device/secured.Dockerfile',
        '--build-arg', 'DEVICE_IMAGE='+IMAGES['device'][0], '-t', IMAGES['secured_device'][0], '.')
    run('docker', 'build', *common, '-t', IMAGES['langgraph_runtime'][0], 'apps/langgraph-runtime')
    # The verification extension starts from the exact production image. It must
    # not independently resolve/rebuild the production Python environment.
    run('docker', 'build', '--build-arg', 'RUNTIME_IMAGE='+IMAGES['langgraph_runtime'][0],
        '-f', 'tools/ci/langgraph-verification.Dockerfile', '-t', EXTRA_IMAGES['langgraph-verification'], '.')
    run('docker', 'build', '-f', 'examples/langchain/agent.Dockerfile',
        '-t', EXTRA_IMAGES['langchain-agent'], '.')
    fixtures = OUTPUT/'fixtures'
    fixtures.mkdir(exist_ok=True)
    cli = COMPILED/'rust/toolgate'
    shutil.copyfile(cli, fixtures/'toolgate')
    (fixtures/'toolgate').chmod(0o755)
    from tools.quickstart.check import starter_package
    os.environ['TOOLGATE_CLI'] = str(cli)
    os.environ['TOOLGATE_PREPARED_SDK_REPO'] = str(ROOT/'build/sdk-repo')
    (fixtures/'starter.olotool').write_bytes(starter_package())
    # Compile the benchmark here; its measured execution remains a verify gate.
    result = run('cargo', 'bench', '-p', 'olo-toolgate-gateway', '--bench', 'authorization',
                 '--locked', '--no-run', '--message-format=json', capture=True)
    benchmarks = [json.loads(line) for line in result.stdout.splitlines() if line.startswith('{')]
    executables = [row['executable'] for row in benchmarks if row.get('reason') == 'compiler-artifact'
                   and row.get('target', {}).get('name') == 'authorization' and row.get('executable')]
    if len(executables) != 1:
        raise ValueError('Expected one compiled Gateway authorization benchmark')
    shutil.copyfile(executables[0], fixtures/'authorization')
    (fixtures/'authorization').chmod(0o755)
    # Reuse the packages already built/tested by foundation examples.
    package = fixtures/'langchain-package'
    package.mkdir()
    for name in ('hotfolder', 'hotfolder-watch'):
        candidates = list((ROOT/f'examples/java-tools/{name}/build/toolgate').glob('*.olotool'))
        if len(candidates) != 1:
            raise ValueError('Expected one prepared '+name+' package')
        shutil.copyfile(candidates[0], package/(name+'.olotool'))
    sys.path.insert(0, str(ROOT/'examples/langchain'))
    from packages import core_lock, TRIGGER_PACKAGE_ID
    core_lock(package, 'hotfolder-watch.olotool', TRIGGER_PACKAGE_ID, 'examples/java-tools/hotfolder-watch')
    run('docker', 'build', '-f', 'examples/langchain/triggers.Dockerfile',
        '--build-arg', 'QUICKSTART_IMAGE='+IMAGES['quickstart'][0],
        '--build-context', 'package='+str(package), '-t', EXTRA_IMAGES['langchain-triggers'], 'examples/langchain')
    tags = {name: row[0] for name, row in IMAGES.items()} | EXTRA_IMAGES
    run('docker', 'save', '-o', OUTPUT/'candidates.tar', *tags.values())
    # Actions artifacts normalize executable permissions. Preserve fixtures in a
    # tar before the first handoff, rather than archiving normalized files later.
    with tarfile.open(OUTPUT/'fixtures.tar', 'w') as archive:
        archive.add(fixtures, arcname='fixtures')
    files = {p.relative_to(OUTPUT).as_posix(): digest(p) for p in sorted(fixtures.rglob('*')) if p.is_file()}
    write_json(OUTPUT/'build.json', dict(**identity(), images={name: dict(tag=tag, id=image_id(tag))
               for name, tag in tags.items()}, files=files, archiveSha256=digest(OUTPUT/'candidates.tar'),
               fixturesSha256=digest(OUTPUT/'fixtures.tar')))


def validate_materials(folder=None):
    folder = OUTPUT if folder is None else folder
    receipt = json.loads((folder/'build.json').read_text())
    if any(receipt.get(key) != value for key, value in identity().items()):
        raise ValueError('Production candidate source/version mismatch')
    if receipt['archiveSha256'] != digest(folder/'candidates.tar'):
        raise ValueError('Production candidate archive changed')
    if receipt['fixturesSha256'] != digest(folder/'fixtures.tar'):
        raise ValueError('Production fixture archive changed')
    expected = {name: row[0] for name, row in IMAGES.items()} | EXTRA_IMAGES
    if set(receipt['images']) != set(expected) or any(receipt['images'][name]['tag'] != tag for name, tag in expected.items()):
        raise ValueError('Production candidate set is incomplete')
    if set(receipt['files']) != FIXTURES:
        raise ValueError('Production fixture set is incomplete')
    for relative, checksum in receipt['files'].items():
        path = folder/relative
        if not path.resolve().is_relative_to(folder.resolve()) or path.is_symlink() or digest(path) != checksum:
            raise ValueError('Prepared verification fixture changed')
    return receipt


def package():
    """Only archive the retained build: no compiler or dependency resolver."""
    receipt = json.loads((OUTPUT/'build.json').read_text())
    if receipt['fixturesSha256'] != digest(OUTPUT/'fixtures.tar'):
        raise ValueError('Production fixture archive changed')
    with tarfile.open(OUTPUT/'fixtures.tar') as archive:
        archive.extractall(OUTPUT, filter='data')
    receipt = validate_materials()
    run('docker', 'load', '-i', OUTPUT/'candidates.tar')
    for name, row in receipt['images'].items():
        if image_id(row['tag']) != row['id']:
            raise ValueError('Loaded image differs from built candidate: '+name)
        folder = ROOT/'build/ci/packaged'/name
        folder.mkdir(parents=True, exist_ok=True)
        run('docker', 'save', '-o', folder/'image.tar', row['tag'])
        write_json(folder/'image.json', dict(**identity(), **row, archiveSha256=digest(folder/'image.tar')))
    with tarfile.open(ROOT/'build/ci/verification-fixtures.tar', 'w') as archive:
        # Carry the original tar intact. Repacking extracted executables would
        # depend on the packaging host's filesystem permission semantics.
        archive.add(OUTPUT/'fixtures.tar', arcname='fixtures.tar')
        archive.add(OUTPUT/'build.json', arcname='build.json')


def load(component, folder):
    receipt = json.loads((folder/'image.json').read_text())
    expected = IMAGES[component][0] if component in IMAGES else EXTRA_IMAGES[component]
    if any(receipt.get(key) != value for key, value in identity().items()) or receipt['tag'] != expected:
        raise ValueError('Packaged image identity mismatch')
    if digest(folder/'image.tar') != receipt['archiveSha256']:
        raise ValueError('Packaged image archive changed')
    run('docker', 'load', '-i', folder/'image.tar')
    if image_id(expected) != receipt['id']:
        raise ValueError('Packaged image config digest changed')


def fixtures():
    with tarfile.open(ROOT/'build/ci/verification-fixtures.tar') as archive:
        archive.extractall(OUTPUT, filter='data')
    receipt = json.loads((OUTPUT/'build.json').read_text())
    if any(receipt.get(key) != value for key, value in identity().items()):
        raise ValueError('Fixture source/version mismatch')
    if set(receipt['files']) != FIXTURES:
        raise ValueError('Production fixture set is incomplete')
    if receipt['fixturesSha256'] != digest(OUTPUT/'fixtures.tar'):
        raise ValueError('Production fixture archive changed')
    with tarfile.open(OUTPUT/'fixtures.tar') as archive:
        archive.extractall(OUTPUT, filter='data')
    for relative, checksum in receipt['files'].items():
        path = OUTPUT/relative
        if not path.resolve().is_relative_to((OUTPUT/'fixtures').resolve()) or path.is_symlink() or digest(path) != checksum:
            raise ValueError('Fixture bytes differ from build')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('capture-java', 'java-quickstart', 'build', 'package', 'load', 'fixtures'))
    parser.add_argument('--profile', choices=('prod', 'quickstart'))
    parser.add_argument('--component', choices=tuple(IMAGES)+tuple(EXTRA_IMAGES))
    parser.add_argument('--folder', type=Path)
    args = parser.parse_args()
    if args.phase == 'capture-java':
        if not args.profile: parser.error('capture-java requires --profile')
        capture_java(args.profile)
    elif args.phase == 'load':
        if not args.component or not args.folder: parser.error('load requires --component and --folder')
        load(args.component, args.folder)
    else:
        {'java-quickstart': java_quickstart, 'build': build, 'package': package, 'fixtures': fixtures}[args.phase]()


if __name__ == '__main__':
    main()
