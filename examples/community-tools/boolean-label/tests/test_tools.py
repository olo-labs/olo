# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import boolean_label as tools
from toolgate.testing import ToolHarness


class BooleanLabelTest(unittest.TestCase):
    def test_yes_with_whitespace_is_true(self):
        with ToolHarness([tools]) as harness:
            self.assertEqual({"value": True}, harness.call("boolean_label", {"text": " YES "}).output)

    def test_false_aliases_are_false(self):
        with ToolHarness([tools]) as harness:
            for text in ("false", " FALSE ", "no", "0"):
                with self.subTest(text=text):
                    self.assertEqual(
                        {"value": False},
                        harness.call("boolean_label", {"text": text}).output,
                    )

    def test_true_aliases_are_true(self):
        with ToolHarness([tools]) as harness:
            for text in ("true", "TRUE", "yes", "1"):
                with self.subTest(text=text):
                    self.assertEqual(
                        {"value": True},
                        harness.call("boolean_label", {"text": text}).output,
                    )

    def test_empty_and_ambiguous_values_are_rejected(self):
        with ToolHarness([tools]) as harness:
            for text in ("", "   ", "maybe", "on", "off"):
                with self.subTest(text=text):
                    result = harness.call("boolean_label", {"text": text})
                    self.assertEqual("INVALID_ARGUMENT", result.error_code)

    def test_oversized_input_is_rejected(self):
        with ToolHarness([tools]) as harness:
            result = harness.call("boolean_label", {"text": "y" * 65_537})
            self.assertEqual("INVALID_ARGUMENT", result.error.code)


if __name__ == "__main__":
    unittest.main()
