# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Limit dependency traffic without bypassing source, native or runtime gates."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
from tests.ci.native_matrix import default_rows
from unittest.mock import patch
import zipfile

import yaml
from tools.ci import gradle_build, java_dependency_seed, prepare_java_dependencies
from tools.client import runtime_check

ROOT = Path(__file__).resolve().parents[2]


class RepositoryBackoffTests(unittest.TestCase):
    def test_throttling_suppresses_pom_probes_and_metadata_refresh(self):
        text = ("Plugin [id: 'io.quarkus', version: '4.0.1'] was not found\n"
                "Could not resolve all files for configuration\n"
                "Could not GET '"+gradle_build.CENTRAL+"example.pom'. Received status code 429 from server")
        with patch.object(gradle_build, 'published_dependency', side_effect=AssertionError('No extra upstream probes')):
            reason = gradle_build.retry_reason(text, published=lambda _:self.fail('Unexpected POM probe'))
        self.assertEqual(reason, 'Maven Central request was throttled')
        self.assertEqual(60, gradle_build.retry_delay(text, 0, reason, jitter=lambda:0))
        self.assertEqual(185, gradle_build.retry_delay(text, 1, reason, jitter=lambda:5))

    def test_server_retry_after_is_a_minimum_and_long_cooldowns_stop(self):
        reason = 'Maven Central request was throttled'
        self.assertEqual(240, gradle_build.retry_delay('Retry-After: 240', 0, reason, jitter=lambda:0))
        self.assertEqual(120, gradle_build.retry_delay('Retry-After: Thu, 01 Jan 1970 00:02:00 GMT',
                                                    0, reason, now=lambda:0, jitter=lambda:0))
        self.assertEqual(60, gradle_build.retry_delay('Retry-After: invalid', 0, reason, jitter=lambda:0))
        with self.assertRaisesRegex(ValueError, 'stop instead of retrying early'):
            gradle_build.retry_delay('Retry-After: 601', 0, reason, jitter=lambda:0)

    def test_tests_and_unrelated_failures_are_not_replayed(self):
        throttle = gradle_build.CENTRAL+'example.pom Received status code 429 from server\nCould not resolve all files for configuration'
        for failure in ('> Task :control-plane:test FAILED', '> Task :control-plane:enterpriseTest FAILED', 'error: compilation failed'):
            self.assertIsNone(gradle_build.retry_reason(throttle+'\n'+failure))
        self.assertIsNotNone(gradle_build.retry_reason(throttle+'\n> Task :toolgatePrepareJavaDependencies FAILED'))


