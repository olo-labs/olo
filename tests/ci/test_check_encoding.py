# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Captured tool JSON and diagnostics are UTF-8 regardless of the host locale."""
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from tools import check


class CheckEncodingTests(unittest.TestCase):
    def test_utf8_metadata_survives_a_windows_legacy_default_encoding(self):
        child = [sys.executable, '-c',
                 "import os; os.write(1, b'{\"author\":\"A\\xc4\\x8dme\",\"license\":\"MIT\"}')"]
        with patch.object(check, 'command', return_value=child), \
                patch.object(subprocess, '_text_encoding', return_value='cp1252'):
            result = check.run(['cargo', 'metadata', '--format-version', '1', '--locked'], capture=True)
        self.assertEqual({'author': 'A\u010dme', 'license': 'MIT'}, json.loads(result.stdout))

    def test_utf8_failure_diagnostics_remain_available_for_negative_checks(self):
        child = [sys.executable, '-c', "import os; os.write(2, b'refused \\xc4\\x8d'); raise SystemExit(2)"]
        with patch.object(check, 'command', return_value=child), \
                patch.object(subprocess, '_text_encoding', return_value='cp1252'):
            result = check.run(['fixture'], expect_failure=True)
        self.assertEqual(2, result.returncode)
        self.assertEqual('refused \u010d', result.stderr)


if __name__ == '__main__':
    unittest.main()
