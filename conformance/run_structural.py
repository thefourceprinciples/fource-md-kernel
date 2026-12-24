"""Structural fixture runner. Not an authority or conformance certifier."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = {
    "RESEARCH_MANDATE_V1": "research_mandate.v1.schema.json",
    "RESEARCH_DOSSIER_V1": "research_dossier.v1.schema.json",
    "CLAIM_LEDGER_V1": "claim_ledger.v1.schema.json",
    "FOURCE_DELTA_STATE_V2": "fource_delta_state.v2.schema.json",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def run(root):
    manifest = json.loads((root / "conformance/fixtures/manifest.json").read_text())
    results = []
    for case in manifest["cases"]:
        contract = case["contract"]
        schema_path = root / "schemas" / SCHEMAS[contract]
        schema_raw = schema_path.read_bytes()
        schema = json.loads(schema_raw)
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        raw = (root / "conformance/fixtures" / case["file"]).read_bytes()
        instance = json.loads(raw)
        errors = sorted(validator.iter_errors(instance), key=lambda e: str(list(e.absolute_path)))
        observed = "valid" if not errors else "invalid"
        results.append({
            "id": case["id"], "contract": contract,
            "gate": "structural", "expected": case["expected"],
            "observed": observed, "match": observed == case["expected"],
            "schema_sha256": digest(schema_raw), "fixture_sha256": digest(raw),
            "errors": [{"path": list(e.absolute_path), "validator": e.validator,
                        "message": e.message} for e in errors],
        })
    coverage = {}
    for contract in SCHEMAS:
        cases = [r for r in results if r["contract"] == contract]
        coverage[contract] = {
            "positive": any(r["expected"] == "valid" for r in cases),
            "negative": any(r["expected"] == "invalid" for r in cases),
        }
    complete = all(c["positive"] and c["negative"] for c in coverage.values())
    matched = bool(results) and all(r["match"] for r in results)
    return {
        "gate": "structural", "fixture_expectations_met": matched,
        "coverage_complete": complete, "coverage": coverage,
        "disposition": "HOLD", "conformance_level": None,
        "limitations": ["Structural checks only; no authority, semantic, exchange or independent review checks.",
                        "Revision and environment evidence must be attached separately."],
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = run(ROOT)
    output = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.report:
        args.report.write_text(output, encoding="utf-8")
    else:
        print(output, end="")
    # 2 = incomplete coverage; 1 = failed expectations; 0 = structural suite only.
    return 1 if not report["fixture_expectations_met"] else (0 if report["coverage_complete"] else 2)


if __name__ == "__main__":
    sys.exit(main())
