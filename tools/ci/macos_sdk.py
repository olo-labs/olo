# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Prepare SDK sources as the controller; execute them under a separate macOS UID.

Only preparation receives a repository token. Source build hooks and tests get
an explicit environment, a private home and no Actions/cache bearer credentials.
"""
import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

try:
    from tools.ci.macos_child import api, extract_artifact, pages, repository, validate_request
except ModuleNotFoundError:
    from macos_child import api, extract_artifact, pages, repository, validate_request


def worker_environment(directory, request):
    return dict(HOME=str(directory/'home'), TMPDIR=str(directory/'tmp'),
                PATH='/usr/bin:/bin:/usr/sbin:/sbin', LANG='en_US.UTF-8',
                PIP_NO_CACHE_DIR='1', PYTHONNOUSERSITE='1',
                GITHUB_RUN_NUMBER=request['version_build'],
                GITHUB_REF_NAME=request['ref'].split('/', 2)[2],
                GITHUB_REF_TYPE='tag' if request['ref'].startswith('refs/tags/') else 'branch')


def worker_commands(python, directory, request):
    selected = str(directory/'venv/bin/python')
    return [
        [python, '-m', 'venv', str(directory/'venv')],
        [selected, '-m', 'pip', 'install', '-r', 'tools/release/notes-requirements.txt'],
        [selected, 'tools/release/config.py', '--build', request['version_build']],
        [selected, '-m', 'pip', 'install', '-e', 'tool-sdk/python-sdk[identity,build]'],
        [selected, '-m', 'unittest', 'discover', '-s', 'tool-sdk/python-sdk/tests', '-v'],
        [selected, '-m', 'pip', 'wheel', '--no-deps', '--wheel-dir', 'build/python-dist', 'tool-sdk/python-sdk'],
    ]


def checkout(directory, request, repo, token):
    source = directory/'source'
    source.mkdir()
    # The token is an environment-only Git override, never a URL, process
    # argument, persisted credential, source file or worker environment entry.
    authorization = base64.b64encode(('x-access-token:'+token).encode()).decode()
    environment = dict(PATH=os.environ['PATH'], HOME=str(directory/'controller-home'),
                       GIT_TERMINAL_PROMPT='0', GIT_CONFIG_COUNT='1',
                       GIT_CONFIG_KEY_0='http.https://github.com/.extraheader',
                       GIT_CONFIG_VALUE_0='AUTHORIZATION: basic '+authorization)
    Path(environment['HOME']).mkdir()
    for args in (
            ['init', '--template='],
            ['remote', 'add', 'origin', 'https://github.com/'+repo+'.git'],
            ['fetch', '--depth=1', '--no-tags', 'origin', request['source_sha']],
            ['checkout', '--detach', 'FETCH_HEAD']):
        subprocess.run(['git', '-c', 'core.hooksPath=/dev/null', '-c', 'credential.helper=', *args],
                       cwd=source, env=environment, check=True, capture_output=True)
    selected = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=source, text=True).strip()
    if selected != request['source_sha']:
        raise ValueError('SDK checkout differs from the validated source')
    if request['development_source']:
        artifacts = pages(f'repos/{repo}/actions/runs/{request["parent_id"]}/artifacts', 'artifacts')
        matches = [item for item in artifacts if item.get('name') == 'manual-development-source'
                   and not item.get('expired')]
        if len(matches) != 1 or type(matches[0].get('id')) is not int:
            raise ValueError('Missing or ambiguous bound development overlay')
        overlay = directory/'overlay'
        extract_artifact(api(f'repos/{repo}/actions/artifacts/{matches[0]["id"]}/zip', binary=True), overlay)
        # Overlay paths must never follow a symlink supplied by the checkout.
        if any(path.is_symlink() for path in source.rglob('*')):
            raise ValueError('SDK overlay checkout must contain only regular files/directories')
        shutil.copytree(overlay, source, dirs_exist_ok=True)
    return source


def stop_worker(sudo, uid):
    # Killing processes alone does not remove launchd's per-user services,
    # which can start again on demand. Tear down only this private UID's
    # domain first. It may not exist; process absence below is authoritative.
    domain = subprocess.run(sudo+['launchctl', 'bootout', 'user/'+str(uid)],
                            capture_output=True, timeout=10)
    if domain.returncode:
        print('SDK user-domain bootout status: '+str(domain.returncode), file=sys.stderr)
    stopped = subprocess.run(sudo+['pkill', '-KILL', '-u', str(uid)])
    if stopped.returncode not in (0, 1):
        raise RuntimeError('SDK worker process cleanup failed')
    deadline = time.monotonic()+5
    while True:
        remaining = subprocess.run(sudo+['pgrep', '-u', str(uid)], capture_output=True)
        if remaining.returncode == 1:
            return
        if remaining.returncode != 0 or time.monotonic() >= deadline:
            # Names/states only, never process arguments or environments. Keep
            # unknown cleanup denied, but retain evidence for hosted failures.
            try:
                processes = subprocess.run(sudo+['ps', '-U', str(uid), '-o',
                                                 'pid=,ppid=,uid=,stat=,comm='],
                                           capture_output=True, text=True, timeout=5)
                print('SDK cleanup processes: '+json.dumps(processes.stdout[:4096]), file=sys.stderr)
            except (OSError, subprocess.SubprocessError):
                print('SDK cleanup process diagnostics unavailable', file=sys.stderr)
            raise RuntimeError('SDK worker process cleanup unconfirmed; account retained')
        time.sleep(.05)


def main():
    if sys.platform != 'darwin' or os.geteuid() == 0:
        raise SystemExit('Run as the hosted macOS controller account')
    request = validate_request(json.loads(os.environ['MACOS_REQUEST']))
    if request['kind'] != 'sdk':
        raise ValueError('SDK request required')
    directory = Path(tempfile.mkdtemp(prefix='olo-sdk-', dir='/private/tmp'))
    source = checkout(directory, request, repository(), os.environ['GH_TOKEN'])
    for name in ('home', 'tmp'):
        (directory/name).mkdir(mode=0o700)
    account = '_olo_sdk_'+uuid.uuid4().hex[:12]
    records = subprocess.check_output(['dscl', '.', '-list', '/Users', 'UniqueID'], text=True)
    used = {int(line.split()[-1]) for line in records.splitlines()}
    groups = subprocess.check_output(['dscl', '.', '-list', '/Groups', 'PrimaryGroupID'], text=True)
    used.update(int(line.split()[-1]) for line in groups.splitlines())
    uid = next(value for value in range(60000, 65000) if value not in used)
    sudo = ['sudo', '-n']
    subprocess.run(sudo+['dscl', '.', '-create', '/Groups/'+account, 'PrimaryGroupID', str(uid)], check=True)
    created_account = False
    try:
        subprocess.run(sudo+['dscl', '.', '-create', '/Users/'+account], check=True)
        created_account = True
        for key, value in dict(UniqueID=str(uid), PrimaryGroupID=str(uid),
                              UserShell='/usr/bin/false', Password='*', IsHidden='1',
                              NFSHomeDirectory=str(directory/'home')).items():
            subprocess.run(sudo+['dscl', '.', '-create', '/Users/'+account, key, value], check=True)
        # Source symlinks must never redirect a privileged ownership change.
        subprocess.run(sudo+['chown', '-h', '-R', '-P', str(uid)+':'+str(uid), str(directory)], check=True)
        environment = worker_environment(directory, request)
        for command in worker_commands(sys.executable, directory, request):
            # Enter the private tree only after sudo changes identity. Popen's
            # cwd runs as the controller, which cannot traverse the worker's
            # mode-0700 directory after ownership is transferred.
            subprocess.run(sudo+['-H', '-u', account, '/usr/bin/env', '-i',
                                *(key+'='+value for key, value in environment.items()),
                                '/bin/sh', '-c', 'cd "$1" && shift && exec "$@"',
                                'olo-sdk', str(source), *command], cwd='/', check=True)
    finally:
        # Never recursively delete a source-controlled tree as root. The hosted
        # runner disposes of it. Kill remaining worker processes before UID reuse.
        if created_account:
            stop_worker(sudo, uid)
            subprocess.run(sudo+['dscl', '.', '-delete', '/Users/'+account], check=True)
        subprocess.run(sudo+['dscl', '.', '-delete', '/Groups/'+account], check=True)


if __name__ == '__main__':
    main()
