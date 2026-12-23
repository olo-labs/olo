# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Dependency reuse must survive build failures without caching SDK outputs or credentials."""
import os
from pathlib import Path
import shutil
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

from tools.ci import docker_gradle_cache

ROOT = Path(__file__).resolve().parents[2]
ACTION = './.github/actions/java-dependency-cache'
BASH = shutil.which('bash') if os.name != 'nt' else 'C:/Program Files/Git/bin/bash.exe'


class JavaDependencyCacheTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.action = yaml.safe_load((ROOT/'.github/actions/java-dependency-cache/action.yml').read_text())
        cls.config = next(step for step in cls.action['runs']['steps'] if step.get('id') == 'config')

    def configure(self, directory, **overrides):
        output = Path(directory)/'outputs'
        output.write_text('')
        environment = dict(os.environ, GITHUB_OUTPUT=output.as_posix(), GITHUB_RUN_ID='100',
                           GITHUB_RUN_ATTEMPT='1', CACHE_MODE='restore', CACHE_KEY='',
                           CACHE_PREFIX='java-downloads-v1-Linux-X64-jdk21-foundation-examples',
                           DEPENDENCY_HASH='pins', CACHE_GRADLE_HOME='~/.gradle',
                           CACHE_MAVEN_REPOSITORY='build/java-sdk-e2e-m2', CACHE_DOCKER='true')
        environment.update(overrides)
        subprocess.run([BASH, '-e', '-c', self.config['run']], env=environment, check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return output.read_text()

    def test_new_attempt_retains_partial_downloads_in_a_new_immutable_entry(self):
        with tempfile.TemporaryDirectory() as directory:
            first = self.configure(directory)
            second = self.configure(directory, GITHUB_RUN_ATTEMPT='2')
            self.assertIn('pins-100-1\n', first)
            self.assertIn('pins-100-2\n', second)
            self.assertEqual(first.split('restore-keys<<')[1], second.split('restore-keys<<')[1])
            original = first.splitlines()[0].removeprefix('key=')
            saved = self.configure(directory, CACHE_MODE='save', CACHE_KEY=original, DEPENDENCY_HASH='stamped')
            self.assertEqual(first.splitlines()[0], saved.splitlines()[0])
            with self.assertRaises(subprocess.CalledProcessError):
                self.configure(directory, CACHE_MODE='save', CACHE_KEY='')

    def test_cached_paths_exclude_credentials_outputs_and_obsolete_failure_markers(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self.configure(directory).split('paths<<CACHE_PATHS\n')[1].splitlines()[:-1]
        positive = [path for path in paths if not path.startswith('!')]
        self.assertEqual(positive, ['~/.gradle/caches/modules-2/files-2.1',
                                   '~/.gradle/caches/modules-2/metadata-*',
                                   '~/.gradle/olo-toolgate-bootstrap', '.dev/dependency-metadata',
                                   'build/java-sdk-e2e-m2', 'build/ci/docker-gradle-cache'])
        self.assertIn('!build/java-sdk-e2e-m2/io/ololabs', paths)
        self.assertIn('!build/java-sdk-e2e-m2/**/*.lastUpdated', paths)
        self.assertFalse(any('settings.xml' in path or 'gradle.properties' in path for path in paths))

    def test_every_java_job_uses_the_common_setup_and_failure_save(self):
        expected = {'foundation': {'examples', 'java', 'core-mcp', 'trigger-package-sdk', 'scans'},
                    'images': {'build'},
                    'quality-summary': {'reports'}}
        scopes = set()
        for workflow, names in expected.items():
            jobs = yaml.safe_load((ROOT/f'.github/workflows/{workflow}.yml').read_text())['jobs']
            for name in names:
                with self.subTest(workflow=workflow, job=name):
                    steps = jobs[name]['steps']
                    restore, save = [step for step in steps if step.get('uses') == ACTION]
                    scope = restore['with']['scope']
                    self.assertNotIn(scope, scopes)
                    scopes.add(scope)
                    self.assertEqual(scope, save['with']['scope'])
                    self.assertEqual('save', save['with']['mode'])
                    self.assertTrue(save['continue-on-error'])
                    self.assertIn('always()', save['if'])
                    self.assertIn('steps.java-downloads.outputs.key', save['if'])
                    self.assertEqual('${{ steps.java-downloads.outputs.key }}', save['with']['key'])
                    if workflow != 'quality-summary':
                        if workflow == 'foundation' and name == 'trigger-package-sdk':
                            self.assertIn('!inputs.development_source', restore['if'])
                        else:
                            self.assertEqual('${{ !inputs.development_source }}', restore['with']['enabled'])
                        self.assertIn('inputs.source_sha == github.sha', save['if'])
                    if workflow == 'foundation' and name != 'trigger-package-sdk':
                        self.assertEqual('true', restore['with']['seed'])
                        self.assertIn('trigger-package-sdk', jobs[name]['needs'])
                    if workflow != 'client':
                        stamp = next(step for step in steps if step.get('name') == 'Derive build versions from version.json')
                        self.assertLess(steps.index(restore), steps.index(stamp))
        producer = yaml.safe_load((ROOT/'.github/workflows/foundation.yml').read_text())['jobs']['trigger-package-tests']
        self.assertFalse(any(step.get('uses') == ACTION for step in producer['steps']))
        self.assertIn('--offline', '\n'.join(step.get('run', '') for step in producer['steps']))

    def test_shared_cache_preserves_failures_and_pull_requests_cannot_publish(self):
        save = next(step for step in self.action['runs']['steps'] if step.get('uses', '').startswith('actions/cache/save@'))
        self.assertIn('always()', save['if'])
        self.assertIn("github.event_name != 'pull_request'", save['if'])
        self.assertTrue(save['continue-on-error'])

    def test_save_short_circuits_hashing_after_generated_files_exist(self):
        # GitHub evaluates step env expressions before the shell starts. Reusing
        # CACHE_KEY in Bash alone cannot prevent a failing hashFiles() call.
        expression = self.config['env']['DEPENDENCY_HASH']
        self.assertTrue(expression.startswith("${{ inputs.enabled == 'true' && inputs.mode == 'restore' && hashFiles("))
        self.assertTrue(expression.endswith(" || '' }}"))
        self.assertEqual('${{ inputs.key }}', self.config['env']['CACHE_KEY'])

    def test_image_jobs_require_compiled_outputs_instead_of_dependency_caches(self):
        jobs = yaml.safe_load((ROOT/'.github/workflows/images.yml').read_text())['jobs']
        for name, job in jobs.items():
            if name not in ('build', 'package', 'verify'):
                self.assertFalse(any(step.get('uses') == ACTION for step in job['steps']))
                self.assertIn('package', job['needs'])
        self.assertTrue(any(step.get('with', {}).get('name') == 'compiled-java' for step in jobs['build']['steps']))
        steps = self.action['runs']['steps']
        seed = next(step for step in steps if step.get('name') == 'Seed host and Docker dependency files from Quickstart')
        docker = next(step for step in steps if step.get('name') == 'Seed Docker Gradle cache mount')
        self.assertLess(steps.index(seed), steps.index(docker))
        self.assertIn("steps.image-seed.outcome == 'success'", seed['if'])
        self.assertTrue(seed['continue-on-error'])

    def test_image_snapshot_preserves_downloads_and_executable_bootstrap(self):
        steps = self.action['runs']['steps']
        archive = next(step for step in steps if step.get('id') == 'image-archive')
        restore = next(step for step in steps if step.get('name') == 'Seed host and Docker dependency files from Quickstart')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root/'build/ci/docker-gradle-cache'
            artifact = root/'artifact'
            artifact.mkdir()
            jar = source/'caches/modules-2/files-2.1/example/lib/1/hash/lib-1.jar'
            jar.parent.mkdir(parents=True)
            jar.write_bytes(b'downloaded dependency')
            bootstrap = source/'olo-toolgate-bootstrap/gradle-test/bin/gradle'
            bootstrap.parent.mkdir(parents=True)
            bootstrap.write_text('#!/bin/sh\nexit 0\n')
            bootstrap.chmod(0o755)
            subprocess.run([BASH, '-e', '-c', archive['run']], cwd=root, check=True)
            shutil.move(root/'build/ci/quickstart-java-downloads.tar.gz', artifact/'quickstart-java-downloads.tar.gz')
            # Restore into a different, empty job workspace and Gradle home.
            consumer = root/'consumer'
            consumer.mkdir()
            helper = consumer/'tools/ci/gradle_cache_seed.py'
            helper.parent.mkdir(parents=True)
            shutil.copy2(ROOT/'tools/ci/gradle_cache_seed.py', helper)
            home = root/'consumer-gradle'
            # Relative paths also work in Git Bash, where GNU tar interprets a
            # Windows drive prefix as a remote archive host.
            environment = dict(os.environ, CACHE_GRADLE_HOME='../consumer-gradle', IMAGE_SEED_DIRECTORY='../artifact')
            command = restore['run'].replace('python3 ', shlex.quote(Path(sys.executable).as_posix())+' ', 1)
            subprocess.run([BASH, '-e', '-c', command], cwd=consumer, env=environment, check=True)
            self.assertEqual(jar.read_bytes(), (home/jar.relative_to(source)).read_bytes())
            self.assertEqual(jar.read_bytes(), (consumer/'build/ci/docker-gradle-cache'/jar.relative_to(source)).read_bytes())
            if os.name != 'nt':
                self.assertTrue(os.access(home/bootstrap.relative_to(source), os.X_OK))

    def test_docker_transfer_runs_even_when_layer_inputs_are_unchanged(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(docker_gradle_cache.subprocess, 'run') as run:
            docker_gradle_cache.transfer('save', Path(directory)/'cache')
            arguments = run.call_args.args[0]
            self.assertNotIn('--no-cache', arguments)
            self.assertTrue(arguments[arguments.index('--build-arg')+1].startswith('TOOLGATE_CACHE_TRANSFER='))
            self.assertIn('type=local,dest=', arguments[arguments.index('--output')+1])
            source = run.call_args.kwargs['input']
            self.assertIn('--mount=type=cache,target=/root/.gradle', source)
            self.assertIn('caches/modules-2/files-2.1', source)
            self.assertNotIn('gradle.properties', source)
            self.assertNotIn('build/sdk-repo', source)
            self.assertIn("-name '*.part-*'", source)

    def test_langchain_verification_uses_outputs_and_local_source_build_keeps_its_named_cache(self):
        jobs = yaml.safe_load((ROOT/'.github/workflows/images.yml').read_text())['jobs']
        self.assertFalse(any(step.get('uses') == ACTION for step in jobs['langchain']['steps']))
        self.assertIn('TOOLGATE_LANGCHAIN_PACKAGES', jobs['langchain']['env'])
        package = (ROOT/'examples/langchain/package.Dockerfile').read_text()
        self.assertIn('id=toolgate-langchain-gradle,target=/root/.gradle', package)
        for direction in ('restore', 'save'):
            self.assertIn('--mount=type=cache,id=toolgate-langchain-gradle,target=/root/.gradle',
                          docker_gradle_cache.dockerfile(direction, 'toolgate-langchain-gradle'))
        with self.assertRaises(ValueError):
            docker_gradle_cache.dockerfile('restore', 'invalid,id=other\nRUN false')


if __name__ == '__main__':
    unittest.main()
