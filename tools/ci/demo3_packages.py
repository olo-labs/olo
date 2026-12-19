# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Stage the exact seven pinned Demo 3 Java artifacts for the live OCI gate.

This verifies package inputs only; it never supplies expected execution output.
"""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from bot.bundle import MAX_PACKAGE, digest, inventory, package

SAMPLES = {
    'examples.loans': ('evaluate', dict(applicantId='A-1001', amount=8000, termMonths=12, purpose='HOME_IMPROVEMENT')),
    'examples.care': ('patient', dict(mrn='MRN-1001')),
    'examples.incidents': ('incidents', dict(priority='P1')),
    'examples.support': ('customer', dict(idOrEmail='BEN.CARTER@example.net')),
    'examples.hr': ('employee', dict(query='becker')),
    'examples.fraud': ('alerts', dict(minScore=70)),
    'examples.claims': ('policy', dict(policyId='POL-2001')),
}


def stage(paths, output, image_digest, version):
    if not re.fullmatch(r'sha256:[a-f0-9]{64}', image_digest):
        raise ValueError('An immutable JVM manifest digest is required')
    selected = {}
    for path in paths:
        if path.is_symlink():
            raise ValueError('Linked package input')
        raw = path.read_bytes()
        metadata, manifest = package(raw)
        name = metadata['packageId']
        if name not in SAMPLES or name in selected:
            raise ValueError('Exactly one archive per Demo 3 package is required')
        if metadata['version'] != version or version == '0.1.0':
            raise ValueError('A fresh current product package version is required')
        if (len(manifest['runtimes']) != 1 or manifest['runtimes'][0]['runtimeId'] != 'jvm'
                or manifest['runtimes'][0].get('language') != 'java' or manifest['runtimes'][0].get('version') != '21'
                or manifest['runtimes'][0].get('baseImageDigest') != image_digest
                or manifest['sdk']['protocol'] != dict(min=2, max=2)):
            raise ValueError('Demo 3 requires protocol v2 and the exact pinned JVM runtime')
        tool, arguments = SAMPLES[name]
        tool_id = name+'/'+tool
        matches = [row for row in manifest['tools'] if row['descriptor']['toolId'] == tool_id]
        if len(matches) != 1 or matches[0]['descriptor']['effect']['safety'] != 'READ_ONLY':
            raise ValueError('The qualification sample must be a declared read-only tool')
        descriptor = matches[0]
        artifacts = [row for row in manifest['artifacts'] if row['artifactId'] in descriptor['artifactIds']]
        if (len(artifacts) != 1 or artifacts[0]['runtimeId'] != 'jvm'
                or descriptor['runtimeId'] != 'jvm'
                or artifacts[0]['mediaType'] != 'application/java-archive'
                or descriptor['entryPoint'] != 'io.ololabs.toolgate.runtime.Main'):
            raise ValueError('One current SDK Java artifact is required')
        artifact = artifacts[0]
        jar = inventory(raw, MAX_PACKAGE, 128*1024*1024)[artifact['path']]
        if digest(jar) != artifact['artifactDigest'] or len(jar) != artifact['sizeBytes']:
            raise ValueError('Java artifact content differs from package metadata')
        selected[name] = (metadata, tool_id, arguments, jar)
    if set(selected) != set(SAMPLES):
        raise ValueError('All seven Demo 3 packages are mandatory')
    output.mkdir(parents=True, exist_ok=True)
    samples = []
    for name, (metadata, tool_id, arguments, jar) in sorted(selected.items()):
        target = output/(name+'.jar')
        if target.is_symlink() or target.exists() and target.read_bytes() != jar:
            raise ValueError('Conflicting sample staging content; preserve existing evidence')
        target.write_bytes(jar)
        samples.append(dict(packageId=name, packageVersion=version, packageDigest=metadata['packageDigest'],
                            artifact=str(target.resolve()), artifactDigest=digest(jar), toolId=tool_id,
                            arguments=arguments, runtimeImageDigest=image_digest))
    (output/'samples.json').write_text(json.dumps(samples, indent=2)+'\n', encoding='utf-8')
    return samples


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packages', type=Path, default=ROOT/'examples/mocked-tools')
    parser.add_argument('--output', type=Path, default=ROOT/'build/security/jvm-samples')
    parser.add_argument('--image-digest', required=True)
    args = parser.parse_args()
    stage(sorted(args.packages.glob('*/build/toolgate/*.olotool')), args.output,
          args.image_digest, (ROOT/'VERSION').read_text().strip())
