# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_byte_size as tools
from toolgate.testing import ToolHarness


class ByteSizeTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'bytes': 1536}, {'text': '1.50 KiB'}),
            ({'bytes': 0}, {'text': '0 B'}),
            ({'bytes': 1023}, {'text': '1023 B'}),
            ({'bytes': 1024}, {'text': '1.00 KiB'}),
            ({'bytes': 1099511627776}, {'text': '1024.00 GiB'}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("byte_size", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'bytes': -1}, "INVALID_ARGUMENT"),
            ({'bytes': 1099511627777}, "INVALID_ARGUMENT"),
            ({'bytes': None}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("byte_size", arguments).error_code)
