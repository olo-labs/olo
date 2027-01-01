# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""CodeQL must trace a fresh Java compile and retain the scanned languages."""
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]


class CodeQLWorkflowTests(unittest.TestCase):
    def test_compiler_tracing_and_scanning_permissions_are_explicit(self):
        workflow = yaml.safe_load((ROOT/'.github/workflows/codeql.yml').read_text(encoding='utf-8'))
        self.assertNotIn('pull_request_target', workflow['on'])
        self.assertEqual({'workflow_call'},set(workflow['on']))
        caller = yaml.safe_load((ROOT/'.github/workflows/ci.yml').read_text(encoding='utf-8'))['jobs']['codeql']
        self.assertEqual('preflight',caller['needs'])
        self.assertEqual('./.github/workflows/codeql.yml',caller['uses'])
        self.assertEqual({'contents':'read','security-events':'write'},caller['permissions'])
        self.assertEqual({'contents':'read'},workflow['permissions'])
        job = workflow['jobs']['analyze']
        self.assertEqual({'contents':'read','security-events':'write'},job['permissions'])
        languages = {row['language']:row['build-mode'] for row in job['strategy']['matrix']['include']}
        self.assertEqual({'actions','csharp','java-kotlin','javascript-typescript','python','rust'},set(languages))
        self.assertEqual('manual',languages['java-kotlin'])
        steps = job['steps']
        init = next(i for i,s in enumerate(steps) if s.get('uses','').startswith('github/codeql-action/init@'))
        analyze = next(i for i,s in enumerate(steps) if s.get('uses','').startswith('github/codeql-action/analyze@'))
        build = next(i for i,s in enumerate(steps) if 'compileJava' in s.get('run',''))
        self.assertLess(init,build)
        self.assertLess(build,analyze)
        self.assertEqual('security-extended',steps[init]['with']['queries'])
        console = next(i for i,s in enumerate(steps) if 'node tools/ui/build.mjs' in s.get('run',''))
        self.assertLess(console,init)
        command = steps[build]['run']
        for option in ('./gradlew','--no-configuration-cache','--no-build-cache','--rerun-tasks',
                       '-PprebuiltAdminUi=true','publishJavaSdkLocally','examples/java-tools','examples/mocked-tools','bot/tools'):
            self.assertIn(option,command)
        self.assertEqual('false',str(steps[0]['with']['persist-credentials']).lower())
