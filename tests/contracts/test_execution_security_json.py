# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""The JSON operator examples use current canonical policy/binding contracts."""
import json
from pathlib import Path
import re
import unittest

from test_foundation import schemas_at, validators

ROOT = Path(__file__).resolve().parents[2]


class ExecutionSecurityJsonTests(unittest.TestCase):
    def test_operator_examples_validate_against_current_contracts(self):
        checks = validators(schemas_at(ROOT / "packages/contracts/schemas/v1"))
        guide = (ROOT / "docs/control-plane/execution-security-json.md").read_text(encoding="utf-8")
        examples = [json.loads(value) for value in re.findall(r"```json\n(.*?)\n```", guide, re.S)]
        self.assertEqual(len(examples), 3)
        checks["ControlPolicy"].validate(examples[0])
        checks["ControlToolAuthentication"].validate(examples[1]["authenticationProfiles"][0])
        checks["EnterpriseConfigurationTransition"].validate(examples[2])

    def test_closed_credential_contract_rejects_secret_values_and_unsupported_methods(self):
        checks = validators(schemas_at(ROOT / "packages/contracts/schemas/v1"))
        corpus = json.loads((ROOT / "tests/fixtures/contracts/v1/valid.json").read_text(encoding="utf-8"))
        profile = corpus["ControlToolAuthentication"]
        for change in ({"value": "not-a-config-field"}, {"method": "CUSTOM"},
                       {"credentialOwner": "CALLER_SELECTED"}, {"method": "CONNECTION"}):
            with self.subTest(fields=list(change)):
                self.assertFalse(checks["ControlToolAuthentication"].is_valid({**profile, **change}))


if __name__ == "__main__":
    unittest.main()
