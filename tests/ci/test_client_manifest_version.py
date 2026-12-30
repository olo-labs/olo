# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Validate release packages against selection identity rather than controller VERSION."""
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools/client'))
from tools.client import manifest as client_manifest


class ClientManifestVersionTests(unittest.TestCase):
    def packages(self,source,version):
        for target in client_manifest.TARGETS:
            raw=bytearray(128)
            arm=target.startswith('aarch64')
            if 'windows' in target:
                raw[:2]=b'MZ';raw[60:64]=(64).to_bytes(4,'little')
                raw[64:68]=b'PE\0\0';raw[68:70]=(0xaa64 if arm else 0x8664).to_bytes(2,'little')
                extension='zip'
            elif 'linux' in target:
                raw[:6]=b'\x7fELF\x02\x01';raw[18:20]=(183 if arm else 62).to_bytes(2,'little')
                extension='tar.gz'
            else:
                raw[:4]=b'\xcf\xfa\xed\xfe';raw[4:8]=(0x100000c if arm else 0x1000007).to_bytes(4,'little')
                extension='tar.gz'
            path=source/f'olo-toolgate-client-{version}-{target}.{extension}'
            files={'olo-toolgate-client.exe' if 'windows' in target else 'olo-toolgate-client':bytes(raw),
                   'sbom.cdx.json':b'{"bomFormat":"CycloneDX"}'}
            if extension=='zip':
                with zipfile.ZipFile(path,'w') as archive:
                    for name,data in files.items():archive.writestr(name,data)
            else:
                with tarfile.open(path,'w:gz') as archive:
                    for name,data in files.items():
                        entry=tarfile.TarInfo(name);entry.size=len(data);archive.addfile(entry,io.BytesIO(data))
            path.with_name(path.name+'.sha256').write_text(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.name)

    def test_pinned_version_validates_six_targets_without_modifying_controller(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);source=root/'packages';source.mkdir()
            version='3.0.0-dev.96';self.packages(source,version)
            (root/'VERSION').write_text('3.0.0-dev')
            with patch.object(client_manifest,'ROOT',root):
                document=client_manifest.manifest(source,root/'selected',version)
                self.assertEqual(document['version'],version)
                self.assertEqual({a['target'] for a in document['artifacts']},client_manifest.TARGETS)
                with self.assertRaisesRegex(ValueError,'real Windows'):
                    client_manifest.manifest(source,root/'wrong','3.0.0-dev.95')
                path=next(source.glob('*.tar.gz'));path.write_bytes(path.read_bytes()+b'tampered')
                with self.assertRaisesRegex(ValueError,'Checksum mismatch'):
                    client_manifest.manifest(source,root/'tampered',version)
            self.assertEqual((root/'VERSION').read_text(),'3.0.0-dev')

    def test_unsafe_or_malformed_versions_are_rejected_before_reading_archives(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            for version in ('','../3.0.0','3.0.0/../../x','3.0.0\n','03.0.0'):
                with self.subTest(version=version),self.assertRaisesRegex(ValueError,'Invalid client release version'):
                    client_manifest.manifest(root,root/'out',version)

    def test_capacity_omissions_are_exact_and_never_hide_non_mac_failures(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);source=root/'packages';source.mkdir()
            version='3.0.0-dev.96';self.packages(source,version)
            macs={target for target in client_manifest.TARGETS if 'apple' in target}
            for missing in (set(),{next(iter(macs))},macs):
                document=client_manifest.manifest(source,root/'out',version,missing)
                self.assertEqual({a['target'] for a in document['artifacts']},client_manifest.TARGETS-missing)
            for path in source.glob('*apple*'):path.unlink()
            with self.assertRaisesRegex(ValueError,'real Windows'):
                client_manifest.manifest(source,root/'strict',version)
            document=client_manifest.manifest(source,root/'linux-windows',version,macs)
            self.assertEqual(len(document['artifacts']),4)
            for target in ('unknown-target','x86_64-unknown-linux-gnu','x86_64-pc-windows-msvc'):
                with self.subTest(target=target),self.assertRaisesRegex(ValueError,'Only macOS'):
                    client_manifest.manifest(source,root/'invalid',version,{target})
            next(source.glob('*aarch64-unknown-linux-gnu.tar.gz')).unlink()
            with self.assertRaisesRegex(ValueError,'Every available native target'):
                client_manifest.manifest(source,root/'missing-linux',version,macs)
