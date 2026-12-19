# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

import yaml
from tools.ci import demo3_packages as demo


class Demo3PackagesTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.pin = 'sha256:'+'a'*64
        self.version = '3.0.0-dev.91'

    def archive(self, name, **changes):
        tool = demo.SAMPLES[name][0]
        jar = b'fixture jar for '+name.encode()
        manifest = dict(schemaVersion=2, id=name, version=self.version,
            sdk=dict(protocol=dict(min=2, max=2)),
            runtimes=[dict(runtimeId='jvm', language='java', version='21', baseImageDigest=self.pin)],
            artifacts=[dict(artifactId='tool', runtimeId='jvm', mediaType='application/java-archive',
                            path='artifacts/tool.jar', artifactDigest=demo.digest(jar), sizeBytes=len(jar))],
            tools=[dict(runtimeId='jvm', entryPoint='io.ololabs.toolgate.runtime.Main', artifactIds=['tool'],
                        descriptor=dict(toolId=name+'/'+tool, effect=dict(safety='READ_ONLY')))])
        manifest.update(changes)
        files = {'toolgate-package.json': json.dumps(manifest).encode(), 'artifacts/tool.jar': jar}
        files['CHECKSUMS.sha256'] = ''.join(hashlib.sha256(raw).hexdigest()+'  '+path+'\n'
            for path, raw in sorted(files.items())).encode()
        output = io.BytesIO()
        with zipfile.ZipFile(output, 'w') as archive:
            for path, raw in files.items(): archive.writestr(path, raw)
        path = self.root/(name+'.olotool')
        path.write_bytes(output.getvalue())
        return path

    def test_all_seven_exact_jars_are_staged_without_expected_output(self):
        paths = [self.archive(name) for name in demo.SAMPLES]
        output = self.root/'staged'
        samples = demo.stage(paths, output, self.pin, self.version)
        self.assertEqual(7, len(samples))
        for sample in samples:
            self.assertEqual(demo.digest(Path(sample['artifact']).read_bytes()), sample['artifactDigest'])
            self.assertEqual(self.pin, sample['runtimeImageDigest'])
            self.assertNotIn('expectedOutput', sample)
        self.assertEqual(samples, json.loads((output/'samples.json').read_text()))

    def test_missing_duplicate_native_wrong_pin_and_old_version_are_refused(self):
        paths = [self.archive(name) for name in demo.SAMPLES]
        for invalid in (paths[:-1], paths+[paths[0]]):
            with self.assertRaises(ValueError): demo.stage(invalid, self.root/'invalid', self.pin, self.version)
        for changes in (dict(runtimes=[dict(runtimeId='jvm')]),
                        dict(runtimes=[dict(runtimeId='jvm', baseImageDigest='sha256:'+'b'*64)]),
                        dict(version='0.1.0'), dict(sdk=dict(protocol=dict(min=1, max=1)))):
            with self.subTest(changes=changes):
                self.archive('examples.loans', **changes)
                with self.assertRaises(ValueError): demo.stage(paths, self.root/'invalid', self.pin, self.version)
        self.assertFalse((self.root/'invalid').exists())

    def test_conflicting_staged_bytes_are_preserved(self):
        paths = [self.archive(name) for name in demo.SAMPLES]
        output = self.root/'staged'
        demo.stage(paths, output, self.pin, self.version)
        jar = output/'examples.loans.jar'
        jar.write_bytes(b'prior evidence')
        with self.assertRaisesRegex(ValueError, 'preserve existing evidence'):
            demo.stage(paths, output, self.pin, self.version)
        self.assertEqual(b'prior evidence', jar.read_bytes())

    def test_live_gate_requires_the_producing_packages_and_actual_samples(self):
        job = yaml.safe_load((demo.ROOT/'.github/workflows/foundation.yml').read_text())['jobs']['rust']
        self.assertIn('examples', job['needs'])
        self.assertTrue(any(step.get('with', {}).get('name') == 'foundation-stage-tool-packages'
                            for step in job['steps']))
        script = '\n'.join(step.get('run', '') for step in job['steps'])
        self.assertIn('--jvm-samples build/security/jvm-samples/samples.json', script)


if __name__ == '__main__': unittest.main()
