# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import percentage_change as tools
from toolgate.testing import ToolHarness


class PercentageChangeTest(unittest.TestCase):
    def test_increase(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "percentage_change", {"original": 100, "updated": 125}
            )
            self.assertEqual({"percent": 25.0}, result.output)

    def test_decrease_is_negative(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "percentage_change", {"original": 200, "updated": 150}
            )
            self.assertEqual({"percent": -25.0}, result.output)

    def test_rounds_to_two_decimal_places(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "percentage_change", {"original": 3, "updated": 4}
            )
            self.assertEqual({"percent": 33.33}, result.output)

    def test_original_zero_is_rejected(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "percentage_change", {"original": 0, "updated": 10}
            )
            self.assertEqual("INVALID_ARGUMENT", result.error_code)

    def test_non_finite_number_is_rejected(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "percentage_change", {"original": 1, "updated": float("inf")}
            )
            self.assertEqual("INVALID_ARGUMENT", result.error_code)

    def test_boolean_is_not_accepted_as_a_number(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "percentage_change", {"original": True, "updated": 10}
            )
            self.assertEqual("INVALID_ARGUMENT", result.error_code)

    def test_out_of_range_number_is_rejected(self):
        with ToolHarness([tools]) as harness:
            result = harness.call(
                "percentage_change", {"original": 1, "updated": 1e13}
            )
            self.assertEqual("INVALID_ARGUMENT", result.error_code)


if __name__ == "__main__":
    unittest.main()
