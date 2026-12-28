# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Admit branch validation and check the merged PR title for main."""
import json
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen


def decision(title):
    if not isinstance(title, str) or not title.startswith('RC:'):
        return False, 'PR title must start with RC:'
    return True, 'RC: PR title admitted'


def merged_pr_title(repository, sha):
    if (not isinstance(repository, str)
            or not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repository)
            or any(part in ('.', '..') for part in repository.split('/'))):
        return ''
    if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{40}', sha):
        return ''
    headers = {'Accept': 'application/vnd.github+json',
               'X-GitHub-Api-Version': '2022-11-28',
               'User-Agent': 'toolgate-ci-admission'}
    token = (os.environ.get('GH_TOKEN', '').strip()
             or os.environ.get('GITHUB_TOKEN', '').strip())
    if token:
        headers['Authorization'] = 'Bearer ' + token
    page = 1
    while True:
        url = f'https://api.github.com/repos/{repository}/commits/{sha}/pulls?per_page=100&page={page}'
        with urlopen(Request(url, headers=headers), timeout=30) as response:
            pull_requests = json.load(response)
        if not isinstance(pull_requests, list):
            raise ValueError('GitHub returned an invalid pull request list')
        for pr in pull_requests:
            base = pr.get('base') or {}
            if (pr.get('merged_at') and pr.get('merge_commit_sha') == sha
                    and base.get('ref') == 'main'
                    and (base.get('repo') or {}).get('full_name') == repository):
                return pr.get('title', '')
        if len(pull_requests) < 100:
            return ''
        page += 1


def trigger_message(event, event_name):
    if event_name in ('push', 'workflow_dispatch'):
        ref = os.environ.get('GITHUB_REF', '')
        if ref != 'refs/heads/main' and not ref.startswith('refs/tags/'):
            return ''
    repository = os.environ.get('GITHUB_REPOSITORY', '')
    if event_name == 'push':
        # Annotated tag pushes may carry the tag object's SHA in "after".
        # GITHUB_SHA identifies the checked-out commit for the workflow event.
        sha = os.environ.get('GITHUB_SHA', '') if os.environ.get('GITHUB_REF', '').startswith('refs/tags/') else event.get('after', '')
    elif event_name == 'workflow_dispatch':
        sha = os.environ.get('GITHUB_SHA', '')
    elif event_name == 'workflow_run':
        run = event.get('workflow_run') or {}
        # Consume a completed operator-requested full CI run; never dispatch one.
        manual_ci = (run.get('event') == 'workflow_dispatch'
                     and run.get('path') == '.github/workflows/ci-manual.yml')
        if (run.get('conclusion') != 'success' or (run.get('event') != 'push' and not manual_ci)
                or run.get('head_branch') != 'main'
                or (run.get('head_repository') or {}).get('full_name') != repository):
            return ''
        sha = run.get('head_sha', '')
    else:
        return ''
    return merged_pr_title(repository, sha)


def main():
    event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    ref = os.environ.get('GITHUB_REF', '')
    branch_check = (os.environ.get('BRANCH_CHECKS') == 'true'
                    and os.environ['GITHUB_EVENT_NAME'] in ('push', 'workflow_dispatch')
                    and ref.startswith('refs/heads/')
                    and (ref != 'refs/heads/main'
                         or (event.get('repository') or {}).get('fork') is True))
    if os.environ['GITHUB_EVENT_NAME'] == 'push' and event.get('deleted'):
        allowed, reason = False, 'Branch deletion is not a validation push'
    elif branch_check:
        allowed, reason = True, 'Branch checks admitted; no publication'
    else:
        title = trigger_message(event, os.environ['GITHUB_EVENT_NAME'])
        allowed, reason = decision(title)
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as output:
        output.write('allow=' + str(allowed).lower() + '\n')
    print(reason)


if __name__ == '__main__':
    main()
