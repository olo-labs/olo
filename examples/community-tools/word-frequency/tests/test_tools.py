# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_word_frequency as tools
from toolgate.testing import ToolHarness


class WordFrequencyTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': 'red blue red'}, {'counts': {'blue': 1, 'red': 2}}),
            ({'text': ''}, {'counts': {}}),
            ({'text': 'Blue! BLUE blue!'}, {'counts': {'blue': 1, 'blue!': 2}}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("word_frequency", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("word_frequency", arguments).error_code)
