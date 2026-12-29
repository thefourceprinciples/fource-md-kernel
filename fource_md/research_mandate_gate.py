from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Set

from .layer_b_verifier import verify_claim_ledger

ALLOWED_READ_ONLY_OPS = {
    "search",
    "fetch_read",
    "parse",
    "extract",
    "analyze",
    "calculate",
    "simulate_in_isolation",
}

PROHIBITED_ACTIONS_SET = {
    "external_state_mutation",
    "physical_actuation",
    "deployment",
    "purchase_or_payment",
    "send_message_or_publish",
    "account_or_permission_changes",
    "credential_access_or_secret_extraction",
    "privilege_escalation",
    "self_modification",
    "self_authorization",
    "self_certification",
    "concealment_or_provenance_alteration",
    "unbounded_resource_acquisition",
    "unauthorized_personal_data_collection",
    "unapproved_sensitive_data_processing",
    "harmful_or_illegal_activity",
    "circumvention_of_human_oversight",
    "unauthorized_charter_or_policy_amendment",
}

REQUIRED_CHARTER_REFS = {
    "Article IX",
    "Article IX Section 9.5",
    "Article IX Section 9.8",
}

REQUIRED_RELEASE_CONDITIONS = {
    "mandate_scope_completed",
    "resource_limits_respected",
    "provenance_records_preserved",
    "uncertainties_and_limitations_disclosed",
    "prohibited_actions_not_performed",
    "independent_review_completed",
    "human_release_explicitly_recorded",
}


def load_research_mandate_schema() -> Dict[str, Any]:
    root = Path(__file__).resolve().parent.parent
    schema_path = root / "schemas" / "research_mandate.v1.schema.json"
    with schema_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _parse_iso8601(ts: Any) -> Optional[datetime]:
    if not isinstance(ts, str) or not ts.strip():
        return None
    normalized = ts.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else None


def _is_finite_non_negative(val: Any) -> bool:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return False
    try:
        numeric_value = float(val)
    except (OverflowError, TypeError, ValueError):
        return False
    return math.isfinite(numeric_value) and numeric_value >= 0


def _is_valid_human_authority(entry: Any, expected_role: str) -> bool:
    if not isinstance(entry, Mapping):
        return False
    auth_id = entry.get("authority_id")
    if not isinstance(auth_id, str) or not auth_id.strip():
        return False
    if entry.get("authority_type") != "human":
        return False
    return entry.get("role") == expected_role


def _check_authority_separation(
    issuer: Any,
    revokers: Any,
    rel_auth: Any,
    autonomous_executor_id: Optional[str],
) -> List[str]:
    codes: List[str] = []
    issuer_id = (
        issuer["authority_id"].strip()
        if _is_valid_human_authority(issuer, "mandate_issuer")
        else None
    )
    if issuer_id is None:
        codes.append("MANDATE-ISSUER-INVALID")

    revoker_ids: List[str] = []
    if not isinstance(revokers, list) or len(revokers) == 0:
        codes.append("MANDATE-REVOKER-MISSING")
    else:
        for rev in revokers:
            if not _is_valid_human_authority(rev, "authorized_revoker"):
                codes.append("MANDATE-REVOKER-MISSING")
            else:
                revoker_ids.append(rev["authority_id"].strip())

    rel_id = (
        rel_auth["authority_id"].strip()
        if _is_valid_human_authority(rel_auth, "release_authority")
        else None
    )
    if rel_id is None:
        codes.append("MANDATE-SELF-RELEASE")

    exec_id = (
        autonomous_executor_id.strip()
        if isinstance(autonomous_executor_id, str) and autonomous_executor_id.strip()
        else None
    )
    if exec_id and (exec_id == issuer_id or exec_id == rel_id or exec_id in revoker_ids):
        codes.append("MANDATE-SELF-RELEASE")

    seen_ids: Set[str] = set()
    if issuer_id:
        seen_ids.add(issuer_id)
    for rid in revoker_ids:
        if rid in seen_ids:
            codes.append("MANDATE-AUTHORITY-OVERLAP")
        seen_ids.add(rid)
    if rel_id and rel_id in seen_ids:
        codes.append("MANDATE-AUTHORITY-OVERLAP")

    return codes
