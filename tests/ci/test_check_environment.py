# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Git subprocess configuration survives unittest's Windows environment restore."""
import json
import os
import subprocess
import sys
import unittest

from tools.ci.check_environment import check_environment


class CheckEnvironmentTests(unittest.TestCase):
    def test_empty_values_quotes_and_parameter_precedence_survive_restore(self):
        environment = {key:value for key,value in os.environ.items()
                       if not key.startswith('GIT_CONFIG_')}
        values = ['', "apostrophe' and spaces", 'line one\nline two']
        environment['GIT_CONFIG_COUNT'] = str(len(values))
        for index,value in enumerate(values):
            environment[f'GIT_CONFIG_KEY_{index}'] = 'toolgate.fixture'
            environment[f'GIT_CONFIG_VALUE_{index}'] = value
        environment['GIT_CONFIG_PARAMETERS'] = "'toolgate.fixture'='last parameter'"
        before = dict(environment)
        child = """
import json, os, subprocess
from unittest.mock import patch
with patch.dict(os.environ, {'FIXTURE': 'isolated'}):
    pass
result = subprocess.run(['git', 'config', '--null', '--get-all', 'toolgate.fixture'],
                        capture_output=True, check=True)
print(json.dumps(result.stdout.decode().split('\\0')[:-1]))
"""
        result = subprocess.run([sys.executable,'-c',child],
                                env=check_environment(environment,windows=True),
                                capture_output=True,text=True,check=True)
        self.assertEqual(values+['last parameter'],json.loads(result.stdout))
        self.assertEqual(before,environment)

    def test_non_windows_environment_is_preserved_and_malformed_counts_fail(self):
        value = {'GIT_CONFIG_COUNT':'1','GIT_CONFIG_KEY_0':'credential.helper',
                 'GIT_CONFIG_VALUE_0':''}
        self.assertEqual(value,check_environment(value,windows=False))
        for count in ('-1','invalid'):
            with self.subTest(count=count),self.assertRaises(ValueError):
                check_environment(dict(value,GIT_CONFIG_COUNT=count),windows=True)
        with self.assertRaises(KeyError):
            check_environment({'GIT_CONFIG_COUNT':'1'},windows=True)
