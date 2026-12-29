# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Read the literal default branch of the native dynamic matrix in contract tests."""
import json
import re


def default_rows(job):
    expression = job['strategy']['matrix']['include']
    match = re.search(r"\|\| fromJSON\('([^']+)'\) \}\}$", expression)
    if not match:
        raise AssertionError('Expected explicit parent native matrix fallback')
    return json.loads(match[1])
