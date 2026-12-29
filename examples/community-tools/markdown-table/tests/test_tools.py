# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_markdown_table as tools
from toolgate.testing import ToolHarness


class MarkdownTableTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            (
                {"headers": ["Name"], "rows": [["Ada"]]},
                {"text": "| Name |\n| --- |\n| Ada |"},
            ),
            ({"headers": ["A", "B"], "rows": []}, {"text": "| A | B |\n| --- | --- |"}),
            (
                {"headers": ["a|b"], "rows": [["c\r\nd"], ["x\\|y"]]},
                {"text": "| a\\|b |\n| --- |\n| c d |\n| x\\\\\\|y |"},
            ),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(
                        expected, harness.call("markdown_table", arguments).output
                    )

    def test_invalid_arguments(self):
        cases = [
            ({"headers": [], "rows": []}, "INVALID_ARGUMENT"),
            ({"headers": ["X"], "rows": [["a", "b"]]}, "INVALID_ARGUMENT"),
            ({"headers": None, "rows": [["Ada"]]}, "INVALID_ARGUMENT"),
            ({"headers": ["X"], "rows": [["x"]] * 1001}, "INVALID_ARGUMENT"),
            ({"headers": ["X"], "rows": [["é" * 32769]]}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(
                        expected, harness.call("markdown_table", arguments).error_code
                    )
