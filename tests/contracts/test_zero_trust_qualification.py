# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Requirement inventories must remain complete without implying execution."""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("zero_trust_qualification", ROOT / "tools/security/qualification.py")
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


class QualificationRequirementsTest(unittest.TestCase):
    def setUp(self):
        self.scope = gate.load(gate.DEFAULT_SCOPE)

    def test_every_live_catalog_case_has_a_stage_without_acceptance_credit(self):
        result = gate.report(self.scope)
        existing = gate.scorecard.inventory()
        self.assertEqual([row["id"] for row in result["cases"]], [row["id"] for row in existing])
        self.assertTrue(all(row["stage"] in range(2, 13) for row in result["cases"]))
        self.assertTrue(all(row["status"] == "MISSING" for row in result["cases"]))
        for row in result["cases"]:
            definition = gate.load(ROOT / row["source"])
            original = next(case for case in definition["cases"] if case["id"] == row["id"])
            self.assertEqual(row["requiredDefinition"]["then"], original["then"])
            self.assertEqual(row["requiredDefinition"]["targets"], original["targets"])
            self.assertEqual(row["requiredDefinition"]["when"], original["when"])
            self.assertNotIn("evidence", row["requiredDefinition"])
            self.assertEqual(row["producer"]["status"], "MISSING")
        self.assertTrue(all(row["status"] == "MISSING" for row in result["scenarios"]))
        self.assertEqual({row["id"] for row in result["claims"]}, set(gate.scorecard.CLAIMS))
        self.assertFalse(result["securityAccepted"])
        self.assertFalse(result["executionPerformed"])

    def test_each_implementation_stage_requires_an_independent_scenario(self):
        result = gate.report(self.scope)
        self.assertEqual({row["stage"] for row in result["scenarios"]}, set(range(2, 13)))
        for row in result["scenarios"]:
            self.assertTrue(row["requiredTests"])
            self.assertTrue(row["deniedEffectWitness"])
            self.assertEqual(row["producer"], {"status": "MISSING", "entryPoint": None})

    def test_incomplete_or_weakened_scope_is_rejected(self):
        mutations = [
            lambda row: row.update(securityAccepted=True),
            lambda row: row.update(reviewStatus="ACCEPTED"),
            lambda row: row.update(reviewStatus="PROPOSED"),
            lambda row: row.update(formatVersion=True),
            lambda row: row["areaStages"]["security"].pop("broker"),
            lambda row: row["areaStages"]["security"].update(broker=True),
            lambda row: row["areaStages"]["security"].update(broker=1),
            lambda row: row["scenarios"].pop(),
            lambda row: row["scenarios"].append(copy.deepcopy(row["scenarios"][0])),
            lambda row: row["scenarios"][0].update(stage=3),
            lambda row: row["scenarios"][0].update(claims=["C9"]),
            lambda row: row["scenarios"][0].update(deniedEffectWitness=""),
            lambda row: row["scenarios"][0].update(requiredTests=[]),
            lambda row: row["scenarios"][0]["producer"].update(status="PASSED"),
            lambda row: row["scenarios"][0]["producer"].update(entryPoint="echo passed"),
            lambda row: row["profiles"][0].update(databases=["SQLITE"]),
            lambda row: row["profiles"].append(copy.deepcopy(row["profiles"][0])),
            lambda row: row["connectivity"].pop(),
            lambda row: row["connectivity"][0].update(stopNewMs=0),
            lambda row: row["connectivity"][0].update(healthyHostTerminateMs=True),
            lambda row: row["connectivity"][0].update(fencedCommitStopMs=9007199254740992),
            lambda row: row["connectivity"][0].update(unfencedCredentialBound="LEASE_EXPIRY"),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                scope = copy.deepcopy(self.scope)
                mutate(scope)
                with self.assertRaises(ValueError):
                    gate.validate(scope)

    def test_catalog_drift_cannot_silently_drop_cases(self):
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, "mapping drift"):
                gate.validate(self.scope, Path(temporary))

    def test_duplicate_members_and_non_json_numbers_are_rejected(self):
        for document in ('{"formatVersion":1,"formatVersion":1}', '{"value":NaN}', '{"value":Infinity}'):
            with self.subTest(document=document), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary) / "scope.json"
                path.write_text(document, encoding="utf-8")
                with self.assertRaises(ValueError):
                    gate.load(path)

    def test_cli_distinguishes_validation_from_incomplete_acceptance(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(gate.main(["--check"]), 0)
        self.assertIn("no execution or security acceptance", output.getvalue())
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(gate.main([]), 1)
        result = json.loads(output.getvalue())
        self.assertFalse(result["securityAccepted"])
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "invalid.json"
            path.write_text('{"securityAccepted":true}', encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(gate.main(["--scope", str(path), "--check"]), 2)


if __name__ == "__main__":
    unittest.main()
