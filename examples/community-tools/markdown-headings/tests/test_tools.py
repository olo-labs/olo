# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_markdown_headings as tools
from toolgate.testing import ToolHarness


class MarkdownHeadingsTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'text': '# Intro\nBody\n## Setup'}, {'headings': [{'level': 1, 'text': 'Intro'},
                          {'level': 2, 'text': 'Setup'}]}),
            ({'text': '````py\n# Hidden\n```\n## Still hidden\n````\n# Shown'}, {'headings': [{'level': 1, 'text': 'Shown'}]}),
            ({'text': ' # Indented\n####### Wrong\n#No space\n## End ##'}, {'headings': [{'level': 2, 'text': 'End'}]}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("markdown_headings", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'text': None}, "INVALID_ARGUMENT"),
            ({'text': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("markdown_headings", arguments).error_code)