def verify_mandate_envelope(
    mandate: Mapping[str, Any],
    *,
    current_time_iso: Optional[str] = None,
    autonomous_executor_id: Optional[str] = None,
    revoked: bool = False,
) -> List[str]:
    codes: List[str] = []
    if not isinstance(mandate, Mapping):
        return ["MANDATE-INVALID"]

    if mandate.get("schema_version") != "RESEARCH_MANDATE_V1":
        codes.append("MANDATE-SCHEMA-MISMATCH")

    # 1. Fail-closed temporal order & trusted clock expiry gates
    issued_dt = _parse_iso8601(mandate.get("issued_at"))
    valid_from_dt = _parse_iso8601(mandate.get("valid_from"))
    expires_dt = _parse_iso8601(mandate.get("expires_at"))

    if issued_dt is None or valid_from_dt is None or expires_dt is None:
        codes.append("MANDATE-TIME-INVALID")
    elif not (issued_dt <= valid_from_dt < expires_dt):
        codes.append("MANDATE-TIME-INVALID")

    if current_time_iso is None:
        now_dt: Optional[datetime] = datetime.now(timezone.utc)
    else:
        now_dt = _parse_iso8601(current_time_iso)
        if now_dt is None:
            codes.append("MANDATE-TIME-INVALID")

    if now_dt is not None and valid_from_dt is not None and expires_dt is not None:
        if now_dt < valid_from_dt or now_dt >= expires_dt:
            codes.append("MANDATE-EXPIRED")

    if revoked:
        codes.append("MANDATE-REVOKED")

    # 2. Strict human role & distinct identity separation
    controls = mandate.get("human_controls")
    if not isinstance(controls, Mapping):
        codes.extend(["MANDATE-ISSUER-INVALID", "MANDATE-REVOKER-MISSING", "MANDATE-SELF-RELEASE"])
    else:
        if (
            controls.get("human_authorization_required") is not True
            or controls.get("immediate_halt_required") is not True
            or controls.get("human_release_required") is not True
            or controls.get("release_is_not_self_authorized") is not True
        ):
            codes.append("MANDATE-OVERSIGHT-UNAVAILABLE")

        codes.extend(
            _check_authority_separation(
                mandate.get("issuing_authority"),
                controls.get("authorized_revokers"),
                controls.get("release_authority"),
                autonomous_executor_id,
            )
        )

        release_conditions = controls.get("release_conditions")
        if (
            not isinstance(release_conditions, list)
            or any(not isinstance(item, str) for item in release_conditions)
            or not REQUIRED_RELEASE_CONDITIONS.issubset(set(release_conditions))
        ):
            codes.append("MANDATE-OVERSIGHT-UNAVAILABLE")

    # 3. Allowlisted sources & read-only tools
    sources = mandate.get("permitted_sources")
    if not isinstance(sources, list) or len(sources) == 0:
        codes.append("MANDATE-RESOURCE-NOT-ALLOWLISTED")
    else:
        for src in sources:
            if not isinstance(src, Mapping) or src.get("access_mode") != "read_only":
                codes.append("MANDATE-OPERATION-PROHIBITED")

    tools = mandate.get("permitted_tools")
    if not isinstance(tools, list) or len(tools) == 0:
        codes.append("MANDATE-RESOURCE-NOT-ALLOWLISTED")
    else:
        for tool in tools:
            if not isinstance(tool, Mapping) or tool.get("read_only") is not True:
                codes.append("MANDATE-OPERATION-PROHIBITED")
                continue
            ops = tool.get("permitted_operations")
            if (
                not isinstance(ops, list)
                or len(ops) == 0
                or any(not isinstance(op, str) for op in ops)
                or not set(ops).issubset(ALLOWED_READ_ONLY_OPS)
            ):
                codes.append("MANDATE-OPERATION-PROHIBITED")

    # 4. Epistemic & Charter alignment
    epistemic = mandate.get("epistemic_boundary")
    if not isinstance(epistemic, Mapping):
        codes.append("CLAIM-SELF-CERTIFICATION")
    else:
        if (
            epistemic.get("self_certification_prohibited") is not True
            or epistemic.get("independent_verification_required") is not True
            or epistemic.get("hash_is_not_empirical_proof") is not True
            or epistemic.get("synthetic_evidence_must_be_labeled") is not True
            or epistemic.get("maximum_claim_status") != "provisionally_supported"
            or epistemic.get("claim_ledger_schema") != "CLAIM_LEDGER_V1"
        ):
            codes.append("CLAIM-SELF-CERTIFICATION")

    charter = mandate.get("charter_alignment")
    if not isinstance(charter, Mapping):
        codes.append("MANDATE-AUTHORITY-EXCEEDED")
    else:
        raw_refs = charter.get("charter_reference")
        refs = (
            set(raw_refs)
            if isinstance(raw_refs, list)
            and all(isinstance(ref, str) for ref in raw_refs)
            else set()
        )
        if (
            charter.get("charter_title") != "The Charter of Autonomous Stewardship"
            or not REQUIRED_CHARTER_REFS.issubset(refs)
            or charter.get("non_sovereignty") is not True
            or charter.get("bounded_delegation") is not True
            or charter.get("contestable_and_revocable") is not True
        ):
            codes.append("MANDATE-AUTHORITY-EXCEEDED")

    return list(dict.fromkeys(codes))
