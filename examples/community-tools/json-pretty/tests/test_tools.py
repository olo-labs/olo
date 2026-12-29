# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_json_pretty as tools
from toolgate.testing import ToolHarness


class JsonPrettyTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': '{"b":2,"a":1}'}, {'text': '{\n  "a": 1,\n  "b": 2\n}'}),
            ({'text': '[1,"é"]'}, {'text': '[\n  1,\n  "é"\n]'}),
            ({'text': '{"a":{"d":1,"c":2}}'}, {'text': '{\n  "a": {\n    "c": 2,\n    "d": 1\n  }\n}'}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("json_pretty", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
            ({'text': '{"a":1,"a":2}'}, "INVALID_ARGUMENT"),
            ({'text': '{bad'}, "INVALID_ARGUMENT"),
            ({'text': 'NaN'}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("json_pretty", arguments).error_code)
