# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_length_converter as tools
from toolgate.testing import ToolHarness


class LengthConverterTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'value': '1.25', 'direction': 'm_to_cm'}, {'value': '125'}),
            ({'value': '-0.000', 'direction': 'm_to_cm'}, {'value': '0'}),
            ({'value': '1.001', 'direction': 'cm_to_m'}, {'value': '0.01001'}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("length_converter", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'value': '1e2', 'direction': 'm_to_cm'}, "INVALID_ARGUMENT"),
            ({'value': '1', 'direction': 'm_to_ft'}, "INVALID_ARGUMENT"),
            ({'value': '0.0001', 'direction': 'm_to_cm'}, "INVALID_ARGUMENT"),
            ({'value': None, 'direction': 'm_to_cm'}, "INVALID_ARGUMENT"),
            ({'value': "é" * 32769, 'direction': 'm_to_cm'}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("length_converter", arguments).error_code)
