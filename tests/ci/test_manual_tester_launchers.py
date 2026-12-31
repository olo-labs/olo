# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Exercise standalone tester launchers without starting real containers."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
POWERSHELL = shutil.which('powershell') or shutil.which('pwsh')
SHELL = shutil.which('sh')
GIT_BASH = Path('C:/Program Files/Git/bin/bash.exe')
if os.name == 'nt' and GIT_BASH.is_file():
    SHELL = str(GIT_BASH)

PS_MOCK = r'''
function docker {
    Add-Content -LiteralPath $env:OLO_TEST_LOG -Value ($args -join ' ')
    $global:LASTEXITCODE = 0
    if ($env:OLO_TEST_MODE -eq 'docker-fails') { $global:LASTEXITCODE = 1; return }
    switch ($args[0]) {
        'info' { if ($env:OLO_TEST_MODE -eq 'windows-engine') { 'windows' } else { 'linux' } }
        'container' { if ($env:OLO_TEST_MODE -in @('reuse', 'mismatch')) { 'olo-tester' } }
        'run' { 'container-id' }
        'start' { 'olo-tester' }
        'inspect' {
            $json = Get-Content -Raw -LiteralPath $env:OLO_TEST_RECORD | ConvertFrom-Json
            if (Select-String -Path $env:OLO_TEST_LOG -Pattern '^start ') {
                $json.State.Running = $true
            }
            $json | ConvertTo-Json -Depth 8
        }
        default { throw 'Unexpected Docker command' }
    }
}
try { & $env:OLO_TEST_SCRIPT -NoBrowser -StartupTimeoutSeconds 1 }
catch { [Console]::Error.WriteLine($_.Exception.Message); exit 1 }
'''

SH_MOCK = r'''#!/bin/sh
printf '%s\n' "$*" >> "$OLO_TEST_LOG"
[ "$OLO_TEST_MODE" != docker-fails ] || exit 1
case "$1" in
    info) if [ "$OLO_TEST_MODE" = windows-engine ]; then echo windows; else echo linux; fi ;;
    container) case "$OLO_TEST_MODE" in reuse|mismatch) echo olo-tester ;; esac ;;
    run) echo container-id ;;
    start) echo olo-tester ;;
    inspect)
        case "$3" in
            *io.ololabs.manual-testing*) if [ "$OLO_TEST_MODE" = mismatch ]; then echo false; else echo true; fi ;;
            *Config.Image*) echo ololab/olo-toolgate-quickstart:dev ;;
            *Mounts*) echo volume:olo-tester-data ;;
            *8080/tcp*) echo 127.0.0.1:18090 ;;
            *8443/tcp*) echo 127.0.0.1:18450 ;;
            *State.Running*) if [ "$OLO_TEST_MODE" = reuse ] && ! grep '^start ' "$OLO_TEST_LOG" >/dev/null; then echo false; else echo true; fi ;;
            *State.Health*) if [ "$OLO_TEST_MODE" = unhealthy ]; then echo unhealthy; elif [ "$OLO_TEST_MODE" = timeout ]; then echo starting; else echo healthy; fi ;;
            *) exit 2 ;;
        esac ;;
    *) exit 2 ;;
esac
'''


class ManualTesterLauncherTests(unittest.TestCase):
    def run_launcher(self, platform, mode):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            log = folder / 'calls'
            record = {
                'Config': {'Image': 'ololab/olo-toolgate-quickstart:dev',
                           'Labels': {'io.ololabs.manual-testing': 'false' if mode == 'mismatch' else 'true'}},
                'Mounts': [{'Type': 'volume', 'Name': 'olo-tester-data', 'Destination': '/data'}],
                'HostConfig': {'PortBindings': {
                    '8080/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '18090'}],
                    '8443/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '18450'}]}},
                'State': {'Running': mode != 'reuse', 'Health': {
                    'Status': 'unhealthy' if mode == 'unhealthy' else 'starting' if mode == 'timeout' else 'healthy'}}}
            record_path = folder / 'record.json'
            record_path.write_text(json.dumps([record]), encoding='utf-8')
            env = dict(os.environ, OLO_TEST_MODE=mode, OLO_TEST_LOG=str(log),
                       OLO_TEST_RECORD=str(record_path),
                       OLO_TEST_SCRIPT=str(ROOT / 'tools/testing/start-olo-tester.ps1'))
            if platform == 'powershell':
                wrapper = folder / 'test.ps1'
                wrapper.write_text(PS_MOCK, encoding='utf-8')
                command = [POWERSHELL, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(wrapper)]
            else:
                (folder / 'bin').mkdir()
                mock = folder / 'bin/docker'
                mock.write_text(SH_MOCK, encoding='utf-8', newline='\n')
                mock.chmod(0o755)
                script = ROOT / 'tools/testing/start-olo-tester.sh'
                if os.name == 'nt':
                    wrapper = 'export PATH="$(cygpath -u "$1")/bin:$PATH"; export OLO_TEST_LOG="$(cygpath -u "$1")/calls"; exec sh "$(cygpath -u "$2")" --no-browser --timeout 1'
                else:
                    wrapper = 'export PATH="$1/bin:$PATH"; exec sh "$2" --no-browser --timeout 1'
                command = [SHELL, '-c', wrapper, 'launcher-test', str(folder), str(script)]
            result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=20)
            return result, log.read_text() if log.exists() else ''

    def check_platform(self, platform):
        for mode in ('new', 'reuse', 'mismatch', 'unhealthy', 'timeout', 'windows-engine', 'docker-fails'):
            with self.subTest(platform=platform, mode=mode):
                result, calls = self.run_launcher(platform, mode)
                self.assertNotIn('rm ', calls)
                self.assertNotIn('volume ', calls)
                self.assertNotIn('exec ', calls, 'launchers must not read credentials automatically')
                if mode in ('new', 'reuse'):
                    self.assertEqual(0, result.returncode, result.stderr)
                    self.assertIn('Console ready:', result.stdout)
                else:
                    self.assertNotEqual(0, result.returncode, result.stdout)
                    self.assertNotIn('Console ready:', result.stdout)
                if mode == 'new':
                    for value in ('--read-only', '--cap-drop ALL', 'no-new-privileges:true',
                                  '127.0.0.1:18090:8080', 'olo-tester-data:/data'):
                        self.assertIn(value, calls)
                if mode == 'reuse':
                    self.assertIn('start olo-tester', calls)
                    self.assertNotIn('run ', calls)
                if mode in ('mismatch', 'windows-engine', 'docker-fails'):
                    self.assertNotIn('run ', calls)
                    self.assertNotIn('start ', calls)

    @unittest.skipUnless(POWERSHELL, 'PowerShell is not installed')
    def test_powershell_lifecycle_and_failures(self):
        self.check_platform('powershell')

    @unittest.skipUnless(SHELL, 'POSIX shell is not installed')
    def test_shell_lifecycle_and_failures(self):
        self.check_platform('shell')


if __name__ == '__main__':
    unittest.main()
