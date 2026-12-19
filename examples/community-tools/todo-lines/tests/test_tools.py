# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_todo_lines as tools
from toolgate.testing import ToolHarness


class TodoLinesTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': 'done\nTODO: add test\nTodo: later'}, {'matches': [{'line': 2, 'text': 'TODO: add test'}]}),
            ({'text': 'Todo: later\nNOTTODO: no'}, {'matches': []}),
            ({'text': 'ok\r\n  TODO: first; TODO: second'}, {'matches': [{'line': 2, 'text': '  TODO: first; TODO: second'}]}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("todo_lines", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("todo_lines", arguments).error_code)
