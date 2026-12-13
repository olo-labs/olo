# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import unittest

import examples_community_filename_extension as tools
from toolgate.testing import ToolHarness


class FilenameExtensionTest(unittest.TestCase):
    def test_examples(self):
        cases = [
            ({'filename': 'report.CSV'}, {'extension': 'csv'}),
            ({'filename': '.profile'}, {'extension': ''}),
            ({'filename': 'archive.tar.GZ'}, {'extension': 'gz'}),
            ({'filename': 'README'}, {'extension': ''}),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(arguments=arguments):
                    self.assertEqual(expected, harness.call("filename_extension", arguments).output)

    def test_invalid_arguments(self):
        cases = [
            ({'filename': 'dir/test.csv'}, "INVALID_ARGUMENT"),
            ({'filename': 'dir\\test.csv'}, "INVALID_ARGUMENT"),
            ({'filename': None}, "INVALID_ARGUMENT"),
            ({'filename': "é" * 32769}, "INVALID_ARGUMENT"),
        ]
        with ToolHarness([tools]) as harness:
            for arguments, expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(expected, harness.call("filename_extension", arguments).error_code)
