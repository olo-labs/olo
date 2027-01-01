# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Bind isolated macOS execution and imported artifacts to one parent attempt."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import time
import uuid
import zipfile
import io

try:
    from tools.ci.macos_capacity import classify
except ModuleNotFoundError:
    from macos_capacity import classify


WORKFLOW = '.github/workflows/macos-worker.yml'
WARNING_STEP = 'macOS unavailable - qualification incomplete'
RUNNERS = {'x86_64-apple-darwin': 'macos-15-intel', 'aarch64-apple-darwin': 'macos-15'}
FIELDS = {'request_id', 'parent_id', 'parent_attempt', 'controller_sha', 'source_sha',
          'ref', 'kind', 'runner', 'target', 'build_number', 'development_source',
          'run_tests', 'shared_checks', 'version_build'}
OUTPUT = Path('build/ci/macos-child')


class GitHubAPIError(ValueError):
    def __init__(self, path, status=None):
        self.status = status
        super().__init__(f'GitHub API request failed (HTTP {status or "unknown"}): {path}')


def api(path, *, method='GET', data=None, binary=False):
    command = ['gh', 'api', '--method', method, path]
    if binary:
        # ZIP bytes are captured and validated, never rendered to a terminal.
        command += ['--allow-escape-sequences']
    if data is not None:
        command += ['--input', '-']
    result = subprocess.run(command, input=None if data is None else json.dumps(data).encode(),
                            capture_output=True, timeout=90)
    if result.returncode:
        match = re.search(rb'HTTP (\d{3})', result.stderr)
        raise GitHubAPIError(path, int(match[1]) if match else None)
    return result.stdout if binary else (json.loads(result.stdout) if result.stdout else None)


def repository():
    value = os.environ['GITHUB_REPOSITORY']
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', value):
        raise ValueError('Invalid repository')
    return value


def pages(path, key=None):
    items = []
    for page in range(1, 101):
        value = api(path+('&' if '?' in path else '?')+f'per_page=100&page={page}')
        batch = value if key is None else value[key]
        if not isinstance(batch, list):
            raise ValueError('Invalid GitHub pagination response')
        items.extend(batch)
        if len(batch) < 100:
            return items
    raise ValueError('GitHub response exceeds the bounded page count')


def validate_request(request):
    if not isinstance(request, dict) or set(request) != FIELDS:
        raise ValueError('Invalid macOS request fields')
    for name in ('parent_id', 'parent_attempt', 'version_build'):
        if not isinstance(request[name], str) or not re.fullmatch(r'[1-9][0-9]*', request[name]):
            raise ValueError('Invalid macOS request identity')
    if not isinstance(request['build_number'], str) or not re.fullmatch(r'(?:[1-9][0-9]*)?', request['build_number']):
        raise ValueError('Invalid product build number')
    for name in ('source_sha', 'controller_sha'):
        if not isinstance(request[name], str) or not re.fullmatch('[0-9a-f]{40}', request[name]):
            raise ValueError('Invalid source/controller commit')
    if not re.fullmatch('[0-9a-f]{32}', request['request_id']):
        raise ValueError('Invalid request correlation')
    if not re.fullmatch(r'refs/(heads|tags)/[^\x00-\x20\x7f]+', request['ref']):
        raise ValueError('Invalid controller ref')
    for name in ('development_source', 'run_tests', 'shared_checks'):
        if type(request[name]) is not bool:
            raise ValueError('Invalid request boolean')
    if request['kind'] == 'sdk':
        if request['runner'] != 'macos-latest' or request['target'] != '' or not request['run_tests']:
            raise ValueError('Invalid SDK runner request')
    elif request['kind'] != 'native' or RUNNERS.get(request['target']) != request['runner']:
        raise ValueError('Invalid native runner request')
    return request


def output(name, value):
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as stream:
        stream.write(name+'='+str(value)+'\n')


