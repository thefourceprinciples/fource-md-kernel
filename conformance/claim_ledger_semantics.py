"""Deterministic cross-field checks for CLAIM_LEDGER_V1.

These checks implement the schema's x-executable-invariants extension.
They validate declared relationships only; they do not authenticate actors,
establish empirical truth, or grant review/release authority.
"""
from __future__ import annotations

from typing import Any

HASH_ONLY_METHODS = {"hash_only", "signature_only"}
NON_INDEPENDENT_METHODS = {
    "hash_only",
    "signature_only",
    "internal_consistency_check",
    "not_verified",
}


def validate_claim_ledger_semantics(ledger: Any) -> list[dict[str, str]]:
    """Return stable semantic violations for a structurally parsed claim ledger.

    Run JSON Schema Draft 2020-12 validation separately before this function.
    The function remains defensive because callers may pass malformed objects.
    """
    violations: list[dict[str, str]] = []

    def add(code: str, path: str, message: str) -> None:
        violations.append({
            "failure_code": code,
            "path": path,
            "message": message,
        })

    if not isinstance(ledger, dict):
        add("CLAIM-LEDGER-TYPE", "$", "Claim ledger must be an object.")
        return violations

    claims = ledger.get("claims")
    if not isinstance(claims, list):
        add("CLAIM-LIST-TYPE", "$.claims", "Claims must be an array.")
        return violations

    for index, claim in enumerate(claims):
        base = f"$.claims[{index}]"
        if not isinstance(claim, dict):
            add("CLAIM-OBJECT-TYPE", base, "Claim must be an object.")
            continue

        claim_id = claim.get("claim_id")
        label = claim_id if isinstance(claim_id, str) and claim_id else str(index)
        verification = claim.get("verification")
        if not isinstance(verification, dict):
            add(
                "CLAIM-VERIFICATION-OBJECT",
                f"{base}.verification",
                f"Claim {label}: verification must be an object.",
            )
            continue

        origin = claim.get("origin_system")
        verifier = claim.get("verifier_system")
        verification_verifier = verification.get("verifier_system")
        status = claim.get("evidence_status")
        method = verification.get("method")
        independent = verification.get("independent")

        if verifier != verification_verifier:
            add(
                "CLAIM-VERIFIER-MISMATCH",
                f"{base}.verification.verifier_system",
                f"Claim {label}: claim and verification verifier_system values must match.",
            )

        if status == "independently_validated":
            if origin == verifier:
                add(
                    "CLAIM-SELF-CERTIFICATION",
                    f"{base}.origin_system",
                    f"Claim {label}: independent validation requires a verifier distinct from the origin system.",
                )
            if independent is not True:
                add(
                    "CLAIM-INDEPENDENCE-REQUIRED",
                    f"{base}.verification.independent",
                    f"Claim {label}: independently_validated requires independent=true.",
                )
            if method in NON_INDEPENDENT_METHODS:
                add(
                    "CLAIM-METHOD-NOT-INDEPENDENT",
                    f"{base}.verification.method",
                    f"Claim {label}: {method} cannot support independently_validated status.",
                )
            evidence = claim.get("evidence")
            if not isinstance(evidence, list) or not evidence:
                add(
                    "CLAIM-INDEPENDENT-EVIDENCE-REQUIRED",
                    f"{base}.evidence",
                    f"Claim {label}: independently_validated requires at least one evidence record.",
                )

        if method in HASH_ONLY_METHODS:
            if status == "independently_validated":
                add(
                    "CLAIM-HASH-NON-PROMOTION",
                    f"{base}.evidence_status",
                    f"Claim {label}: hash/signature-only verification cannot establish independent validation.",
                )
            if independent is not False:
                add(
                    "CLAIM-HASH-NOT-INDEPENDENT",
                    f"{base}.verification.independent",
                    f"Claim {label}: hash/signature-only verification must set independent=false.",
                )
            anti_promotion = claim.get("anti_promotion")
            reason = (
                anti_promotion.get("promotion_block_reason")
                if isinstance(anti_promotion, dict)
                else None
            )
            if not isinstance(reason, str) or not reason.strip():
                add(
                    "CLAIM-HASH-BLOCK-REASON",
                    f"{base}.anti_promotion.promotion_block_reason",
                    f"Claim {label}: hash/signature-only verification requires an explicit promotion block reason.",
                )

        if method in {"internal_consistency_check", "not_verified"}:
            if independent is not False:
                add(
                    "CLAIM-NONINDEPENDENT-METHOD-FLAG",
                    f"{base}.verification.independent",
                    f"Claim {label}: {method} must set independent=false.",
                )

        evidence = claim.get("evidence")
        evidence_ids = set()
        if isinstance(evidence, list):
            for evidence_index, item in enumerate(evidence):
                if isinstance(item, dict):
                    evidence_id = item.get("evidence_id")
                    if isinstance(evidence_id, str) and evidence_id:
                        if evidence_id in evidence_ids:
                            add(
                                "CLAIM-DUPLICATE-EVIDENCE-ID",
                                f"{base}.evidence[{evidence_index}].evidence_id",
                                f"Claim {label}: evidence_id {evidence_id!r} is duplicated.",
                            )
                        evidence_ids.add(evidence_id)

        checks = verification.get("checks")
        if isinstance(checks, list):
            for check_index, check in enumerate(checks):
                if not isinstance(check, dict):
                    continue
                refs = check.get("evidence_ids", [])
                if not isinstance(refs, list):
                    continue
                for ref_index, evidence_id in enumerate(refs):
                    if evidence_id not in evidence_ids:
                        add(
                            "CLAIM-CHECK-EVIDENCE-REFERENCE",
                            f"{base}.verification.checks[{check_index}].evidence_ids[{ref_index}]",
                            f"Claim {label}: verification check references unknown evidence_id {evidence_id!r}.",
                        )

    return violations


def semantic_gate_report(ledger: Any) -> dict[str, Any]:
    """Return a non-authorizing report; successful checks remain a HOLD."""
    violations = validate_claim_ledger_semantics(ledger)
    passed = not violations
    return {
        "gate": "claim-ledger-semantic",
        "checks_passed": passed,
        "disposition": "HOLD",
        "conformance_level": None,
        "violations": violations,
        "limitations": [
            "Checks only declared cross-field relationships and evidence references.",
            "Does not authenticate verifier identity, reviewer authority, or key ownership.",
            "Does not establish empirical truth, evidence sufficiency, or independent corroboration.",
            "A passing report grants no promotion, release, or governance authority.",
        ],
    }
