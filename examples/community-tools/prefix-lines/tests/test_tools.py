# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_prefix_lines as tools
from toolgate.testing import ToolHarness


class PrefixLinesTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({"lines": ["one", "two"], "prefix": "> "}, {"lines": ["> one", "> two"]}),
            (
                {"lines": ["", "a", "a"], "prefix": "• "},
                {"lines": ["• ", "• a", "• a"]},
            ),
            ({"lines": [], "prefix": ""}, {"lines": []}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(
                        expected, harness.call("prefix_lines", arguments).output
                    )

    def test_invalid_arguments(self):
        cases = [
            ({"lines": ["a"], "prefix": "a\nb"}, "INVALID_ARGUMENT"),
            ({"lines": [], "prefix": "\r"}, "INVALID_ARGUMENT"),
            ({"lines": None, "prefix": "> "}, "INVALID_ARGUMENT"),
            ({"lines": ["x"] * 1001, "prefix": ""}, "INVALID_ARGUMENT"),
            ({"lines": [], "prefix": "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(
                        expected, harness.call("prefix_lines", arguments).error_code
                    )
