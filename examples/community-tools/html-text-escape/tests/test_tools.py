# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_html_text_escape as tools
from toolgate.testing import ToolHarness


class HtmlTextEscapeTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': '<b>A&B</b>'}, {'text': '&lt;b&gt;A&amp;B&lt;/b&gt;'}),
            ({'text': '&amp;'}, {'text': '&amp;amp;'}),
            ({'text': '<>"\'&'}, {'text': '&lt;&gt;&quot;&#x27;&amp;'}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("html_text_escape", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("html_text_escape", arguments).error_code)
