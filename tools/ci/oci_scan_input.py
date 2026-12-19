# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Materialize exact OCI archive bytes as the layout consumed by Trivy 0.61."""
import argparse
import hashlib
from pathlib import Path
import re
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.ci.starter_jvm_image import image_digest


def materialize(archive, output):
    selected = image_digest(archive)
    # Never overwrite a prior scan input or follow an existing destination link.
    output.mkdir(parents=True, exist_ok=False)
    with tarfile.open(archive, 'r:') as source:
        members = source.getmembers()
        for member in members:
            if member.isdir() and member.name.rstrip('/') in ('blobs', 'blobs/sha256'):
                continue
            if not member.isfile() or not (member.name in ('oci-layout', 'index.json')
                    or re.fullmatch(r'blobs/sha256/[a-f0-9]{64}', member.name)):
                raise ValueError('Unsafe or unsupported OCI scan member')
        for member in members:
            if member.isdir(): continue
            target = output/member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            digest = hashlib.sha256()
            with source.extractfile(member) as stream, target.open('xb') as destination:
                while block := stream.read(1024*1024):
                    digest.update(block)
                    destination.write(block)
            if member.name.startswith('blobs/') and digest.hexdigest() != target.name:
                raise ValueError('OCI scan blob digest mismatch')
    return selected


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(materialize(args.archive, args.output))
