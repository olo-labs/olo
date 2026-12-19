# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.release import isolated_images as images


class IsolatedPromotionTests(unittest.TestCase):
    def test_collector_binds_released_packages_to_executed_sdk_inputs(self):
        with tempfile.TemporaryDirectory() as temporary:
            output=Path(temporary)
            evidence=output/'isolated/evidence'
            source=output/'source'
            commit='a'*40
            pin='sha256:'+'b'*64
            def write(path, value):
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(json.dumps(value))
            binary=evidence/'broker-image/olo-toolgate-tool-host'
            binary.parent.mkdir(parents=True)
            binary.write_bytes(b'qualified broker binary')
            common=dict(revision=commit,brokerBinarySha256=images.sha(binary),sourceSha256='source')
            write(evidence/'broker-image/image.json',dict(revision=commit,binarySha256=images.sha(binary),
                sourceSha256='source',image='localhost/broker@'+pin))
            write(evidence/'managed-runtime-image/image.json',dict(revision=commit,version='3.0.0',
                qualification='not-qualified',binarySha256=images.sha(binary)))
            write(output/'isolated/jvm/image.json',dict(revision=commit,qualification='not-qualified',imageDigest=pin))
            samples=[dict(packageId=name,packageVersion='3.0.0',packageDigest='package',artifactDigest='jar',
                          toolId=name+'/'+sample[0],arguments=sample[1],runtimeImageDigest=pin)
                     for name,sample in images.demo3_packages.SAMPLES.items()]
            sample_path=evidence/'jvm-samples/samples.json'
            write(sample_path,samples)
            write(evidence/'sandbox/conformance.json',dict(**common,passed=True,jvmImage='localhost/java@'+pin,
                brokerImage='localhost/broker@'+pin,image='python@'+pin,
                executedJvmSamples=[row['toolId'] for row in samples],jvmSamplesSha256=images.sha(sample_path)))
            write(evidence/'deployment/conformance.json',dict(**common,passed=True,brokerImage='localhost/broker@'+pin,workerImage='python@'+pin))
            write(evidence/'containment/conformance.json',dict(**common,passed=True))
            write(source/'build/release/olo-tools-3.0.0.json',dict(version='3.0.0',sourceCommit=commit,
                packages=[dict(packageId=row['packageId'],filename=row['packageId']+'.olotool') for row in samples]))
            # Collection stages validated release packages separately from the
            # producing gate's witnesses. Any difference must stop promotion.
            changed=json.loads(json.dumps(samples))
            changed[0]['artifactDigest']='different released JAR'
            with patch.object(images.demo3_packages,'stage',return_value=changed):
                with self.assertRaisesRegex(ValueError,'exact seven executed SDK inputs'):
                    images.collect(lambda *args:None,'olo-labs/olo','123',output,source,commit,'3.0.0')

    def test_mutated_archive_and_release_identity_refused_before_registry_write(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory=Path(temporary)
            rows={}
            for name in images.NAMES:
                archive=directory/(name+'.oci.tar')
                archive.write_bytes(name.encode())
                rows[name]=dict(archive=archive.name,sha256=images.sha(archive),imageDigest='sha256:'+'b'*64)
            manifest=dict(schemaVersion=1,sourceCommit='a'*40,version='3.0.0',images=rows,
                          deploymentQualificationRequired=True,marketplaceAcceptance='pending')
            (directory/'promotion.json').write_text(json.dumps(manifest))
            with patch.object(images.starter_jvm_image,'image_digest',return_value='sha256:'+'b'*64):
                self.assertEqual(images.verify(directory,'a'*40,'3.0.0'),manifest)
                with self.assertRaises(ValueError): images.verify(directory,'c'*40,'3.0.0')
                (directory/'tool_host.oci.tar').write_bytes(b'changed')
                with patch.object(images.subprocess,'run') as execute:
                    with self.assertRaises(ValueError): images.publish(directory,'a'*40,'3.0.0','ololab',execute=execute)
                    execute.assert_not_called()
