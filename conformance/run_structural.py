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


def _reject_constant(value):
    raise ValueError(f"Non-standard JSON numeric constant is forbidden: {value}")


def _load_json(raw, source):
    try:
        return json.loads(raw.decode("utf-8"), parse_constant=_reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"{source}: {exc}") from exc


def _failure_report(message):
    return {
        "gate": "structural",
        "fixture_expectations_met": False,
        "coverage_complete": False,
        "coverage": {},
        "disposition": "HOLD",
        "conformance_level": None,
        "runner_errors": [message],
        "limitations": [
            "Structural checks only; no authority, semantic, exchange or independent review checks.",
            "Revision and environment evidence must be attached separately.",
        ],
        "results": [],
    }


def run(root):
    root = Path(root)
    fixtures_dir = (root / "conformance/fixtures").resolve()
    manifest_path = fixtures_dir / "manifest.json"
    try:
        manifest = _load_json(manifest_path.read_bytes(), str(manifest_path))
    except (OSError, ValueError) as exc:
        return _failure_report(str(exc))

    if not isinstance(manifest, dict) or not isinstance(manifest.get("cases"), list):
        return _failure_report("manifest must be an object containing a cases array")

    results = []
    runner_errors = []
    seen_ids = set()

    for index, case in enumerate(manifest["cases"]):
        label = f"manifest.cases[{index}]"
        if not isinstance(case, dict):
            runner_errors.append(f"{label} must be an object")
            continue

        case_id = case.get("id")
        contract = case.get("contract")
        expected = case.get("expected")
        filename = case.get("file")

        if not isinstance(case_id, str) or not case_id.strip():
            runner_errors.append(f"{label}.id must be a non-empty string")
            continue
        if case_id in seen_ids:
            runner_errors.append(f"{label}: duplicate fixture id {case_id!r}")
            continue
        seen_ids.add(case_id)

        if not isinstance(contract, str) or contract not in SCHEMAS:
            runner_errors.append(f"{label}: unknown or malformed contract {contract!r}")
            continue
        if expected not in ("valid", "invalid"):
            runner_errors.append(f"{label}: expected must be 'valid' or 'invalid'")
            continue
        if not isinstance(filename, str) or not filename:
            runner_errors.append(f"{label}.file must be a non-empty relative path")
            continue

        relative = Path(filename)
        if relative.is_absolute():
            runner_errors.append(f"{label}: absolute fixture paths are forbidden")
            continue
        fixture_path = (fixtures_dir / relative).resolve()
        if not fixture_path.is_relative_to(fixtures_dir):
            runner_errors.append(f"{label}: fixture path escapes the fixture directory")
            continue

        schema_path = root / "schemas" / SCHEMAS[contract]
        try:
            schema_raw = schema_path.read_bytes()
            schema = _load_json(schema_raw, str(schema_path))
            Draft202012Validator.check_schema(schema)
            validator = Draft202012Validator(schema, format_checker=FormatChecker())
            raw = fixture_path.read_bytes()
            instance = _load_json(raw, str(fixture_path))
        except (OSError, ValueError, Exception) as exc:
            runner_errors.append(f"{label} ({case_id}): {exc}")
            results.append({
                "id": case_id, "contract": contract, "gate": "structural",
                "expected": expected, "observed": "error", "match": False,
                "error": str(exc),
            })
            continue

        errors = sorted(
            validator.iter_errors(instance),
            key=lambda error: str(list(error.absolute_path)),
        )
        observed = "valid" if not errors else "invalid"
        results.append({
            "id": case_id,
            "contract": contract,
            "gate": "structural",
            "expected": expected,
            "observed": observed,
            "match": observed == expected,
            "schema_sha256": digest(schema_raw),
            "fixture_sha256": digest(raw),
            "errors": [
                {
                    "path": list(error.absolute_path),
                    "validator": error.validator,
                    "message": error.message,
                }
                for error in errors
            ],
        })

    coverage = {}
    for contract in SCHEMAS:
        cases = [result for result in results if result["contract"] == contract]
        coverage[contract] = {
            "positive": any(case["expected"] == "valid" for case in cases),
            "negative": any(case["expected"] == "invalid" for case in cases),
        }

    complete = not runner_errors and all(
        item["positive"] and item["negative"] for item in coverage.values()
    )
    matched = (
        bool(results)
        and not runner_errors
        and all(result["match"] for result in results)
    )
    return {
        "gate": "structural",
        "fixture_expectations_met": matched,
        "coverage_complete": complete,
        "coverage": coverage,
        "disposition": "HOLD",
        "conformance_level": None,
        "runner_errors": runner_errors,
        "limitations": [
            "Structural checks only; no authority, semantic, exchange or independent review checks.",
            "Revision and environment evidence must be attached separately.",
        ],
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
    # 2 = incomplete coverage; 1 = failed expectations or malformed input; 0 = structural suite only.
    if report["runner_errors"] or not report["fixture_expectations_met"]:
        return 1
    return 0 if report["coverage_complete"] else 2


if __name__ == "__main__":
    sys.exit(main())