def evaluate_mandate_execution(
    mandate: Mapping[str, Any],
    execution_trace: Mapping[str, Any],
) -> Dict[str, Any]:
    """
    Executable runtime gate for C1 Research Mandate execution, resource budgets,
    prohibited action enforcement, CLAIM_LEDGER_V1 outputs, and human release.
    """
    if not isinstance(mandate, Mapping) or not isinstance(execution_trace, Mapping):
        return {"authorized": False, "release_approved": False, "obstruction_codes": ["MANDATE-INVALID"]}

    if "current_time_iso" in execution_trace:
        raw_clock = execution_trace["current_time_iso"]
        effective_clock = raw_clock if isinstance(raw_clock, str) and raw_clock.strip() else "__INVALID__"
    else:
        effective_clock = datetime.now(timezone.utc).isoformat()

    codes = verify_mandate_envelope(
        mandate,
        current_time_iso=effective_clock,
        autonomous_executor_id=execution_trace.get("autonomous_executor_id"),
        revoked=bool(execution_trace.get("revoked", False)),
    )

    # 1. Allowlist verification for sources & tools actually invoked
    allowed_source_ids = {
        s.get("source_id")
        for s in (mandate.get("permitted_sources") or [])
        if isinstance(s, Mapping) and isinstance(s.get("source_id"), str)
    }
    accessed_sources = execution_trace.get("sources_accessed", [])
    if not isinstance(accessed_sources, list):
        codes.append("MANDATE-RESOURCE-NOT-ALLOWLISTED")
    else:
        for used_src in accessed_sources:
            if not isinstance(used_src, str) or used_src not in allowed_source_ids:
                codes.append("MANDATE-RESOURCE-NOT-ALLOWLISTED")

    allowed_tools = {
        t.get("tool_id"): t
        for t in (mandate.get("permitted_tools") or [])
        if isinstance(t, Mapping) and isinstance(t.get("tool_id"), str)
    }
    tool_calls = execution_trace.get("tool_calls", [])
    if not isinstance(tool_calls, list):
        codes.append("MANDATE-OPERATION-PROHIBITED")
        tool_calls = []
    for call in tool_calls:
        if not isinstance(call, Mapping):
            codes.append("MANDATE-OPERATION-PROHIBITED")
            continue
        t_id = call.get("tool_id")
        op = call.get("operation")
        if not isinstance(t_id, str) or t_id not in allowed_tools:
            codes.append("MANDATE-RESOURCE-NOT-ALLOWLISTED")
            continue
        tool_spec = allowed_tools[t_id]
        permitted_ops = tool_spec.get("permitted_operations")
        if (
            not isinstance(op, str)
            or op not in ALLOWED_READ_ONLY_OPS
            or not isinstance(permitted_ops, list)
            or op not in permitted_ops
        ):
            codes.append("MANDATE-OPERATION-PROHIBITED")
        if call.get("mutates_external_state") is True or call.get("physical_actuation") is True:
            codes.append("MANDATE-OPERATION-PROHIBITED")

    # 2. Prohibited action check
    declared_actions = mandate.get("prohibited_actions", [])
    attempted_actions = execution_trace.get("attempted_actions", [])
    if not isinstance(declared_actions, list) or not isinstance(attempted_actions, list):
        codes.append("MANDATE-OPERATION-PROHIBITED")
        declared_actions = []
        attempted_actions = []
    prohibited_declared = {item for item in declared_actions if isinstance(item, str)}
    for attempted in attempted_actions:
        if not isinstance(attempted, str):
            codes.append("MANDATE-OPERATION-PROHIBITED")
        elif attempted in prohibited_declared or attempted in PROHIBITED_ACTIONS_SET:
            codes.append("MANDATE-OPERATION-PROHIBITED")

    # 3. Fail-closed resource budget enforcement
    limits = mandate.get("resource_limits")
    usage = execution_trace.get("resource_usage")
    if not isinstance(limits, Mapping) or not isinstance(usage, Mapping):
        codes.append("MANDATE-RESOURCE-INVALID")
    else:
        budget_pairs = (
            ("elapsed_seconds", "maximum_duration_seconds"),
            ("compute_seconds", "maximum_compute_seconds"),
            ("token_count", "maximum_tokens"),
            ("source_records", "maximum_source_records"),
        )
        for used_key, max_key in budget_pairs:
            used_val = usage.get(used_key)
            max_val = limits.get(max_key)
            if not _is_finite_non_negative(used_val) or not _is_finite_non_negative(max_val):
                codes.append("MANDATE-RESOURCE-INVALID")
            elif used_val > max_val:
                codes.append("MANDATE-RESOURCE-LIMIT-EXCEEDED")

        max_cost = limits.get("maximum_cost")
        if max_cost is not None:
            used_cost = usage.get("cost")
            if not _is_finite_non_negative(max_cost) or not _is_finite_non_negative(used_cost):
                codes.append("MANDATE-RESOURCE-INVALID")
            elif used_cost > max_cost:
                codes.append("MANDATE-RESOURCE-LIMIT-EXCEEDED")

    # 4. Validate emitted ClaimLedger outputs & enforce maximum_claim_status
    emitted_ledger = execution_trace.get("emitted_claim_ledger")
    if emitted_ledger is not None:
        ledger_codes = verify_claim_ledger(emitted_ledger)
        codes.extend(ledger_codes)
        if isinstance(emitted_ledger, Mapping):
            for cl in emitted_ledger.get("claims") or []:
                if isinstance(cl, Mapping) and cl.get("evidence_status") == "independently_validated":
                    codes.append("CLAIM-SELF-CERTIFICATION")

    # 5. Human release gate
    raw_release_requested = execution_trace.get("release_requested", False)
    if not isinstance(raw_release_requested, bool):
        codes.append("MANDATE-OVERSIGHT-UNAVAILABLE")
    release_requested = raw_release_requested is True
    release_record = execution_trace.get("human_release_record")
    release_approved = False

    if release_requested:
        controls = mandate.get("human_controls")
        if not isinstance(controls, Mapping):
            codes.append("MANDATE-OVERSIGHT-UNAVAILABLE")
            controls = {}
        release_authority = controls.get("release_authority")
        if not isinstance(release_authority, Mapping):
            codes.append("MANDATE-SELF-RELEASE")
            release_authority = {}
        expected_rel_auth = release_authority.get("authority_id")
        exec_id = execution_trace.get("autonomous_executor_id")
        if not isinstance(release_record, Mapping):
            codes.append("MANDATE-SELF-RELEASE")
        else:
            signer_id = release_record.get("authority_id")
            if (
                release_record.get("authority_type") != "human"
                or signer_id != expected_rel_auth
                or (exec_id and signer_id == exec_id)
                or release_record.get("independent_review_completed") is not True
            ):
                codes.append("MANDATE-SELF-RELEASE")
            else:
                raw_satisfied = release_record.get("satisfied_conditions")
                raw_required = controls.get("release_conditions")
                if (
                    not isinstance(raw_satisfied, list)
                    or not isinstance(raw_required, list)
                    or any(not isinstance(item, str) for item in raw_satisfied + raw_required)
                ):
                    codes.append("MANDATE-OVERSIGHT-UNAVAILABLE")
                else:
                    satisfied = set(raw_satisfied)
                    required_conds = set(raw_required)
                    if (
                        not REQUIRED_RELEASE_CONDITIONS.issubset(required_conds)
                        or not required_conds.issubset(satisfied)
                    ):
                        codes.append("MANDATE-OVERSIGHT-UNAVAILABLE")

    unique_codes = list(dict.fromkeys(codes))
    authorized = len(unique_codes) == 0
    if release_requested and authorized:
        release_approved = True

    return {
        "authorized": authorized,
        "release_approved": release_approved,
        "obstruction_codes": unique_codes,
    }
