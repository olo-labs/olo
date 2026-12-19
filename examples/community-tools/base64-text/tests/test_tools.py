# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_base64_text as tools
from toolgate.testing import ToolHarness


class Base64TextTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': 'hello'}, {'encoded': 'aGVsbG8='}),
            ({'text': ''}, {'encoded': ''}),
            ({'text': 'é'}, {'encoded': 'w6k='}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("base64_text", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("base64_text", arguments).error_code)
