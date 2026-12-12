# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_csv_row_count as tools
from toolgate.testing import ToolHarness


class CsvRowCountTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': 'id,name\n1,Ada\n2,Lin'}, {'rows': 2}),
            ({'text': 'id,name'}, {'rows': 0}),
            ({'text': 'id,name\r\n1,"one\r\ntwo"'}, {'rows': 1}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("csv_row_count", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': 'id,name\n1'}, "INVALID_ARGUMENT"),
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("csv_row_count", arguments).error_code)
