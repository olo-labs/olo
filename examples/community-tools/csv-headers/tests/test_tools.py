# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_csv_headers as tools
from toolgate.testing import ToolHarness


class CsvHeadersTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': 'name,city,name\nAda,Leeds,A'}, {'headers': ['name', 'city', 'name'], 'duplicates': ['name']}),
            ({'text': '"a,b",x,x,x'}, {'headers': ['a,b', 'x', 'x', 'x'], 'duplicates': ['x']}),
            ({'text': '"first\nname",age\nA,20'}, {'headers': ['first\nname', 'age'], 'duplicates': []}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("csv_headers", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': '"unfinished'}, "MALFORMED_CSV"),
            ({'text': 'a"b,c'}, "MALFORMED_CSV"),
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("csv_headers", arguments).error_code)
