# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_numeric_version_compare as tools
from toolgate.testing import ToolHarness


class NumericVersionCompareTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'left': '1.2.10', 'right': '1.2.3'}, {'comparison': 1}),
            ({'left': '0.1.0', 'right': '0.1.0'}, {'comparison': 0}),
            ({'left': '0.0.1', 'right': '999999.0.0'}, {'comparison': -1}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("numeric_version_compare", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'left': '01.0.0', 'right': '1.0.0'}, "INVALID_ARGUMENT"),
            ({'left': '1.0.0-rc1', 'right': '1.0.0'}, "INVALID_ARGUMENT"),
            ({'left': '1000000.0.0', 'right': '1.0.0'}, "INVALID_ARGUMENT"),
            ({'left': None, 'right': '1.2.3'}, "INVALID_ARGUMENT"),
            ({'left': "é" * 32769, 'right': '1.2.3'}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("numeric_version_compare", arguments).error_code)
