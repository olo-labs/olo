# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_matrix_transpose as tools
from toolgate.testing import ToolHarness


class MatrixTransposeTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({"rows": [["a", "b"], ["c", "d"]]}, {"rows": [["a", "c"], ["b", "d"]]}),
            ({"rows": []}, {"rows": []}),
            ({"rows": [["x"], ["y"], ["z"]]}, {"rows": [["x", "y", "z"]]}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(
                        expected, harness.call("matrix_transpose", arguments).output
                    )

    def test_invalid_arguments(self):
        cases = [
            ({"rows": [[]]}, "INVALID_ARGUMENT"),
            ({"rows": [["a"], []]}, "INVALID_ARGUMENT"),
            ({"rows": None}, "INVALID_ARGUMENT"),
            ({"rows": [["x"]] * 26}, "INVALID_ARGUMENT"),
            ({"rows": [["x"] * 26]}, "INVALID_ARGUMENT"),
            ({"rows": [["é" * 32769]]}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(
                        expected, harness.call("matrix_transpose", arguments).error_code
                    )
