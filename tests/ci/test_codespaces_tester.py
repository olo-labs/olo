# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Browser handoff must not open an unready instance or disclose credentials."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SHELL = shutil.which('sh')
if os.name == 'nt' and Path('C:/Program Files/Git/bin/bash.exe').is_file():
    SHELL = 'C:/Program Files/Git/bin/bash.exe'

DOCKER = '''#!/bin/sh
printf '%s\\n' "$*" >> "$OLO_TEST_CALLS"
[ "$OLO_TEST_STATE" != inspect-failed ] || exit 1
case "$3" in
    *State.Running*) [ "$OLO_TEST_STATE" != stopped ] && echo true || echo false ;;
    *State.Health*) [ "$OLO_TEST_STATE" != starting ] && echo healthy || echo starting ;;
    *) exit 2 ;;
esac
'''
BROWSER = '''#!/bin/sh
printf '%s\\n' "$*" >> "$OLO_TEST_BROWSER"
[ "$OLO_TEST_STATE" != browser-blocked ]
'''


@unittest.skipUnless(SHELL, 'POSIX shell is not installed')
class CodespacesTesterTests(unittest.TestCase):
    def handoff(self, state='healthy', codespaces=True, browser=True):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for name, contents in [('docker', DOCKER), ('browser', BROWSER)]:
                path = folder / name
                path.write_text(contents, encoding='utf-8', newline='\n')
                path.chmod(0o755)
            environment = dict(os.environ, OLO_TEST_STATE=state)
            environment.pop('CODESPACE_NAME', None)
            environment.pop('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN', None)
            if codespaces:
                environment.update(CODESPACE_NAME='test-instance',
                                   GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN='app.github.dev')
            # Git Bash needs POSIX paths for shell mock commands on Windows.
            wrapper = '''
folder=$1
script=$2
if command -v cygpath >/dev/null 2>&1; then
    folder=$(cygpath -u "$folder")
    script=$(cygpath -u "$script")
fi
export PATH="$folder:$PATH"
export OLO_TEST_CALLS="$folder/calls"
export OLO_TEST_BROWSER="$folder/opened"
export BROWSER="$folder/browser"
[ "$3" = yes ] || export BROWSER=''
exec sh "$script"
'''
            result = subprocess.run(
                [SHELL, '-c', wrapper, 'handoff', str(folder),
                 str(ROOT / '.devcontainer/tester/open-console.sh'), 'yes' if browser else 'no'],
                env=environment, capture_output=True, text=True, timeout=15)
            opened = (folder / 'opened').read_text() if (folder / 'opened').exists() else ''
            calls = (folder / 'calls').read_text()
            self.assertNotIn('exec ', calls, 'handoff must not read the bootstrap password')
            self.assertNotIn('run ', calls)
            self.assertNotIn('rm ', calls)
            return result, opened

    def test_healthy_codespace_opens_exact_private_forwarding_url(self):
        result, opened = self.handoff()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual('https://test-instance-8080.app.github.dev/console/\n', opened)
        self.assertIn('https://github.com/codespaces', result.stdout)

    def test_unready_or_unavailable_container_never_opens_browser(self):
        for state in ('stopped', 'starting', 'inspect-failed'):
            with self.subTest(state=state):
                result, opened = self.handoff(state)
                self.assertNotEqual(0, result.returncode)
                self.assertEqual('', opened)
                self.assertNotIn('Open OLO:', result.stdout)

    def test_blocked_or_missing_browser_keeps_a_manual_console_link(self):
        for state, browser in [('browser-blocked', True), ('healthy', False)]:
            with self.subTest(state=state):
                result, _ = self.handoff(state, browser=browser)
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertIn('https://test-instance-8080.app.github.dev/console/', result.stdout)

    def test_local_devcontainer_uses_local_console(self):
        result, opened = self.handoff(codespaces=False)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual('http://127.0.0.1:8080/console/\n', opened)


class CodespacesTesterConfigurationTests(unittest.TestCase):
    def test_tester_lifecycle_reuses_standalone_launcher_and_forwards_only_console(self):
        config = json.loads((ROOT / '.devcontainer/tester/devcontainer.json').read_text())
        self.assertEqual(
            'sh tools/testing/start-olo-tester.sh --http-port 8080 --https-port 8443 --no-browser',
            config['postStartCommand'])
        self.assertEqual('postStartCommand', config['waitFor'])
        self.assertEqual('sh .devcontainer/tester/open-console.sh', config['postAttachCommand'])
        self.assertEqual([8080], config['forwardPorts'])
        self.assertNotIn('build', config)


if __name__ == '__main__':
    unittest.main()
