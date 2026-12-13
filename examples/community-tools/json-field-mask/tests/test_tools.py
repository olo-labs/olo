# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_json_field_mask as tools
from toolgate.testing import ToolHarness


class JsonFieldMaskTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': '{"name":"Ada","token":"sample"}', 'fields': ['token']},
             {'text': '{"name":"Ada","token":"[MASKED]"}'}),
            ({'text': '{"b":1,"a":2}', 'fields': ['missing']}, {'text': '{"a":2,"b":1}'}),
            # Nested fields are deliberately not traversed.
            ({'text': '{"a":{"token":"x"},"token":1}', 'fields': ['token']},
             {'text': '{"a":{"token":"x"},"token":"[MASKED]"}'}),
            ({'text': '{"é":1}', 'fields': ['é']}, {'text': '{"é":"[MASKED]"}'}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("json_field_mask", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            {'text': None, 'fields': []},
            {'text': "é" * 32769, 'fields': []},
            {'text': '{"a":1}', 'fields': ['x'] * 1001},
            {'text': '{"a":1,"a":2}', 'fields': ['a']},
            {'text': '[1]', 'fields': []},
            {'text': '{bad', 'fields': []},
        ]
        with ToolHarness([tools]) as harness:
            for arguments in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual("INVALID_ARGUMENT", harness.call("json_field_mask", arguments).error_code)
