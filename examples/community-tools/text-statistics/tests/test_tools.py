# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_text_statistics as tools
from toolgate.testing import ToolHarness


class TextStatisticsTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': 'hi\nall'}, {'characters': 6, 'utf8Bytes': 6, 'lines': 2}),
            ({'text': ''}, {'characters': 0, 'utf8Bytes': 0, 'lines': 0}),
            ({'text': 'é\n'}, {'characters': 3, 'utf8Bytes': 4, 'lines': 1}),
            ({'text': '🙂\r\nx'}, {'characters': 4, 'utf8Bytes': 7, 'lines': 2}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("text_statistics", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("text_statistics", arguments).error_code)
