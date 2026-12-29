# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import list_intersection as tools
from toolgate.testing import ToolHarness


class ListIntersectionTest(unittest.TestCase):
    def test_intersects_and_deduplicates_in_lexical_order(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "list_intersection",
                {"left": ["z", "b", "b", "a"], "right": ["b", "z", "b", "c"]},
            )
            self.assertEqual({"items": ["b", "z"]}, result.output)

    def test_disjoint_lists_return_empty_items(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "list_intersection",
                {"left": ["a"], "right": ["b"]},
            )
            self.assertEqual({"items": []}, result.output)

    def test_empty_lists_return_empty_items(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "list_intersection",
                {"left": [], "right": []},
            )
            self.assertEqual({"items": []}, result.output)

    def test_matching_is_case_sensitive(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "list_intersection",
                {"left": ["A", "a"], "right": ["a"]},
            )
            self.assertEqual({"items": ["a"]}, result.output)

    def test_invalid_oversized_list_is_rejected(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "list_intersection",
                {"left": ["x"] * 1_001, "right": []},
            )
            self.assertEqual("INVALID_ARGUMENT", result.error_code)

    def test_invalid_oversized_string_is_rejected(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "list_intersection",
                {"left": ["x" * 65_537], "right": []},
            )
            self.assertEqual("INVALID_ARGUMENT", result.error_code)


if __name__ == "__main__":
    unittest.main()
