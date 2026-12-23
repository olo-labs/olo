# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Immutable production handoffs and the absence of builds after the build phase."""
import copy
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import tarfile
import unittest
from unittest.mock import patch

import yaml

from tools.ci import production_build as production

ROOT = Path(__file__).resolve().parents[2]


class ProductionHandoffTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.identity = dict(revision='a'*40, version='3.0.0-dev.1')
        self.patch = patch.object(production, 'identity', return_value=self.identity)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        (self.folder/'candidates.tar').write_bytes(b'candidate archive')
        (self.folder/'fixtures.tar').write_bytes(b'fixture archive')
        for name in production.FIXTURES:
            path = self.folder/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(name.encode())
        tags = {name: row[0] for name, row in production.IMAGES.items()} | production.EXTRA_IMAGES
        self.receipt = dict(**self.identity,
            archiveSha256=production.digest(self.folder/'candidates.tar'),
            fixturesSha256=production.digest(self.folder/'fixtures.tar'),
            images={name: dict(tag=tag, id='sha256:'+'b'*64) for name, tag in tags.items()},
            files={name: production.digest(self.folder/name) for name in production.FIXTURES})
        self.save()

    def save(self):
        (self.folder/'build.json').write_text(json.dumps(self.receipt))

    def test_complete_same_source_build_is_required(self):
        self.assertEqual(production.validate_materials(self.folder), self.receipt)
        original = copy.deepcopy(self.receipt)
        for field, value in [('revision', 'c'*40), ('version', '3.0.0-dev.2')]:
            self.receipt = {**original, field: value}
            self.save()
            with self.assertRaisesRegex(ValueError, 'source/version'):
                production.validate_materials(self.folder)

    def test_any_missing_image_or_fixture_blocks_packaging(self):
        original = copy.deepcopy(self.receipt)
        for field in ('images', 'files'):
            for name in original[field]:
                self.receipt = copy.deepcopy(original)
                del self.receipt[field][name]
                self.save()
                with self.subTest(field=field, name=name), self.assertRaisesRegex(ValueError, 'incomplete'):
                    production.validate_materials(self.folder)

    def test_modified_archives_and_fixture_bytes_are_rejected(self):
        for name in ('candidates.tar', 'fixtures.tar', *production.FIXTURES):
            path = self.folder/name
            before = path.read_bytes()
            path.write_bytes(before+b'changed')
            with self.subTest(name=name), self.assertRaises(ValueError):
                production.validate_materials(self.folder)
            path.write_bytes(before)

    def test_missing_or_changed_packaged_archive_never_invokes_docker(self):
        row = dict(**self.identity, tag=production.IMAGES['control'][0], id='sha256:'+'b'*64,
                   archiveSha256='0'*64)
        (self.folder/'image.json').write_text(json.dumps(row))
        (self.folder/'image.tar').write_bytes(b'changed')
        with patch.object(production, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'archive changed'):
                production.load('control', self.folder)
            run.assert_not_called()

    def test_load_requires_the_original_image_config(self):
        (self.folder/'image.tar').write_bytes(b'packaged archive')
        row = dict(**self.identity, tag=production.IMAGES['control'][0], id='sha256:'+'b'*64,
                   archiveSha256=production.digest(self.folder/'image.tar'))
        (self.folder/'image.json').write_text(json.dumps(row))
        with patch.object(production, 'run') as run, patch.object(production, 'image_id', return_value='sha256:'+'c'*64):
            with self.assertRaisesRegex(ValueError, 'config digest changed'):
                production.load('control', self.folder)
            self.assertEqual(run.call_args.args[:2], ('docker', 'load'))

    def test_fixture_archive_permissions_survive_packaging_without_repacking(self):
        def executable_modes(info):
            if info.name.endswith(('/toolgate', '/authorization')):
                info.mode = 0o755
            return info
        with tarfile.open(self.folder/'fixtures.tar', 'w') as archive:
            archive.add(self.folder/'fixtures', arcname='fixtures', filter=executable_modes)
        original = (self.folder/'fixtures.tar').read_bytes()
        self.receipt['fixturesSha256'] = production.digest(self.folder/'fixtures.tar')
        self.save()
        # Simulate a filesystem that does not preserve executable mode bits.
        for name in ('toolgate', 'authorization'):
            (self.folder/'fixtures'/name).chmod(0o644)
        def docker(*args, **kwargs):
            if args[:2] == ('docker', 'save'):
                Path(args[3]).write_bytes(b'packaged image')
        (self.folder/'build/ci').mkdir(parents=True)
        with patch.object(production, 'ROOT', self.folder), patch.object(production, 'OUTPUT', self.folder), \
                patch.object(production, 'run', side_effect=docker), \
                patch.object(production, 'image_id', return_value='sha256:'+'b'*64):
            production.package()
        with tarfile.open(self.folder/'build/ci/verification-fixtures.tar') as outer:
            self.assertEqual(outer.extractfile('fixtures.tar').read(), original)


class ProductionPhaseTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('docker'), 'Docker Compose CLI required for merged-model qualification')
    def test_langchain_run_uses_supported_options_and_cannot_build_the_agent(self):
        job = yaml.safe_load((ROOT/'.github/workflows/images.yml').read_text())['jobs']['langchain']
        commands = '\n'.join(step.get('run', '') for step in job['steps'])
        runs = [shlex.split(line.strip()) for line in commands.splitlines()
                if line.strip().startswith('docker compose ') and ' run ' in line]
        self.assertEqual(len(runs), 3)
        for command in runs:
            self.assertNotIn('--no-build', command)
            self.assertEqual(command[command.index('--pull')+1], 'never')
            compose = command[:command.index('run')]
            result = subprocess.run(compose+['--profile', 'ai', 'config', '--format', 'json'],
                                    cwd=ROOT/'examples/langchain', capture_output=True, text=True, check=True)
            agent = json.loads(result.stdout)['services']['agent']
            self.assertNotIn('build', agent)
            self.assertEqual(agent['pull_policy'], 'never')
            self.assertIn('image', agent)
            subprocess.run(command[:command.index('agent')]+['--help'], cwd=ROOT/'examples/langchain',
                           capture_output=True, text=True, check=True)

    def test_every_verification_stage_requires_packaging_and_rejects_build_fallbacks(self):
        jobs = yaml.safe_load((ROOT/'.github/workflows/images.yml').read_text())['jobs']
        self.assertEqual(jobs['package']['needs'], 'build')
        for name, job in jobs.items():
            commands = '\n'.join(step.get('run', '') for step in job.get('steps', []))
            if name in ('build', 'verify'):
                continue
            self.assertNotRegex(commands, r'(?m)^\s*(?:cargo |\./gradlew|docker build|docker compose build)')
            self.assertNotIn(' --build', commands)
            self.assertNotIn('if', job)
            if name != 'package':
                self.assertIn('package', job['needs'])
                self.assertEqual(job['env']['TOOLGATE_ARTIFACT_ONLY'], '1')
                self.assertIn('production_build.py load', commands)
                self.assertIn('production_build.py fixtures', commands)
        self.assertEqual(set(jobs['verify']['needs']), set(jobs)-{'verify'})

    def test_packaging_and_loading_do_not_resolve_or_compile(self):
        import ast
        module = ast.parse(Path(production.__file__).read_text())
        for node in module.body:
            if not isinstance(node, ast.FunctionDef) or node.name not in ('package', 'load', 'fixtures'):
                continue
            calls = [call for call in ast.walk(node) if isinstance(call, ast.Call)
                     and isinstance(call.func, ast.Name) and call.func.id == 'run']
            for call in calls:
                prefix = tuple(arg.value for arg in call.args[:2] if isinstance(arg, ast.Constant))
                self.assertIn(prefix, (('docker', 'load'), ('docker', 'save')))

    def test_missing_prepared_starter_and_cli_cannot_start_a_build(self):
        from tools.quickstart import check
        with patch.dict(os.environ, {'TOOLGATE_ARTIFACT_ONLY': '1'}, clear=True), patch.object(check, 'run') as run:
            with self.assertRaisesRegex(RuntimeError, 'retained starter'):
                check.starter_package()
            with self.assertRaisesRegex(RuntimeError, 'retained ToolGate CLI'):
                check.toolgate_cli()
            run.assert_not_called()

    def test_ordinary_starter_cannot_substitute_for_a_revocation_fixture(self):
        from tools.quickstart import check
        with patch.dict(os.environ, {'TOOLGATE_ARTIFACT_ONLY': '1', 'TOOLGATE_STARTER_PACKAGE': 'ordinary.olotool'}, clear=True), \
                patch.object(check, 'run') as run:
            with self.assertRaisesRegex(RuntimeError, 'retained starter'):
                check.starter_package(revocation=True)
            run.assert_not_called()

    def test_ci_build_barrier_includes_instrumented_and_diagnostic_builds(self):
        for filename in ('ci.yml', 'ci-manual.yml'):
            jobs = yaml.safe_load((ROOT/'.github/workflows'/filename).read_text())['jobs']
            self.assertEqual(set(jobs['images']['needs']), {'foundation', 'clients', 'coverage', 'zero-trust-diagnostics'})


if __name__ == '__main__':
    unittest.main()
