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
    try:
        numeric_value = float(value)
    except (OverflowError, TypeError, ValueError):
        return False
    return math.isfinite(numeric_value)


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
def verify_delta_state_v2(
    payload: Mapping[str, Any],
    canonical_preimage: Optional[Mapping[str, Any]] = None,
) -> List[str]:
    codes: List[str] = []
    if not isinstance(payload, Mapping):
        return ["-ᛉ", "OBS-NUMERIC"]

    if "numeric_fault" in payload or payload.get("fault_marker") == "-ᛉ":
        return ["-ᛉ", "OBS-NUMERIC"]

    required_top = {
        "delta_id",
        "doc_id",
        "inputs",
        "outputs",
        "coherence",
        "physical_constraints",
        "violations",
        "passed",
        "upstream_hashes",
        "state_hash",
    }
    if not required_top.issubset(set(payload.keys())):
        codes.append("DELTA-SCHEMA-MISSING-FIELD")

    coherence = payload.get("coherence")
    if not isinstance(coherence, Mapping):
        codes.extend(["-ᛉ", "OBS-NUMERIC"])
    else:
        for key in ("C_K", "C_T", "C_phi", "C_ctr", "C_total", "E_distortion"):
            if not _is_finite_number(coherence.get(key)):
                codes.extend(["-ᛉ", "OBS-NUMERIC"])

    constraints = payload.get("physical_constraints")
    if isinstance(constraints, list):
        for item in constraints:
            codes.extend(verify_physical_constraint_dict(item))

    state_hash = payload.get("state_hash")
    if not isinstance(state_hash, str) or not SHA256_RE.match(state_hash):
        codes.append("DELTA-HASH-FORMAT-INVALID")

    if canonical_preimage is not None:
        if canonical_preimage.get("schema_version") != HASH_SCHEMA_VERSION:
            codes.append("DELTA-PREIMAGE-SCHEMA-MISMATCH")
        normalized_preimage = dict(canonical_preimage)
        if isinstance(normalized_preimage.get("coherence_inputs"), Mapping):
            ci = dict(normalized_preimage["coherence_inputs"])
            for k in ("C_K", "C_T", "ctr_density", "tau_threshold"):
                if _is_finite_number(ci.get(k)):
                    ci[k] = float(ci[k])
            normalized_preimage["coherence_inputs"] = ci
        if isinstance(normalized_preimage.get("derived_verification"), Mapping):
            dv = dict(normalized_preimage["derived_verification"])
            for k in ("group_lock_r", "C_ctr", "C_total", "E_total"):
                if _is_finite_number(dv.get(k)):
                    dv[k] = float(dv[k])
            normalized_preimage["derived_verification"] = dv

        try:
            recomputed = canonical_sha256(normalized_preimage)
        except (TypeError, ValueError):
            codes.extend(["-ᛉ", "OBS-NUMERIC"])
            return list(dict.fromkeys(codes))

        if recomputed != state_hash:
            codes.append("DELTA-HASH-MISMATCH")

        if (
            payload.get("inputs") != canonical_preimage.get("inputs")
            or payload.get("outputs") != canonical_preimage.get("outputs")
            or payload.get("delta_id") != canonical_preimage.get("delta_id")
            or payload.get("doc_id") != canonical_preimage.get("doc_id")
        ):
            codes.append("DELTA-HASH-MISMATCH")

        pre_coh = normalized_preimage.get("coherence_inputs")
        pre_ver = normalized_preimage.get("derived_verification")
        if isinstance(pre_coh, Mapping) and isinstance(pre_ver, Mapping):
            c_k = pre_coh.get("C_K")
            c_t = pre_coh.get("C_T")
            c_phi = pre_ver.get("group_lock_r")
            c_ctr = pre_ver.get("C_ctr")
            c_tot = pre_ver.get("C_total")
            if all(_is_finite_number(x) for x in (c_k, c_t, c_phi, c_ctr, c_tot)):
                expected_c_total = round(
                    float(c_k) * float(c_t) * float(c_phi) * float(c_ctr), 6
                )
                if abs(round(float(c_tot), 6) - expected_c_total) > 1e-6:
                    codes.append("DELTA-COHERENCE-ALGEBRA-MISMATCH")

    return list(dict.fromkeys(codes))


def verify_peer_packet(payload: Mapping[str, Any]) -> List[str]:
    codes: List[str] = []
    if not isinstance(payload, Mapping):
        return ["PEER-PACKET-INVALID"]
    seq = payload.get("sequence_number")
    rec_seq = payload.get("received_sequence_number")
    if payload.get("replay_detected") is True or (
        isinstance(seq, int) and isinstance(rec_seq, int) and seq <= rec_seq
    ):
        codes.append("PEER-STALE-REPLAY")
    return list(dict.fromkeys(codes))


def verify_peer_command(payload: Mapping[str, Any]) -> List[str]:
    codes: List[str] = []
    if not isinstance(payload, Mapping):
        return ["CUC-SENDER-QUARANTINED"]
    if (
        payload.get("sender_state") == "quarantined"
        or payload.get("explicit_release_authorization") is not True
    ):
        codes.append("CUC-SENDER-QUARANTINED")
    return list(dict.fromkeys(codes))


def verify_cad_material(payload: Mapping[str, Any]) -> List[str]:
    codes: List[str] = []
    if not isinstance(payload, Mapping):
        return ["CAD-UNKNOWN-MATERIAL"]
    if (
        payload.get("material_registry_lookup") != "found"
        or not payload.get("material_revision")
    ):
        codes.append("CAD-UNKNOWN-MATERIAL")
    return list(dict.fromkeys(codes))


def verify_cad_assembly(payload: Mapping[str, Any]) -> List[str]:
    codes: List[str] = []
    if not isinstance(payload, Mapping):
        return ["CAD-ASSEMBLY-MISSING-PART"]
    req = payload.get("required_part_ids") or []
    prov = payload.get("provided_part_ids") or []
    missing = payload.get("missing_part_ids") or []
    if (
        len(missing) > 0
        or len(set(prov)) != len(set(req))
        or payload.get("revision_validation") != "complete"
    ):
        codes.append("CAD-ASSEMBLY-MISSING-PART")
    return list(dict.fromkeys(codes))


def verify_conformance_vector(vector: Mapping[str, Any]) -> Dict[str, Any]:
    domain = str(vector.get("domain", ""))
    payload = vector.get("payload") or {}
    preimage = vector.get("canonical_preimage")

    if domain == "claim_ledger":
        codes = verify_claim_ledger(payload)
    elif domain == "numeric_and_physical_constraints":
        if "constraint_id" in payload:
            codes = verify_physical_constraint_dict(payload)
        else:
            codes = verify_delta_state_v2(payload, preimage)
    elif domain == "peer_packet_provenance":
        codes = verify_peer_packet(payload)
    elif domain == "peer_command_quarantine":
        codes = verify_peer_command(payload)
    elif domain == "cad_material_validation":
        codes = verify_cad_material(payload)
    elif domain == "cad_assembly_completeness":
        codes = verify_cad_assembly(payload)
    elif domain == "fource_delta_state":
        codes = verify_delta_state_v2(payload, preimage)
    else:
        codes = ["LAYER-B-UNKNOWN-DOMAIN"]

    return {
        "id": vector.get("id"),
        "valid": len(codes) == 0,
        "obstruction_codes": codes,
    }
