# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_date_distance as tools
from toolgate.testing import ToolHarness


class DateDistanceTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'start': '2026-12-01', 'end': '2026-12-04'}, {'days': 3}),
            ({'start': '2024-02-28', 'end': '2024-03-01'}, {'days': 2}),
            ({'start': '2024-03-01', 'end': '2024-02-29'}, {'days': -1}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("date_distance", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'start': '2025-02-29', 'end': '2025-03-01'}, "INVALID_ARGUMENT"),
            ({'start': '20261201', 'end': '2026-12-01'}, "INVALID_ARGUMENT"),
            ({'start': None, 'end': '2026-12-04'}, "INVALID_ARGUMENT"),
            ({'start': "é" * 32769, 'end': '2026-12-04'}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("date_distance", arguments).error_code)
