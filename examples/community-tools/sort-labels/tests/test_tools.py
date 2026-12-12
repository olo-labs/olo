# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_sort_labels as tools
from toolgate.testing import ToolHarness


class SortLabelsTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'labels': ['z', 'a', 'a']}, {'labels': ['a', 'a', 'z']}),
            ({'labels': []}, {'labels': []}),
            ({'labels': ['é', 'a', 'Z', 'a']}, {'labels': ['Z', 'a', 'a', 'é']}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("sort_labels", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'labels': None}, "INVALID_ARGUMENT"),
            ({"labels": ["x"] * 1001}, "INVALID_ARGUMENT"),
            ({"labels": ["é" * 32769]}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("sort_labels", arguments).error_code)

    def test_input_is_preserved(self):
        labels = ["b", "a"]
        self.assertEqual(["a", "b"], tools.sort_labels(labels).labels)
        self.assertEqual(["b", "a"], labels)
