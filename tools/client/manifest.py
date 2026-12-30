# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Validate immutable client packages, omitting only explicitly unavailable macOS targets."""
import argparse
import hashlib
import json
import shutil
import sys
import tarfile
import zipfile
from pathlib import Path
from package import TARGETS, CROSS_TARGETS, ROOT, verify_binary

sys.path.insert(0,str(ROOT))
from tools.contracts.version import SEMVER


def manifest(source,output,version=None,unavailable_targets=()):
    version=(ROOT/'VERSION').read_text().strip() if version is None else version
    if not isinstance(version,str) or not SEMVER.fullmatch(version):raise ValueError('Invalid client release version')
    unavailable_targets=set(unavailable_targets)
    if not unavailable_targets <= {target for target in TARGETS if 'apple' in target}:raise ValueError('Only macOS targets may be unavailable')
    artifacts=[];names=set()
    for target in sorted(TARGETS | CROSS_TARGETS):
        if target in unavailable_targets:continue
        if target=='x86_64-pc-windows-gnu' and (source/f'olo-toolgate-client-{version}-x86_64-pc-windows-msvc.zip').exists():continue
        platform='WINDOWS' if 'windows' in target else 'MACOS' if 'apple' in target else 'LINUX'
        extension='zip' if platform=='WINDOWS' else 'tar.gz'
        name=f'olo-toolgate-client-{version}-{target}.{extension}';path=source/name
        if not path.exists(): continue
        if path.is_symlink() or not path.is_file() or not 0<path.stat().st_size<=104857600:raise ValueError('Invalid archive')
        executable='olo-toolgate-client.exe' if platform=='WINDOWS' else 'olo-toolgate-client'
        if platform=='WINDOWS':
            with zipfile.ZipFile(path) as archive:
                members=archive.namelist();raw=archive.read(executable);sbom=archive.read('sbom.cdx.json')
        else:
            with tarfile.open(path) as archive:
                members=archive.getnames();raw=archive.extractfile(executable).read();sbom=archive.extractfile('sbom.cdx.json').read()
        if len(set(members))!=len(members) or any(n.startswith('/') or '..' in n.split('/') for n in members):raise ValueError('Unsafe archive')
        verify_binary(raw,target)
        if json.loads(sbom)['bomFormat']!='CycloneDX':raise ValueError('Invalid dependency SBOM')
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if (source/(name+'.sha256')).read_text().strip()!=digest+'  '+name:raise ValueError('Checksum mismatch')
        artifacts.append(dict(platform=platform,target=target,filename=name,sha256=digest,bytes=path.stat().st_size));names.add(platform)
    if unavailable_targets:
        if {artifact['target'] for artifact in artifacts} != TARGETS-unavailable_targets:raise ValueError('Every available native target is required')
    elif names!={'WINDOWS','MACOS','LINUX'}:raise ValueError('A real Windows, macOS and Linux package is required')
    if len(artifacts)>6:raise ValueError('Choose at most six targets; do not mix two Windows toolchains for one release')
    output.mkdir(parents=True,exist_ok=True)
    extension_document=source/'extension.json'
    if extension_document.exists():
        extension=json.loads(extension_document.read_text(encoding='utf-8'))
        name=extension['filename']
        if extension['version']!=version or not name.startswith('olo-toolgate-chrome-'+version+'-') or Path(name).name!=name or not name.endswith('.zip'):raise ValueError('Invalid extension release')
        asset=source/name
        if asset.is_symlink() or not asset.is_file() or asset.stat().st_size!=extension['bytes'] or hashlib.sha256(asset.read_bytes()).hexdigest()!=extension['sha256']:raise ValueError('Extension checksum mismatch')
        for origin in (extension_document,asset,source/(name+'.sha256')):
            destination=output/origin.name
            if origin.resolve()!=destination.resolve():shutil.copyfile(origin,destination)
    for artifact in artifacts:
        for suffix in ('','.sha256'):
            origin=source/(artifact['filename']+suffix);destination=output/origin.name
            if origin.resolve()!=destination.resolve():shutil.copyfile(origin,destination)
    document=dict(version=version,artifacts=artifacts)
    (output/'manifest.json').write_text(json.dumps(document,indent=2)+'\n',encoding='utf-8',newline='\n')
    installers=[]
    for artifact in artifacts:
        extension={'WINDOWS':'setup.exe','MACOS':'dmg','LINUX':'run'}[artifact['platform']]
        name=f"olo-toolgate-client-{version}-{artifact['target']}.{extension}"
        path=source/name
        if not path.exists():continue
        if path.is_symlink() or not path.is_file() or not 0<path.stat().st_size<=104857600:raise ValueError('Invalid installer')
        checksum=hashlib.sha256(path.read_bytes()).hexdigest()
        if path.with_name(name+'.sha256').read_text().strip()!=checksum+'  '+name:raise ValueError('Installer checksum mismatch')
        for suffix in ('','.sha256'):
            origin=source/(name+suffix);destination=output/origin.name
            if origin.resolve()!=destination.resolve():shutil.copyfile(origin,destination)
        installers.append({**artifact,'filename':name,'sha256':checksum,'bytes':path.stat().st_size})
    if installers:
        if len(installers)!=len(artifacts):raise ValueError('All native targets require an installer')
        for installer in installers:
            suffix={'WINDOWS':'setup.exe','MACOS':'dmg','LINUX':'run'}[installer['platform']]
            alias=f"olo-toolgate-client-{installer['target']}.{suffix}"
            shutil.copyfile(output/installer['filename'],output/alias)
            (output/(alias+'.sha256')).write_text(installer['sha256']+'  '+alias+'\n',encoding='utf-8')
        (output/'installers.json').write_text(json.dumps(dict(version=version,artifacts=installers),indent=2)+'\n',encoding='utf-8',newline='\n')
    print(f'Validated {len(artifacts)} native client packages for public distribution')
    return document

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--source',type=Path,default=ROOT/'build/client/release');parser.add_argument('--output',type=Path,default=ROOT/'deploy/client-assets/release')
    parser.add_argument('--version',help='Exact pinned release version; defaults to the checkout VERSION')
    parser.add_argument('--unavailable-targets',default='',help='Comma-separated macOS targets with verified capacity-unavailable receipts')
    arguments=parser.parse_args();manifest(arguments.source,arguments.output,arguments.version,filter(None,arguments.unavailable_targets.split(',')))
