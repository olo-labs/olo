# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

from tools.ci.oci_scan_input import materialize


class OciScanInputTests(unittest.TestCase):
    def fixture(self, root, extra=None):
        entries={'oci-layout':b'{"imageLayoutVersion":"1.0.0"}'}
        def blob(raw):
            digest=hashlib.sha256(raw).hexdigest()
            entries['blobs/sha256/'+digest]=raw
            return 'sha256:'+digest
        config=blob(b'{"os":"linux","architecture":"amd64"}')
        layer=blob(b'actual compressed layer bytes')
        raw=json.dumps(dict(schemaVersion=2,config=dict(digest=config),layers=[dict(digest=layer)])).encode()
        selected=blob(raw)
        entries['index.json']=json.dumps(dict(schemaVersion=2,manifests=[dict(digest=selected,size=len(raw),
            mediaType='application/vnd.oci.image.manifest.v1+json')])).encode()
        path=root/'image.tar'
        with tarfile.open(path,'w:') as archive:
            for name,value in entries.items():
                member=tarfile.TarInfo(name);member.size=len(value)
                archive.addfile(member,io.BytesIO(value))
            if extra:
                member,value=extra
                archive.addfile(member,io.BytesIO(value))
        return path,entries,selected

    def test_layout_preserves_exact_bytes_and_manifest_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            archive,entries,selected=self.fixture(root)
            output=root/'layout'
            self.assertEqual(materialize(archive,output),selected)
            self.assertEqual({p.relative_to(output).as_posix():p.read_bytes() for p in output.rglob('*') if p.is_file()},entries)
            with self.assertRaises(FileExistsError): materialize(archive,output)

    def test_links_traversal_and_corrupted_blobs_are_refused(self):
        for kind in ('link','traversal','blob'):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as temporary:
                root=Path(temporary)
                member=tarfile.TarInfo('../escaped' if kind=='traversal' else 'blobs/sha256/'+'0'*64)
                if kind=='link':
                    member.type=tarfile.SYMTYPE;member.linkname='/etc/passwd';raw=b''
                else:
                    raw=b'corrupt';member.size=len(raw)
                archive,_,_=self.fixture(root,(member,raw))
                with self.assertRaises(ValueError): materialize(archive,root/'layout')
                self.assertFalse((root/'escaped').exists())
