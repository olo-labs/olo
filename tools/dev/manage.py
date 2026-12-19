# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""One-command, source-built contributor installation using the shared stack."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
INSTALLATION = ROOT / '.dev/contributor'
PROJECT = 'toolgate-contributor'
CONSOLE = 'http://127.0.0.1:8080/console/'


def environment():
    return dict(os.environ, OLO_STACK_HOME=str(INSTALLATION), OLO_STACK_PROJECT=PROJECT,
                OLO_STACK_IMAGE_MODE='source', OLO_STACK_HTTP_PORT='8080',
                OLO_STACK_TLS_PORT='8443', OLO_STACK_REGISTRY_PORT='18552')


def run(command):
    return subprocess.run(command, cwd=ROOT, env=environment(), check=True)


def stack(operation):
    return run([sys.executable, str(ROOT / 'debug/profiled/stack.py'), operation])


def composition():
    path = INSTALLATION / 'state/compose.json'
    if not path.is_file():
        raise ValueError('No contributor installation exists. Run make dev first.')
    document = json.loads(path.read_text(encoding='utf-8'))
    if set(document.get('services', {})) != {'quickstart', 'device', 'langgraph'}:
        raise ValueError('Unsupported contributor composition; existing state preserved.')
    return path, document


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('start', 'stop', 'status', 'logs', 'password', 'check'))
    args = parser.parse_args(argv)
    if args.operation == 'start':
        print('Building and starting ToolGate from this checkout. First startup downloads and compiles dependencies.', flush=True)
        stack('start')
        path, _ = composition()
        run(['docker', 'compose', '-p', PROJECT, '-f', str(path), 'up', '-d',
             '--pull', 'never', '--wait', '--wait-timeout', '180'])
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(CONSOLE, timeout=15) as response:
            if response.status != 200:
                raise ValueError('Console is not ready; inspect make dev-logs.')
        print('\nToolGate is ready: ' + CONSOLE + '\nUsername: admin\n'
              'Show your local password: make dev-password\n'
              'After source changes: make dev\nStop and retain data: make stop', flush=True)
        return
    if args.operation == 'stop' and not (INSTALLATION / 'state/compose.json').exists():
        print('The contributor stack has not been started.')
        return
    path, document = composition()
    if args.operation == 'stop':
        stack('stop')
    elif args.operation == 'password':
        password = INSTALLATION / 'credentials/admin/password.txt'
        if not password.is_file():
            raise ValueError('Admin credentials are not available. Inspect make dev-logs; do not reset existing state.')
        print(password.read_text(encoding='utf-8-sig').rstrip('\r\n'))
    elif args.operation == 'check':
        run(['node', str(ROOT / 'tools/dev/browser-check.mjs')])
        # A disposable installation: never seed grants, tools or sample effects in the contributor store.
        run([sys.executable, str(ROOT / 'tools/quickstart/check.py'), '--image',
             document['services']['quickstart']['image'], '--hello-world-only', '--no-browser'])
    else:
        command = ['docker', 'compose', '-p', PROJECT, '-f', str(path)]
        run(command + (['ps'] if args.operation == 'status' else ['logs', '--follow', '--tail', '100']))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print('Contributor setup failed: ' + str(error) + '\nInspect make dev-status and make dev-logs. '
              'Existing state is retained; no automatic reset or effect replay was attempted.', file=sys.stderr)
        raise SystemExit(1)
