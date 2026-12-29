# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_list_chunks as tools
from toolgate.testing import ToolHarness


class ListChunksTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            (
                {"items": ["a", "b", "c"], "chunkSize": 2},
                {"chunks": [["a", "b"], ["c"]]},
            ),
            ({"items": [], "chunkSize": 100}, {"chunks": []}),
            (
                {"items": ["", "b", "b", "c"], "chunkSize": 2},
                {"chunks": [["", "b"], ["b", "c"]]},
            ),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(
                        expected, harness.call("list_chunks", arguments).output
                    )

    def test_invalid_arguments(self):
        cases = [
            ({"items": ["a"], "chunkSize": 0}, "INVALID_ARGUMENT"),
            ({"items": [], "chunkSize": 101}, "INVALID_ARGUMENT"),
            ({"items": None, "chunkSize": 2}, "INVALID_ARGUMENT"),
            ({"items": ["x"] * 1001, "chunkSize": 1}, "INVALID_ARGUMENT"),
            ({"items": ["é" * 32769], "chunkSize": 100}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(
                        expected, harness.call("list_chunks", arguments).error_code
                    )