class DependencyCheckpointTests(unittest.TestCase):
    def test_checkpoints_include_completed_downloads_and_bind_source_run_and_hash(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            home, output = root/'gradle', root/'build'
            files = {'caches/modules-2/files-2.1/group/library/1/hash/lib.jar': b'jar',
                     'caches/modules-2/metadata-2.107/index.bin': b'metadata',
                     'olo-toolgate-bootstrap/gradle-test/bin/gradle': b'bootstrap',
                     'olo-toolgate-bootstrap/gradle-test.zip': b'exclude',
                     'caches/modules-2/files-2.1/incomplete.part-1': b'exclude',
                     'caches/modules-2/metadata-2.107/cache.lock': b'exclude',
                     'gradle.properties': b'private setting'}
            for name, raw in files.items():
                path = home/name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
            with patch.object(java_dependency_seed, 'revision', return_value='a'*40), patch.dict(os.environ, GITHUB_RUN_ID='123'):
                java_dependency_seed.create(home, output)
                java_dependency_seed.verify(output)
                archive = output/'trigger-package-sdk/gradle-cache.tar.gz'
                with tarfile.open(archive) as bundle:
                    archived = {row.name for row in bundle if row.isfile()}
                self.assertEqual(archived, {name for name, value in files.items() if value != b'exclude' and name != 'gradle.properties'})
                with patch.dict(os.environ, GITHUB_RUN_ID='124'), self.assertRaisesRegex(ValueError, 'differs from this run/source'):
                    java_dependency_seed.verify(output)
                with patch.object(java_dependency_seed, 'revision', return_value='b'*40), self.assertRaises(ValueError):
                    java_dependency_seed.verify(output)
                archive.write_bytes(archive.read_bytes()+b'changed')
                with self.assertRaises(ValueError): java_dependency_seed.verify(output)


class PreparedNativeRuntimeTests(unittest.TestCase):
    def test_native_gate_reuses_validated_current_packages_and_refuses_changed_bytes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root/'VERSION').write_text('3.0.0-test.1')
            cli = root/'toolgate'; cli.write_bytes(b'owned cli fixture')
            source = root/'core'; source.mkdir()
            rows = []
            for sdk in ('java', 'python'):
                identity = runtime_check.PACKAGE+('-python' if sdk == 'python' else '')
                path = source/(identity+'-0.1.0.olotool')
                with zipfile.ZipFile(path, 'w') as archive:
                    archive.writestr('toolgate-package.json', json.dumps(dict(id=identity, sdk={'version':'3.0.0-test.1'})))
                rows.append(dict(id=identity, artifact=path.name, artifactSha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            (source/'core-packages.lock.json').write_text(json.dumps(dict(schemaVersion=1, sdkVersion='3.0.0-test.1', packages=rows)))
            with patch.object(runtime_check, 'ROOT', root), patch.object(runtime_check, 'run') as execute:
                self.assertEqual(source, runtime_check.prepared_core_packages(source, cli, ('java', 'python')))
                self.assertEqual([call.args[0][1] for call in execute.call_args_list], ['validate', 'validate'])
                execute.reset_mock()
                (source/rows[0]['artifact']).write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                    runtime_check.prepared_core_packages(source, cli, ('java',))
                execute.assert_not_called()


class JavaLaneTests(unittest.TestCase):
    def workflow(self, name):
        return yaml.safe_load((ROOT/'.github/workflows'/name).read_text(encoding='utf-8'))

    def test_explicit_java_dependencies_form_one_lane_without_cancelling_queued_jobs(self):
        jobs = self.workflow('foundation.yml')['jobs']
        lane = ('trigger-package-sdk', 'examples', 'java', 'core-mcp', 'scans')
        for before, after in zip(lane, lane[1:]):
            self.assertIn(before, jobs[after]['needs'])
        for name in lane:
            self.assertNotIn('concurrency', jobs[name])
            self.assertIn('-Dorg.gradle.workers.max=2', jobs[name]['env']['GRADLE_OPTS'])
            self.assertIn('-Dmaven.artifact.threads=2', jobs[name]['env']['MAVEN_OPTS'])
        for name, seed in [('examples','trigger-package-sdk'), ('java','java-downloads-examples'),
                           ('core-mcp','java-downloads-java'), ('scans','java-downloads-core-mcp')]:
            restore = next(step for step in jobs[name]['steps'] if step.get('id') == 'java-downloads')
            self.assertNotIn('if', restore)
            self.assertEqual(seed, restore['with']['seed-artifact'])
            self.assertEqual('${{ !inputs.development_source }}', restore['with']['enabled'])

    def test_initial_classpath_preparation_covers_inventory_without_test_execution(self):
        with patch.object(prepare_java_dependencies.gradle_build, 'build') as build:
            prepare_java_dependencies.prepare()
        calls = build.call_args_list
        roots = [Path(call.args[0][call.args[0].index('-p')+1]) for call in calls]
        self.assertIn(ROOT, roots)
        self.assertIn(ROOT/'core-mcp/hello-world', roots)
        self.assertIn(ROOT/'examples/java-tools', roots)
        self.assertIn(ROOT/'examples/mocked-tools', roots)
        self.assertIn(ROOT/'bot/tools', roots)
        for call in calls:
            command = call.args[0]
            self.assertEqual(':toolgatePrepareJavaDependencies', command[-1])
            self.assertIn('--no-configuration-cache', command)
            self.assertNotIn('test', command)
            self.assertNotIn('build', command)

    def test_native_and_coverage_wait_for_the_producer_and_native_has_no_java_rebuild(self):
        for name in ('ci.yml', 'ci-manual.yml'):
            jobs = self.workflow(name)['jobs']
            self.assertEqual('foundation', jobs['clients']['needs'])
            self.assertEqual('foundation', jobs['coverage']['needs'])
            self.assertTrue(jobs['coverage']['with']['dependency_seed'])
        native = self.workflow('client.yml')['jobs']['native']
        self.assertEqual(4, len(default_rows(native)))
        gate = next(step for step in native['steps'] if 'runtime_check.py' in step.get('run', ''))
        self.assertIn('--core-packages build/core-mcp', gate['run'])
        self.assertFalse(any(step.get('uses') == './.github/actions/java-dependency-cache' for step in native['steps']))
        build = self.workflow('build-release.yml')['jobs']
        self.assertIn('foundation', build['clients']['needs'])
        manual = self.workflow('manual-development-release.yml')['jobs']
        self.assertIn('foundation', manual['native']['needs'])


if __name__ == '__main__':
    unittest.main()
