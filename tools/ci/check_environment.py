# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Preserve injected Git configuration across Windows environment patching."""
import os


def check_environment(environment=None, *, windows=None):
    result = dict(os.environ if environment is None else environment)
    if windows is None:
        windows = os.name == 'nt'
    if not windows or 'GIT_CONFIG_COUNT' not in result:
        return result
    # Windows' C runtime drops empty values when unittest restores os.environ.
    # Git's quoted parameter form preserves even empty credential-helper resets.
    # Keep every setting and its order; never print this potentially private data.
    count = int(result['GIT_CONFIG_COUNT'])
    if count < 0:
        raise ValueError('GIT_CONFIG_COUNT must be nonnegative')
    def quote(value):
        return "'" + value.replace("'", "'\\''") + "'"
    parameters = []
    for index in range(count):
        key = result.pop(f'GIT_CONFIG_KEY_{index}')
        value = result.pop(f'GIT_CONFIG_VALUE_{index}')
        parameters.append(quote(key) + '=' + quote(value))
    result.pop('GIT_CONFIG_COUNT')
    # Git command-line parameters override the indexed environment settings.
    if result.get('GIT_CONFIG_PARAMETERS'):
        parameters.append(result['GIT_CONFIG_PARAMETERS'])
    result['GIT_CONFIG_PARAMETERS'] = ' '.join(parameters)
    return result
