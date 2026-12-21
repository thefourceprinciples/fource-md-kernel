from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

from .ledger import (
    HASH_SCHEMA_VERSION,
    PHYSICAL_CONSTRAINT_SCHEMA_VERSION,
    canonical_sha256,
)

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

REQUIRED_CHARTER_REFS = {
    "Article IX",
    "Article IX Section 9.5",
    "Article IX Section 9.8",
}

HASH_ONLY_METHODS = {"hash_only", "signature_only"}
NON_INDEPENDENT_METHODS = {
    "hash_only",
    "signature_only",
    "internal_consistency_check",
    "not_verified",
}
SIMULATED_CLAIM_TYPES = {"simulated", "modeled"}
ALLOWED_SIMULATED_EMPIRICAL_STATUS = {
    "derived",
    "simulated",
    "synthetic",
    "unknown",
}


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_layer_b_schemas() -> Tuple[Dict[str, Any], Dict[str, Any]]:
    root = _repo_root()
    claim_path = root / "schemas" / "claim_ledger.v1.schema.json"
    delta_path = root / "schemas" / "fource_delta_state.v2.schema.json"
    with claim_path.open("r", encoding="utf-8") as fh:
        claim_schema = json.load(fh)
    with delta_path.open("r", encoding="utf-8") as fh:
        delta_schema = json.load(fh)
    return claim_schema, delta_schema


def _is_finite_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value))


def verify_physical_constraint_dict(record: Mapping[str, Any]) -> List[str]:
    codes: List[str] = []
    if not isinstance(record, Mapping):
        return ["-ᛉ", "OBS-NUMERIC"]

    if record.get("schema_version") != PHYSICAL_CONSTRAINT_SCHEMA_VERSION:
        codes.extend(["-ᛉ", "OBS-NUMERIC"])

    val = record.get("value")
    unc = record.get("uncertainty")
    minimum = record.get("minimum")
    maximum = record.get("maximum")
    within_bounds = record.get("within_bounds")

    if not _is_finite_number(val) or not _is_finite_number(unc) or float(unc) < 0:
        codes.extend(["-ᛉ", "OBS-NUMERIC"])
        return list(dict.fromkeys(codes))

    if minimum is not None and not _is_finite_number(minimum):
        codes.extend(["-ᛉ", "OBS-NUMERIC"])
        return list(dict.fromkeys(codes))

    if maximum is not None and not _is_finite_number(maximum):
        codes.extend(["-ᛉ", "OBS-NUMERIC"])
        return list(dict.fromkeys(codes))

    if minimum is not None and maximum is not None and float(minimum) > float(maximum):
        codes.extend(["-ᛉ", "OBS-NUMERIC"])

    expected_within = True
    if minimum is not None and float(val) < float(minimum):
        expected_within = False
    if maximum is not None and float(val) > float(maximum):
        expected_within = False

    if not expected_within or within_bounds is not True:
        codes.extend(["-ᛉ", "OBS-NUMERIC"])

    return list(dict.fromkeys(codes))


