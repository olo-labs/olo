# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Exercise the example smoke runner with stub build tools and isolated jars."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
BASH = 'C:/Program Files/Git/bin/bash.exe' if os.name == 'nt' else shutil.which('bash')


@unittest.skipUnless(BASH and Path(BASH).is_file(), 'requires Bash')
class JavaExampleDiscoveryTests(unittest.TestCase):
    def run_discovery(self, *, fixture=True, valid=True, diagnostic='CONFIGURATION: global AllowedJobNames is required;'):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            script = root/'examples/run-java-examples.sh'
            script.parent.mkdir(parents=True)
            shutil.copyfile(ROOT/'examples/run-java-examples.sh', script)
            binaries = root/'bin'
            binaries.mkdir()

            def executable(path, body):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('#!/bin/bash\nset -eu\n'+body+'\n', encoding='utf-8', newline='\n')
                path.chmod(0o755)

            for name in ('python3', 'cargo'):
                executable(binaries/name, 'exit 0')
            executable(root/'gradlew', 'exit 0')
            executable(root/'target/debug/toolgate', 'exit 0')
            executable(binaries/'jar', '''
if [ "$3" = toolgate-package.json ]; then
  printf '%s' '{"tools":[{"name":"fixture"}]}' > toolgate-package.json
fi
''' + "\nprintf '%s\\n' '"+diagnostic+"' > diagnostic.txt")
            executable(binaries/'java', '''
read -r request
[[ "$request" == *'"method":"tools/list"'* ]]
[ -z "${TOOLGATE_GLOBAL_ALLOWEDJOBNAMES:-}" ]
case "$PWD" in
  */plain) printf '%s' '{"tools":[{"name":"fixture"}]}'; exit 0 ;;
esac
if [ "${TOOLGATE_MODE:-}" = development ] && [ -f "${TOOLGATE_DEV_JSON:-}" ]; then
  read -r fixture < "$TOOLGATE_DEV_JSON"
  if [ "$fixture" = valid ]; then
    printf '%s' '{"tools":[{"name":"fixture"}]}'
    exit 0
  fi
  printf '%s' 'CONFIGURATION: invalid fixture' >&2
else
  read -r diagnostic < diagnostic.txt
  printf '%s' "$diagnostic" >&2
fi
exit 1
''')
            for directory, name in (('examples/java-tools', 'configured'),
                                    ('examples/mocked-tools', 'plain'), ('bot/tools', 'plain')):
                package = root/directory/name
                (package/'build/toolgate').mkdir(parents=True)
                (package/'build.gradle.kts').touch()
                (package/f'build/toolgate/{name}.olotool').touch()
                if name == 'configured' and fixture:
                    (package/'toolgate.dev.example.json').write_text('valid\n' if valid else 'invalid\n', newline='\n')
            environment = dict(os.environ, PATH=str(binaries)+os.pathsep+os.environ['PATH'],
                               TOOLGATE_GLOBAL_ALLOWEDJOBNAMES='must-not-inherit')
            environment.pop('CARGO_TARGET_DIR', None)
            return subprocess.run([BASH, script.as_posix()], cwd=root, env=environment,
                                  capture_output=True, text=True, encoding='utf-8')

    def test_required_globals_and_identity_use_the_checked_in_fixture(self):
        for diagnostic in ('CONFIGURATION: global AllowedJobNames is required;',
                           'CONFIGURATION: global NamedQueries is required;', 'needs a verified identity'):
            with self.subTest(diagnostic=diagnostic):
                result = self.run_discovery(diagnostic=diagnostic)
                self.assertEqual(0, result.returncode, result.stdout+result.stderr)
                self.assertIn('examples: passed (3 packages)', result.stdout)

    def test_missing_or_invalid_fixtures_and_other_startup_failures_still_fail(self):
        for options in ({'fixture': False}, {'valid': False}, {'diagnostic': 'CONFIGURATION: invalid value'}):
            with self.subTest(options=options):
                result = self.run_discovery(**options)
                self.assertNotEqual(0, result.returncode)
                self.assertIn('configured did not list its tools', result.stdout)
