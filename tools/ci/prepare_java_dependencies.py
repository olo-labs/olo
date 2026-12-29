# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Prepare declared Java classpaths in one producer; never execute test tasks."""
import json
import os
from pathlib import Path

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.ci import gradle_build


def build_roots():
    roots = {ROOT, ROOT/'examples/java-tools', ROOT/'examples/mocked-tools', ROOT/'bot/tools'}
    inventory = json.loads((ROOT/'core-mcp/core-packages.build.json').read_text(encoding='utf-8'))
    if inventory.get('schemaVersion') != 1:
        raise ValueError('Unsupported core package inventory')
    for package in inventory['packages']:
        if package['sdk'] != 'java-gradle': continue
        project = (ROOT/'core-mcp'/package['project']).resolve()
        if not project.is_relative_to(ROOT/'core-mcp'):
            raise ValueError('Core build root escapes its inventory')
        roots.add(project)
    return [ROOT]+sorted(roots-{ROOT})


def prepare():
    wrapper = ROOT/('gradlew.bat' if os.name == 'nt' else 'gradlew')
    repository = ROOT/'build/sdk-repo'
    version = (ROOT/'VERSION').read_text(encoding='utf-8').strip()
    for project in build_roots():
        relative = project.relative_to(ROOT).as_posix()
        command = [str(wrapper), '--no-daemon', '--no-configuration-cache', '--console=plain',
                   '-p', str(project), '-PprebuiltAdminUi=true',
                   '-PtoolgateSdkRepo='+str(repository), '-PtoolgateSdkRepository='+repository.as_uri(),
                   '-PtoolgateSdkVersion='+version, '-I', str(ROOT/'tools/ci/prepare_java_dependencies.init.gradle')]
        if project != ROOT:
            command += ['-I', str(ROOT/'tools/ci/sdk-isolation.init.gradle')]
        command += [':toolgatePrepareJavaDependencies']
        gradle_build.build(command, ROOT/'build/trigger-package-sdk/application-dependencies'/relative.replace('/', '-'),
                           cwd=ROOT, env=dict(os.environ, TOOLGATE_TEST_PROVIDER_MODE='mock'))


if __name__ == '__main__':
    prepare()