def write_receipt(request, **state):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    receipt = dict(schemaVersion=1, request=request, **state)
    (OUTPUT/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    return receipt


def dispatch_ref(request):
    return f'refs/tags/ci-macos/{request["parent_id"]}/{request["parent_attempt"]}/{request["request_id"]}'


def pin_controller(repo, request):
    """Create once, confirm by reading; never update or replay an uncertain write."""
    ref = dispatch_ref(request)
    try:
        api(f'repos/{repo}/git/refs', method='POST', data=dict(ref=ref, sha=request['controller_sha']))
    except GitHubAPIError as error:
        if error.status is not None and 400 <= error.status < 500:
            raise ValueError('Controller tag creation rejected; no child was dispatched') from error
        # A read can confirm an uncertain creation; another write cannot.
    except (ValueError, subprocess.TimeoutExpired):
        pass
    observed = api(f'repos/{repo}/git/ref/{ref.removeprefix("refs/")}')
    if (not isinstance(observed, dict) or observed.get('ref') != ref
            or observed.get('object', {}).get('type') != 'commit'
            or observed.get('object', {}).get('sha') != request['controller_sha']):
        raise ValueError('Controller tag was not confirmed at the exact commit; no child was dispatched')


def verify_child(run, request, repo):
    if (run.get('path') != WORKFLOW or run.get('event') != 'workflow_dispatch'
            or run.get('head_sha') != request['controller_sha']
            or run.get('head_branch') != dispatch_ref(request).split('/', 2)[2]
            or run.get('display_title') != 'macos-'+request['request_id']
            or run.get('run_attempt') != 1
            or run.get('repository', {}).get('full_name') != repo):
        raise ValueError('Child workflow identity does not match the parent request')


def child_result(run, jobs, annotations):
    if run.get('status') != 'completed' or not jobs:
        raise ValueError('Child execution is incomplete')
    # A skipped conditional SDK job still carries its resolved macOS label in
    # GitHub's API, even in a native child. It is not a second execution slot.
    mac = [job for job in jobs if job.get('conclusion') != 'skipped'
           and any(str(label).lower().startswith('macos-') for label in job.get('labels', []))]
    if len(mac) != 1:
        raise ValueError('Expected exactly one macOS execution job')
    results = [classify(job, annotations(job)) for job in jobs]
    if 'failure' in results:
        raise ValueError('macOS child execution failed or was cancelled after assignment')
    if 'unavailable' in results:
        # GitHub may mark the workflow failed even though its only unsuccessful
        # job was cancelled before acquisition. The complete job evidence above,
        # rather than that aggregate label, decides whether capacity is excused.
        if results.count('unavailable') != 1 or run.get('conclusion') not in ('cancelled', 'failure'):
            raise ValueError('Ambiguous capacity cancellation')
        return False
    if run.get('conclusion') != 'success' or classify(mac[0], []) != 'success':
        raise ValueError('macOS child did not succeed')
    if (type(mac[0].get('runner_id')) is not int or mac[0]['runner_id'] <= 0
            or not isinstance(mac[0].get('steps'), list) or not mac[0]['steps']):
        raise ValueError('Successful macOS execution has no runner/step evidence')
    return True


def extract_artifact(raw, destination):
    """Import only regular files into a new, isolated directory, never the source."""
    if len(raw) > 256*1024*1024:
        raise ValueError('Oversized artifact archive')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        if len(members) > 10000 or sum(item.file_size for item in members) > 512*1024*1024:
            raise ValueError('Oversized artifact contents')
        seen = set()
        for item in members:
            path = PurePosixPath(item.filename)
            if (path.is_absolute() or '..' in path.parts or ':' in item.filename
                    or '\\' in item.orig_filename or item.filename in seen
                    or stat.S_ISLNK(item.external_attr >> 16)):
                raise ValueError('Unsafe artifact member')
            seen.add(item.filename)
        destination.mkdir(parents=True, exist_ok=False)
        for item in members:
            path = destination/item.filename
            if item.is_dir():
                path.mkdir(parents=True, exist_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open('xb') as stream:
                    stream.write(archive.read(item))


def import_native(repo, run_id, request):
    wanted = {'endpoint-client-'+request['target']}
    if request['run_tests']:
        wanted.add('native-qualification-'+request['target'])
    artifacts = pages(f'repos/{repo}/actions/runs/{run_id}/artifacts', 'artifacts')
    for name in sorted(wanted):
        matches = [item for item in artifacts if item.get('name') == name and not item.get('expired')]
        if len(matches) != 1 or type(matches[0].get('id')) is not int:
            raise ValueError('Missing or ambiguous child artifact: '+name)
        raw = api(f'repos/{repo}/actions/artifacts/{matches[0]["id"]}/zip', binary=True)
        extract_artifact(raw, OUTPUT/'artifacts'/name)


def run_child():
    repo = repository()
    request = validate_request(dict(
        request_id=uuid.uuid4().hex, parent_id=os.environ['GITHUB_RUN_ID'],
        parent_attempt=os.environ['GITHUB_RUN_ATTEMPT'],
        controller_sha=os.environ['MACOS_CONTROLLER_SHA'], source_sha=os.environ['MACOS_SOURCE_SHA'],
        ref=os.environ['MACOS_REF'], kind=os.environ['MACOS_KIND'],
        runner=os.environ['MACOS_RUNNER'], target=os.environ.get('MACOS_TARGET', ''),
        build_number=os.environ['MACOS_BUILD_NUMBER'],
        version_build=os.environ['MACOS_VERSION_BUILD'],
        development_source=os.environ['MACOS_DEVELOPMENT_SOURCE'] == 'true',
        run_tests=os.environ['MACOS_RUN_TESTS'] == 'true',
        shared_checks=os.environ['MACOS_SHARED_CHECKS'] == 'true'))
    write_receipt(request, state='pinning-controller')
    pin_controller(repo, request)
    write_receipt(request, state='dispatching')
    # Dispatch exactly once. An uncertain response never causes a replay.
    dispatch_error = None
    try:
        api(f'repos/{repo}/actions/workflows/macos-worker.yml/dispatches', method='POST',
            data=dict(ref=dispatch_ref(request), inputs=dict(request=json.dumps(request))))
    except GitHubAPIError as error:
        if error.status is not None and 400 <= error.status < 500:
            write_receipt(request, state='dispatch-rejected', http_status=error.status)
            if error.status == 404:
                raise ValueError('macos-worker.yml is not registered or accessible. Push the worker '
                                 'workflow to run its Linux-only registration job, or sync it into '
                                 'the default branch. This is not macOS runner unavailability.') from error
            raise ValueError(f'macOS child dispatch rejected with HTTP {error.status}; '
                             'check workflow/ref/input configuration and Actions token permissions. '
                             'No dispatch replay was attempted.') from error
        dispatch_error = error
    except (ValueError, subprocess.TimeoutExpired) as error:
        dispatch_error = error
    deadline = time.monotonic()+75*60
    run = None
    while time.monotonic() < deadline:
        if run is None:
            runs = pages(f'repos/{repo}/actions/workflows/macos-worker.yml/runs?event=workflow_dispatch',
                         'workflow_runs')
            matches = [item for item in runs if item.get('display_title') == 'macos-'+request['request_id']]
            if len(matches) > 1:
                raise ValueError('Ambiguous child dispatch; refusing to choose a run')
            if matches:
                run = matches[0]
            elif dispatch_error:
                raise ValueError('Child dispatch was not confirmed; no dispatch replay was attempted') from dispatch_error
        else:
            run = api(f'repos/{repo}/actions/runs/{run["id"]}')
        if run is not None:
            verify_child(run, request, repo)
            write_receipt(request, state='waiting', child_id=run['id'], child_attempt=1)
            if run.get('status') == 'completed':
                break
        time.sleep(20)
    else:
        raise ValueError('Child workflow observation timed out; availability is unknown')
    jobs = pages(f'repos/{repo}/actions/runs/{run["id"]}/attempts/1/jobs', 'jobs')
    def annotations(job):
        if job.get('steps') == [] and job.get('conclusion') == 'cancelled':
            return pages(f'repos/{repo}/check-runs/{job["id"]}/annotations')
        return []
    available = child_result(run, jobs, annotations)
    if available and request['kind'] == 'native':
        import_native(repo, run['id'], request)
        verify_child(api(f'repos/{repo}/actions/runs/{run["id"]}'), request, repo)
    write_receipt(request, state='success' if available else 'unavailable',
                  child_id=run['id'], child_attempt=1)
    output('available', str(available).lower())
    if not available:
        print('::warning::macOS hosted runner unavailable before execution. '
              'macOS qualification is incomplete; no macOS artifacts were substituted.')
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as stream:
            stream.write(f'\nmacOS {request["kind"]}: {"passed" if available else "unavailable; NOT QUALIFIED"}. '
                         f'[Child execution](https://github.com/{repo}/actions/runs/{run["id"]}).\n')


def validate_child():
    repo = repository()
    event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text(encoding='utf-8'))
    request = validate_request(json.loads(event['inputs']['request']))
    parent = api(f'repos/{repo}/actions/runs/{request["parent_id"]}')
    if (parent.get('head_sha') != request['controller_sha']
            or str(parent.get('run_attempt')) != request['parent_attempt']
            or parent.get('status') != 'in_progress'
            or parent.get('repository', {}).get('full_name') != repo
            or request['controller_sha'] != os.environ['GITHUB_SHA']
            or os.environ['GITHUB_REF'] != dispatch_ref(request)):
        raise ValueError('Child request does not match a live parent attempt and controller commit')
    # Manual development overlays are read only from this exact parent run.
    output('request', json.dumps(request, separators=(',', ':')))


def completeness(directory):
    found = {}
    for path in directory.glob('*/receipt.json'):
        receipt = json.loads(path.read_text(encoding='utf-8'))
        request = validate_request(receipt['request'])
        if (receipt.get('schemaVersion') != 1 or request['kind'] != 'native'
                or request['parent_id'] != os.environ['GITHUB_RUN_ID']
                or request['parent_attempt'] != os.environ['GITHUB_RUN_ATTEMPT']
                or request['source_sha'] != os.environ['MACOS_SOURCE_SHA']
                or request['controller_sha'] != os.environ['GITHUB_SHA']
                or type(receipt.get('child_id')) is not int or receipt['child_id'] <= 0
                or receipt.get('child_attempt') != 1
                or request['target'] in found or receipt.get('state') not in ('success', 'unavailable')):
            raise ValueError('Stale, foreign, incomplete or duplicated macOS receipt')
        found[request['target']] = receipt['state']
    if set(found) != set(RUNNERS):
        raise ValueError('Both macOS controller receipts are required')
    complete = all(value == 'success' for value in found.values())
    output('complete', str(complete).lower())
    output('unavailable_targets', ','.join(sorted(target for target, state in found.items() if state == 'unavailable')))
    if not complete:
        print('::warning::macOS capacity unavailable: only unavailable macOS targets are omitted; '
              'other client packaging and image qualification continue. Full release publication '
              'still requires macOS qualification.')
    return complete


def require_qualified(jobs):
    if any(step.get('name') == WARNING_STEP and step.get('conclusion') == 'success'
           for job in jobs for step in job.get('steps', [])):
        raise ValueError('macOS runner capacity was unavailable; release qualification is incomplete')


def cancel_child():
    path = OUTPUT/'receipt.json'
    if not path.is_file():
        return
    receipt = json.loads(path.read_text(encoding='utf-8'))
    request = validate_request(receipt['request'])
    if (request['parent_id'] != os.environ['GITHUB_RUN_ID']
            or request['parent_attempt'] != os.environ['GITHUB_RUN_ATTEMPT']):
        raise ValueError('Cannot cancel a child belonging to a different parent attempt')
    run_id = receipt.get('child_id')
    if type(run_id) is int and run_id > 0:
        repo = repository()
        run = api(f'repos/{repo}/actions/runs/{run_id}')
        verify_child(run, request, repo)
        if run.get('status') != 'completed':
            api(f'repos/{repo}/actions/runs/{run_id}/cancel', method='POST')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('run', 'validate', 'completeness', 'cancel'))
    parser.add_argument('--directory', type=Path)
    args = parser.parse_args()
    if args.command == 'run':
        run_child()
    elif args.command == 'validate':
        validate_child()
    elif args.command == 'cancel':
        cancel_child()
    else:
        completeness(args.directory)


if __name__ == '__main__':
    main()
