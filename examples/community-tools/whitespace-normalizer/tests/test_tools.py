# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_whitespace_normalizer as tools
from toolgate.testing import ToolHarness


class WhitespaceNormalizerTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': '  Hello\t world  '}, {'text': 'Hello world'}),
            ({'text': '\u2003\t\n'}, {'text': ''}),
            ({'text': 'a\xa0 \nb'}, {'text': 'a b'}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("whitespace_normalizer", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("whitespace_normalizer", arguments).error_code)