def verify_claim_ledger(payload: Mapping[str, Any]) -> List[str]:
    codes: List[str] = []
    if not isinstance(payload, Mapping):
        return ["CLAIM-LEDGER-INVALID"]

    # Detect specialized claim-level fixture envelopes before full ledger check
    chem = payload.get("chemical_identity")
    if isinstance(chem, Mapping):
        if chem.get("identity_resolution") in {"ambiguous", "unresolved"} or not chem.get(
            "canonical_identifier"
        ):
            codes.append("CLAIM-IDENTITY-AMBIGUOUS")

    reg = payload.get("regulatory_status")
    if isinstance(reg, Mapping):
        if reg.get("approval_status") != "verified" or not reg.get(
            "independent_regulatory_confirmation"
        ):
            codes.append("CLAIM-STATUS-NOT-ESTABLISHED")

    if codes:
        return list(dict.fromkeys(codes))

    if payload.get("schema_version") != "CLAIM_LEDGER_V1":
        codes.append("CLAIM-LEDGER-SCHEMA-MISMATCH")
    if payload.get("self_certification_prohibited") is not True:
        codes.append("CLAIM-SELF-CERTIFICATION")

    policy = payload.get("epistemic_policy")
    if not isinstance(policy, Mapping):
        codes.append("CLAIM-POLICY-MISSING")
    else:
        refs = set(policy.get("charter_reference") or [])
        if not REQUIRED_CHARTER_REFS.issubset(refs):
            codes.append("CLAIM-CHARTER-REF-MISSING")
        for flag in (
            "evidence_and_interpretation_separated",
            "hash_only_non_promotion",
            "independent_verification_required",
            "synthetic_evidence_must_be_labeled",
        ):
            if policy.get(flag) is not True:
                codes.append("CLAIM-POLICY-INVARIANT-VIOLATION")

    claims = payload.get("claims")
    if not isinstance(claims, list) or len(claims) == 0:
        codes.append("CLAIM-LIST-EMPTY")
        return list(dict.fromkeys(codes))

    for claim in claims:
        if not isinstance(claim, Mapping):
            codes.append("CLAIM-ENTRY-INVALID")
            continue

        origin = claim.get("origin_system")
        verifier = claim.get("verifier_system")
        status = claim.get("evidence_status")
        claim_type = claim.get("claim_type")
        verification = claim.get("verification")
        anti = claim.get("anti_promotion")

        if not isinstance(verification, Mapping):
            codes.append("CLAIM-VERIFICATION-MISSING")
            continue

        if verifier != verification.get("verifier_system"):
            codes.append("CLAIM-VERIFIER-MISMATCH")

        method = verification.get("method")
        independent = verification.get("independent")

        if status == "independently_validated":
            if origin == verifier:
                codes.append("CLAIM-SELF-CERTIFICATION")
            if independent is not True or method in NON_INDEPENDENT_METHODS:
                codes.append("CLAIM-INVALID-PROMOTION")

        if method in HASH_ONLY_METHODS:
            if status == "independently_validated" or independent is not False:
                codes.append("CLAIM-HASH-ONLY-PROMOTION")
            if not isinstance(anti, Mapping) or not anti.get("promotion_block_reason"):
                codes.append("CLAIM-PROMOTION-REASON-MISSING")

        if not isinstance(anti, Mapping):
            codes.append("CLAIM-ANTI-PROMOTION-MISSING")
        else:
            for req_flag in (
                "hash_is_not_empirical_proof",
                "internal_consistency_is_not_independent_validation",
                "synthetic_output_not_primary_evidence",
                "observation_does_not_establish_causation",
                "technical_verification_does_not_establish_legitimacy",
            ):
                if anti.get(req_flag) is not True:
                    codes.append("CLAIM-ANTI-PROMOTION-VIOLATION")

        evidence_list = claim.get("evidence") or []
        if claim_type in SIMULATED_CLAIM_TYPES and isinstance(evidence_list, list):
            for ev in evidence_list:
                if (
                    isinstance(ev, Mapping)
                    and ev.get("empirical_status") not in ALLOWED_SIMULATED_EMPIRICAL_STATUS
                ):
                    codes.append("CLAIM-SYNTHETIC-MISLABELED")

    return list(dict.fromkeys(codes))
import json
from pathlib import Path

from fource_md.layer_b_verifier import (
    load_layer_b_schemas,
    verify_conformance_vector,
    verify_delta_state_v2,
)


def _load_fixtures():
    fixture_path = (
        Path(__file__).resolve().parent
        / "fixtures"
        / "layer_b_conformance_fixtures.json"
    )
    with fixture_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def test_layer_b_schemas_are_valid_json():
    claim_schema, delta_schema = load_layer_b_schemas()
    assert claim_schema["title"] == "CLAIM_LEDGER_V1"
    assert delta_schema["title"] == "FOURCE_DELTA_STATE_V2"
    assert "$data" not in json.dumps(delta_schema)


def test_layer_b_conformance_vectors():
    suite = _load_fixtures()
    vectors = suite["vectors"]
    expectations = suite["suite_expectations"]

    assert len(vectors) == expectations["vector_count"]

    valid_count = 0
    invalid_count = 0

    for vector in vectors:
        result = verify_conformance_vector(vector)
        assert result["valid"] is vector["expected_valid"], (
            f"Vector {vector['id']} ({vector['name']}) validity mismatch: "
            f"got {result['valid']}, expected {vector['expected_valid']} "
            f"(codes={result['obstruction_codes']})"
        )
        assert result["obstruction_codes"] == vector["expected_obstruction_codes"], (
            f"Vector {vector['id']} ({vector['name']}) obstruction codes mismatch: "
            f"got {result['obstruction_codes']}, expected {vector['expected_obstruction_codes']}"
        )
        if result["valid"]:
            valid_count += 1
        else:
            invalid_count += 1

    assert valid_count == expectations["expected_valid_count"]
    assert invalid_count == expectations["expected_invalid_count"]


def test_delta_hash_tamper_detection():
    suite = _load_fixtures()
    lb010 = next(v for v in suite["vectors"] if v["id"] == "LB-010")
    tampered_payload = dict(lb010["payload"])
    tampered_payload["outputs"] = {"result": "tampered"}

    codes = verify_delta_state_v2(tampered_payload, lb010["canonical_preimage"])
    assert "DELTA-HASH-MISMATCH" in codes
