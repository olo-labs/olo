# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_integer_histogram as tools
from toolgate.testing import ToolHarness


class IntegerHistogramTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({"scores": [0, 9, 10, 99]}, {"counts": [2, 1, 0, 0, 0, 0, 0, 0, 0, 1]}),
            ({"scores": []}, {"counts": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]}),
            ({"scores": [19, 20, 89, 90]}, {"counts": [0, 1, 1, 0, 0, 0, 0, 0, 1, 1]}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(
                        expected, harness.call("integer_histogram", arguments).output
                    )

    def test_invalid_arguments(self):
        cases = [
            ({"scores": [-1]}, "INVALID_ARGUMENT"),
            ({"scores": [100]}, "INVALID_ARGUMENT"),
            ({"scores": [True]}, "INVALID_ARGUMENT"),
            ({"scores": None}, "INVALID_ARGUMENT"),
            ({"scores": [1] * 1001}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(
                        expected,
                        harness.call("integer_histogram", arguments).error_code,
                    )
