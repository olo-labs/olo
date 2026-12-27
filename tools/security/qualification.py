# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Validate qualification planning inputs; never award runtime acceptance."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("qualification_scorecard", Path(__file__).with_name("scorecard.py"))
scorecard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scorecard)
DEFAULT_SCOPE = Path(__file__).with_name("qualification-scope.json")
REQUIRED_SCENARIOS = {
    "json-activation", "parameter-ask", "exact-consent", "broker-auth",
    "run-identity", "authenticated-intent", "target-aggregation",
    "distributed-revocation", "external-audit", "deployment-containment",
    "flagship-release",
}


def exact(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f"Unexpected or missing fields: {label}")


def strings(value, label):
    if (not isinstance(value, list) or not value
            or any(not isinstance(item, str) or not item.strip() for item in value)
            or len(set(value)) != len(value)):
        raise ValueError(f"Expected unique nonempty strings: {label}")
    return value


def unique(rows, label):
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Expected nonempty rows: {label}")
    identifiers = [row.get("id") if isinstance(row, dict) else None for row in rows]
    strings(identifiers, label)


def positive(value, label):
    if type(value) is not int or value <= 0 or value > 9007199254740991:
        raise ValueError(f"Expected positive bounded integer: {label}")


def load(path):
    def members(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON member: {key}")
            result[key] = value
        return result

    def constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=members, parse_constant=constant)


def validate(scope, root=ROOT):
    exact(scope, ("formatVersion", "purpose", "reviewStatus", "profiles", "connectivity",
                  "areaStages", "scenarios", "exclusions"), "scope")
    if (type(scope["formatVersion"]) is not int or scope["formatVersion"] != 1
            or scope["purpose"] != "QUALIFICATION_REQUIREMENTS"
            or scope["reviewStatus"] != "APPROVED_REQUIREMENTS"):
        raise ValueError("Approved requirement inputs are required; not runtime acceptance")
    strings(scope["exclusions"], "exclusions")
    unique(scope["profiles"], "profiles")
    for profile in scope["profiles"]:
        exact(profile, ("id", "runtime", "os", "architecture", "targets", "authMethods",
                        "databases", "requiredArtifacts"), "profile")
        for key in ("runtime", "os", "architecture"):
            strings([profile[key]], key)
        for key in ("targets", "authMethods", "databases", "requiredArtifacts"):
            strings(profile[key], key)
        if set(profile["databases"]) != {"SQLITE", "POSTGRESQL"}:
            raise ValueError("Both database dialects must remain required")
    unique(scope["connectivity"], "connectivity")
    if {row["id"] for row in scope["connectivity"]} != {"CONNECTED", "INTERMITTENT", "PARTITIONED"}:
        raise ValueError("All connectivity classes must remain explicit")
    for row in scope["connectivity"]:
        exact(row, ("id", "stopNewMs", "healthyHostTerminateMs", "fencedCommitStopMs",
                    "unfencedCredentialBound", "measurement"), "connectivity")
        for key in ("stopNewMs", "healthyHostTerminateMs", "fencedCommitStopMs"):
            positive(row[key], key)
        if row["unfencedCredentialBound"] != "TARGET_EXPIRY_OR_REVOCATION_ONLY":
            raise ValueError("A local lease cannot promise unfenced credential revocation")
        strings([row["measurement"]], "measurement")
    exact(scope["areaStages"], scorecard.AREAS, "catalog suites")
    for suite, areas in scorecard.AREAS.items():
        exact(scope["areaStages"][suite], areas, f"{suite} areas")
        for stage in scope["areaStages"][suite].values():
            if type(stage) is not int or stage not in range(2, 13):
                raise ValueError("Catalog cases require an implementation stage from 2 through 12")
    unique(scope["scenarios"], "scenarios")
    if {row["id"] for row in scope["scenarios"]} != REQUIRED_SCENARIOS:
        raise ValueError("Required authority/qualification scenarios differ")
    stages = set()
    covered_claims = set()
    for scenario in scope["scenarios"]:
        exact(scenario, ("id", "stage", "owners", "claims", "requiredTests",
                         "deniedEffectWitness", "environments", "producer"), "scenario")
        stage = scenario["stage"]
        if type(stage) is not int or stage not in range(2, 13):
            raise ValueError("Invalid scenario stage")
        stages.add(stage)
        for key in ("owners", "claims", "requiredTests", "environments"):
            strings(scenario[key], key)
        if not set(scenario["claims"]) <= scorecard.CLAIMS.keys():
            raise ValueError("Unknown claim check")
        covered_claims.update(scenario["claims"])
        strings([scenario["deniedEffectWitness"]], "deniedEffectWitness")
        exact(scenario["producer"], ("status", "entryPoint"), "producer")
        if scenario["producer"]["status"] != "MISSING" or scenario["producer"]["entryPoint"] is not None:
            raise ValueError("Planning inputs cannot register or credit an execution producer")
    if stages != set(range(2, 13)) or covered_claims != scorecard.CLAIMS.keys():
        raise ValueError("All implementation stages and claim checks require scenarios")
    # Reading the live inventory also refuses duplicate IDs and catalog/mapping drift.
    return scorecard.inventory(root)


def report(scope, root=ROOT):
    cases = validate(scope, root)
    required = []
    documents = {}
    for case in cases:
        path = Path(case["source"])
        suite, area = path.parts[-2], path.stem
        if case["source"] not in documents:
            documents[case["source"]] = {
                row["id"]: row for row in load(root / path)["cases"]
            }
        definition = documents[case["source"]][case["id"]]
        required.append({
            **case, "stage": scope["areaStages"][suite][area],
            "requiredDefinition": {key: value for key, value in definition.items()
                                   if key not in {"id", "title", "status", "evidence"}},
            "producer": {"status": "MISSING", "entryPoint": None},
        })
    return {
        "formatVersion": 1,
        "purpose": "QUALIFICATION_REQUIREMENTS",
        "securityAccepted": False,
        "reviewStatus": scope["reviewStatus"],
        "executionPerformed": False,
        "cases": required,
        "scenarios": [{**row, "status": "MISSING"} for row in scope["scenarios"]],
        "claims": [{"id": key, "requirement": value, "attackers": scorecard.CLAIMS[key],
                    "status": "INCOMPLETE"} for key, value in scorecard.REQUIREMENTS.items()],
        "profiles": scope["profiles"],
        "connectivity": scope["connectivity"],
        "exclusions": scope["exclusions"],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", type=Path, default=DEFAULT_SCOPE)
    parser.add_argument("--check", action="store_true", help="Validate planning structure only; no acceptance")
    args = parser.parse_args(argv)
    try:
        result = report(load(args.scope))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Invalid qualification requirements: {error}", file=sys.stderr)
        return 2
    if args.check:
        print(f"Requirements valid: {len(result['cases'])} catalog cases, "
              f"{len(result['scenarios'])} scenarios; no execution or security acceptance")
        return 0
    print(json.dumps(result, indent=2))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
