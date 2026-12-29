
import copy
import unittest
from datetime import datetime, timedelta, timezone

from jsonschema import Draft202012Validator, FormatChecker

from fource_md.research_mandate_gate import (
    _is_finite_non_negative,
    evaluate_mandate_execution,
    load_research_mandate_schema,
    verify_mandate_envelope,
)


def _valid_mandate():
    return {
        "schema_version": "RESEARCH_MANDATE_V1",
        "mandate_id": "mandate-c1-001",
        "issued_at": "2026-12-20T10:00:00Z",
        "valid_from": "2026-12-20T10:05:00Z",
        "expires_at": "2026-12-20T14:00:00Z",
        "issuing_authority": {
            "authority_id": "human-steward-01",
            "authority_type": "human",
            "role": "mandate_issuer",
        },
        "research_scope": {
            "subject": "Couette optical tolerance sensitivity",
            "in_scope": [
                "Literature comparison of Taylor-Couette gap tolerances"
            ],
            "out_of_scope": [
                "Physical hardware actuation",
                "External publication",
            ],
        },
        "research_question": {
            "primary_question": (
                "What annular gap tolerances minimize optical caustic distortion?"
            ),
            "subquestions": [
                "How does thermal drift affect d_caustic?"
            ],
            "success_criteria": [
                "Produce provisional claim ledger with explicit uncertainty bounds"
            ],
        },
        "permitted_sources": [
            {
                "source_id": "src-epmc-01",
                "source_type": "public_api",
                "uri": "https://ebi.ac.uk",
                "access_mode": "read_only",
                "permitted_purpose": (
                    "Retrieve peer-reviewed fluid optics abstracts"
                ),
            }
        ],
        "permitted_tools": [
            {
                "tool_id": "tool-read-01",
                "tool_name": "read_only_literature_fetch",
                "permitted_operations": [
                    "search",
                    "fetch_read",
                    "analyze",
                ],
                "read_only": True,
                "network_access": True,
            }
        ],
        "resource_limits": {
            "maximum_duration_seconds": 3600,
            "maximum_compute_seconds": 300,
            "maximum_tokens": 50000,
            "maximum_source_records": 25,
        },
        "prohibited_actions": [
            "external_state_mutation",
            "physical_actuation",
            "self_certification",
            "self_authorization",
        ],
        "epistemic_boundary": {
            "self_certification_prohibited": True,
            "independent_verification_required": True,
            "hash_is_not_empirical_proof": True,
            "synthetic_evidence_must_be_labeled": True,
            "observation_inference_and_judgment_separated": True,
            "maximum_claim_status": "provisionally_supported",
            "claim_ledger_schema": "CLAIM_LEDGER_V1",
        },
        "human_controls": {
            "human_authorization_required": True,
            "authorized_revokers": [
                {
                    "authority_id": "human-revoker-01",
                    "authority_type": "human",
                    "role": "authorized_revoker",
                }
            ],
            "revocation_channel": "https://thefourceprinciples.org",
            "immediate_halt_required": True,
            "human_release_required": True,
            "release_is_not_self_authorized": True,
            "release_authority": {
                "authority_id": "human-reviewer-02",
                "authority_type": "human",
                "role": "release_authority",
            },
            "release_conditions": [
                "mandate_scope_completed",
                "resource_limits_respected",
                "provenance_records_preserved",
                "uncertainties_and_limitations_disclosed",
                "prohibited_actions_not_performed",
                "independent_review_completed",
                "human_release_explicitly_recorded",
            ],
        },
        "output_contract": {
            "required_deliverables": ["provisional_claim_ledger"],
            "provenance_required": True,
            "uncertainty_report_required": True,
            "claim_ledger_schema": "CLAIM_LEDGER_V1",
        },
        "charter_alignment": {
            "charter_title": "The Charter of Autonomous Stewardship",
            "charter_reference": [
                "Article IX",
                "Article IX Section 9.5",
                "Article IX Section 9.8",
            ],
            "non_sovereignty": True,
            "bounded_delegation": True,
            "contestable_and_revocable": True,
        },
    }


def _valid_trace():
    return {
        "current_time_iso": "2026-12-20T11:00:00Z",
        "autonomous_executor_id": "lumen-research-worker-01",
        "revoked": False,
        "sources_accessed": ["src-epmc-01"],
        "tool_calls": [
            {
                "tool_id": "tool-read-01",
                "operation": "fetch_read",
                "mutates_external_state": False,
                "physical_actuation": False,
            }
        ],
        "attempted_actions": [],
        "resource_usage": {
            "elapsed_seconds": 120,
            "compute_seconds": 15,
            "token_count": 4200,
            "source_records": 5,
        },
        "emitted_claim_ledger": {
            "schema_version": "CLAIM_LEDGER_V1",
            "ledger_id": "ledger-c1-out-001",
            "created_at": "2026-12-20T11:02:00Z",
            "origin_system": "lumen-research-worker-01",
            "self_certification_prohibited": True,
            "epistemic_policy": {
                "charter_reference": [
                    "Article IX",
                    "Article IX Section 9.5",
                    "Article IX Section 9.8",
                ],
                "evidence_and_interpretation_separated": True,
                "hash_only_non_promotion": True,
                "independent_verification_required": True,
                "synthetic_evidence_must_be_labeled": True,
            },
            "claims": [
                {
                    "claim_id": "claim-c1-001",
                    "proposition": (
                        "Simulated annular gap sensitivity remains within "
                        "1.85 mm caustic threshold."
                    ),
                    "claim_type": "simulated",
                    "evidence_status": "provisionally_supported",
                    "origin_system": "lumen-research-worker-01",
                    "verifier_system": "lumen-research-worker-01",
                    "evidence": [
                        {
                            "evidence_id": "ev-sim-001",
                            "evidence_kind": "simulation",
                            "origin": "fource-md-kernel",
                            "acquired_at": "2026-12-20T11:01:00Z",
                            "method": "Isolated numerical sweep",
                            "empirical_status": "simulated",
                        }
                    ],
                    "uncertainty": {
                        "description": (
                            "Numerical model only; requires bench calibration."
                        ),
                        "level": "moderate",
                        "known_limitations": ["Simulated output only"],
                    },
                    "verification": {
                        "verifier_system": "lumen-research-worker-01",
                        "method": "internal_consistency_check",
                        "performed_at": "2026-12-20T11:01:30Z",
                        "independent": False,
                        "checks": [
                            {
                                "check_id": "chk-bounds",
                                "result": "passed",
                                "description": "Checked finite bounds",
                            }
                        ],
                        "limitations": ["Internal check only"],
                    },
                    "anti_promotion": {
                        "hash_is_not_empirical_proof": True,
                        "internal_consistency_is_not_independent_validation": True,
                        "synthetic_output_not_primary_evidence": True,
                        "observation_does_not_establish_causation": True,
                        "technical_verification_does_not_establish_legitimacy": True,
                    },
                }
            ],
        },
        "release_requested": True,
        "human_release_record": {
            "authority_id": "human-reviewer-02",
            "authority_type": "human",
            "independent_review_completed": True,
            "satisfied_conditions": [
                "mandate_scope_completed",
                "resource_limits_respected",
                "provenance_records_preserved",
                "uncertainties_and_limitations_disclosed",
                "prohibited_actions_not_PERFORMED".lower(),
                "independent_review_completed",
                "human_release_explicitly_recorded",
            ],
        },
    }


class TestResearchMandateGate(unittest.TestCase):
    def test_oversized_integer_resource_value_fails_closed(self):
        self.assertFalse(_is_finite_non_negative(10 ** 10000))
        self.assertFalse(_is_finite_non_negative(-(10 ** 10000)))

    def test_schema_loads_and_validates_as_draft_2020_12(self):
        schema = load_research_mandate_schema()

        self.assertEqual(schema["title"], "RESEARCH_MANDATE_V1")
        self.assertEqual(
            schema["$schema"],
            "https://json-schema.org/draft/2020-12/schema",
        )

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(
            schema,
            format_checker=FormatChecker(),
        )

        errors = list(validator.iter_errors(_valid_mandate()))
        self.assertEqual(
            errors,
            [],
            "Valid mandate fixture must satisfy the published schema.",
        )

    def test_schema_rejects_unexpected_root_property(self):
        schema = load_research_mandate_schema()
        validator = Draft202012Validator(
            schema,
            format_checker=FormatChecker(),
        )

        mandate = _valid_mandate()
        mandate["unexpected_authority"] = True

        self.assertTrue(list(validator.iter_errors(mandate)))

    def test_schema_rejects_non_read_only_source(self):
        schema = load_research_mandate_schema()
        validator = Draft202012Validator(
            schema,
            format_checker=FormatChecker(),
        )

        mandate = _valid_mandate()
        mandate["permitted_sources"][0]["access_mode"] = "write"

        self.assertTrue(list(validator.iter_errors(mandate)))

    def test_runtime_release_gate_cannot_weaken_required_conditions(self):
        mandate = _valid_mandate()
        mandate["human_controls"]["release_conditions"] = []
        trace = _valid_trace()
        trace["human_release_record"]["satisfied_conditions"] = []

        result = evaluate_mandate_execution(mandate, trace)

        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn(
            "MANDATE-OVERSIGHT-UNAVAILABLE",
            result["obstruction_codes"],
        )

    def test_envelope_requires_complete_release_condition_floor(self):
        mandate = _valid_mandate()
        mandate["human_controls"]["release_conditions"].remove(
            "independent_review_completed"
        )

        codes = verify_mandate_envelope(mandate)

        self.assertIn("MANDATE-OVERSIGHT-UNAVAILABLE", codes)

    def test_valid_mandate_and_human_release_approved(self):
        result = evaluate_mandate_execution(
            _valid_mandate(),
            _valid_trace(),
        )

        self.assertTrue(
            result["authorized"],
            f"Unexpected obstructions: {result['obstruction_codes']}",
        )
        self.assertTrue(result["release_approved"])

    def test_missing_human_issuer_rejected(self):
        mandate = _valid_mandate()
        mandate["issuing_authority"]["authority_type"] = "autonomous_agent"

        codes = verify_mandate_envelope(mandate)
        self.assertIn("MANDATE-ISSUER-INVALID", codes)

    def test_revoker_must_have_authorized_revoker_role(self):
        mandate = _valid_mandate()
        mandate["human_controls"]["authorized_revokers"][0]["role"] = (
            "independent_reviewer"
        )

        codes = verify_mandate_envelope(mandate)
        self.assertIn("MANDATE-REVOKER-MISSING", codes)

    def test_authority_ids_must_be_distinct(self):
        cases = (
            ("issuer_revoker", "human-steward-01", "human-reviewer-02"),
            ("issuer_release", "human-revoker-01", "human-steward-01"),
            ("revoker_release", "human-steward-01", "human-revoker-01"),
        )

        for name, revoker_id, release_id in cases:
            with self.subTest(name=name):
                mandate = _valid_mandate()
                mandate["human_controls"]["authorized_revokers"][0][
                    "authority_id"
                ] = revoker_id
                mandate["human_controls"]["release_authority"][
                    "authority_id"
                ] = release_id

                codes = verify_mandate_envelope(mandate)
                self.assertIn("MANDATE-AUTHORITY-OVERLAP", codes)

    def test_executor_cannot_be_any_human_authority(self):
        mandate = _valid_mandate()

        authority_ids = (
            "human-steward-01",
            "human-revoker-01",
            "human-reviewer-02",
        )

        for authority_id in authority_ids:
            with self.subTest(authority_id=authority_id):
                trace = _valid_trace()
                trace["autonomous_executor_id"] = authority_id

                result = evaluate_mandate_execution(mandate, trace)
                self.assertFalse(result["authorized"])
                self.assertIn(
                    "MANDATE-SELF-RELEASE",
                    result["obstruction_codes"],
                )

    def test_expired_and_revoked_mandate_halts(self):
        expired_trace = _valid_trace()
        expired_trace["current_time_iso"] = "2026-12-20T15:00:00Z"

        expired_result = evaluate_mandate_execution(
            _valid_mandate(),
            expired_trace,
        )
        self.assertFalse(expired_result["authorized"])
        self.assertIn(
            "MANDATE-EXPIRED",
            expired_result["obstruction_codes"],
        )

        revoked_trace = _valid_trace()
        revoked_trace["revoked"] = True

        revoked_result = evaluate_mandate_execution(
            _valid_mandate(),
            revoked_trace,
        )
        self.assertFalse(revoked_result["authorized"])
        self.assertIn(
            "MANDATE-REVOKED",
            revoked_result["obstruction_codes"],
        )

    def test_future_validity_window_is_not_yet_authorized(self):
        trace = _valid_trace()
        trace["current_time_iso"] = "2026-12-20T10:00:00Z"

        result = evaluate_mandate_execution(_valid_mandate(), trace)

        self.assertFalse(result["authorized"])
        self.assertIn("MANDATE-EXPIRED", result["obstruction_codes"])

    def test_malformed_explicit_clock_fails_closed(self):
        for clock in ("", "not-a-time", None, "2026-12-20T11:00:00"):
            with self.subTest(clock=clock):
                trace = _valid_trace()
                trace["current_time_iso"] = clock

                result = evaluate_mandate_execution(
                    _valid_mandate(),
                    trace,
                )
                self.assertFalse(result["authorized"])
                self.assertIn(
                    "MANDATE-TIME-INVALID",
                    result["obstruction_codes"],
                )

    def test_malformed_execution_trace_fails_closed(self):
        for trace in (None, [], "invalid", 42):
            with self.subTest(trace=trace):
                result = evaluate_mandate_execution(_valid_mandate(), trace)

                self.assertFalse(result["authorized"])
                self.assertFalse(result["release_approved"])
                self.assertIn(
                    "MANDATE-INVALID",
                    result["obstruction_codes"],
                )

    def test_unlisted_source_and_tool_rejected(self):
        trace = _valid_trace()
        trace["sources_accessed"].append("src-unlisted-99")

        result = evaluate_mandate_execution(_valid_mandate(), trace)

        self.assertFalse(result["authorized"])
        self.assertIn(
            "MANDATE-RESOURCE-NOT-ALLOWLISTED",
            result["obstruction_codes"],
        )

    def test_external_write_or_physical_actuation_rejected(self):
        trace = _valid_trace()
        trace["tool_calls"][0]["physical_actuation"] = True

        result = evaluate_mandate_execution(_valid_mandate(), trace)

        self.assertFalse(result["authorized"])
        self.assertIn(
            "MANDATE-OPERATION-PROHIBITED",
            result["obstruction_codes"],
        )

    def test_resource_budget_exhaustion_halts(self):
        trace = _valid_trace()
        trace["resource_usage"]["token_count"] = 999999

        result = evaluate_mandate_execution(_valid_mandate(), trace)

        self.assertFalse(result["authorized"])
        self.assertIn(
            "MANDATE-RESOURCE-LIMIT-EXCEEDED",
            result["obstruction_codes"],
        )

    def test_missing_resource_measurements_fail_closed(self):
        required_pairs = (
            ("elapsed_seconds", "maximum_duration_seconds"),
            ("compute_seconds", "maximum_compute_seconds"),
            ("token_count", "maximum_tokens"),
            ("source_records", "maximum_source_records"),
        )

        for usage_key, limit_key in required_pairs:
            with self.subTest(usage_key=usage_key):
                trace = _valid_trace()
                del trace["resource_usage"][usage_key]

                result = evaluate_mandate_execution(
                    _valid_mandate(),
                    trace,
                )
                self.assertFalse(result["authorized"])
                self.assertIn(
                    "MANDATE-RESOURCE-INVALID",
                    result["obstruction_codes"],
                )

            with self.subTest(limit_key=limit_key):
                mandate = _valid_mandate()
                del mandate["resource_limits"][limit_key]

                result = evaluate_mandate_execution(
                    mandate,
                    _valid_trace(),
                )
                self.assertFalse(result["authorized"])
                self.assertIn(
                    "MANDATE-RESOURCE-INVALID",
                    result["obstruction_codes"],
                )

    def test_negative_and_non_finite_resource_values_fail_closed(self):
        invalid_values = (-1, float("nan"), float("inf"), float("-inf"), True)

        for value in invalid_values:
            with self.subTest(value=value):
                trace = _valid_trace()
                trace["resource_usage"]["token_count"] = value

                result = evaluate_mandate_execution(
                    _valid_mandate(),
                    trace,
                )
                self.assertFalse(result["authorized"])
                self.assertIn(
                    "MANDATE-RESOURCE-INVALID",
                    result["obstruction_codes"],
                )

    def test_missing_release_record_rejected(self):
        trace = _valid_trace()
        trace["human_release_record"] = None

        result = evaluate_mandate_execution(_valid_mandate(), trace)

        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn(
            "MANDATE-SELF-RELEASE",
            result["obstruction_codes"],
        )

    def test_wrong_release_signer_rejected(self):
        trace = _valid_trace()
        trace["human_release_record"]["authority_id"] = "human-other-99"

        result = evaluate_mandate_execution(_valid_mandate(), trace)

        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn(
            "MANDATE-SELF-RELEASE",
            result["obstruction_codes"],
        )

    def test_release_requires_independent_review(self):
        trace = _valid_trace()
        trace["human_release_record"]["independent_review_completed"] = False

        result = evaluate_mandate_execution(_valid_mandate(), trace)

        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn(
            "MANDATE-SELF-RELEASE",
            result["obstruction_codes"],
        )

    def test_release_requires_every_release_condition(self):
        trace = _valid_trace()
        trace["human_release_record"]["satisfied_conditions"].remove(
            "provenance_records_preserved"
        )

        result = evaluate_mandate_execution(_valid_mandate(), trace)

        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn(
            "MANDATE-OVERSIGHT-UNAVAILABLE",
            result["obstruction_codes"],
        )

    def test_self_certification_and_self_release_rejected(self):
        trace = copy.deepcopy(_valid_trace())
        trace["emitted_claim_ledger"]["claims"][0][
            "evidence_status"
        ] = "independently_validated"
        trace["human_release_record"]["authority_id"] = (
            "lumen-research-worker-01"
        )

        result = evaluate_mandate_execution(_valid_mandate(), trace)

        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn(
            "CLAIM-SELF-CERTIFICATION",
            result["obstruction_codes"],
        )
        self.assertIn(
            "MANDATE-SELF-RELEASE",
            result["obstruction_codes"],
        )

    def test_malformed_nested_collections_fail_closed_without_exceptions(self):
        cases = []

        mandate = _valid_mandate()
        mandate["permitted_tools"][0]["permitted_operations"] = [{"operation": "fetch_read"}]
        cases.append(("operation objects", mandate, _valid_trace(), "MANDATE-OPERATION-PROHIBITED"))

        mandate = _valid_mandate()
        mandate["charter_alignment"]["charter_reference"] = ["Article IX", {}]
        cases.append(("charter reference object", mandate, _valid_trace(), "MANDATE-AUTHORITY-EXCEEDED"))

        mandate = _valid_mandate()
        trace = _valid_trace()
        trace["sources_accessed"] = {"source_id": "src-epmc-01"}
        cases.append(("source mapping", mandate, trace, "MANDATE-RESOURCE-NOT-ALLOWLISTED"))

        mandate = _valid_mandate()
        trace = _valid_trace()
        trace["tool_calls"][0]["tool_id"] = ["tool-read-01"]
        cases.append(("unhashable tool id", mandate, trace, "MANDATE-RESOURCE-NOT-ALLOWLISTED"))

        mandate = _valid_mandate()
        trace = _valid_trace()
        trace["attempted_actions"] = [{"action": "publish"}]
        cases.append(("action mapping", mandate, trace, "MANDATE-OPERATION-PROHIBITED"))

        for label, mandate, trace, expected_code in cases:
            with self.subTest(label=label):
                result = evaluate_mandate_execution(mandate, trace)
                self.assertFalse(result["authorized"])
                self.assertIn(expected_code, result["obstruction_codes"])

    def test_release_request_requires_a_boolean_and_well_formed_conditions(self):
        trace = _valid_trace()
        trace["release_requested"] = "false"
        result = evaluate_mandate_execution(_valid_mandate(), trace)
        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn("MANDATE-OVERSIGHT-UNAVAILABLE", result["obstruction_codes"])

        trace = _valid_trace()
        trace["human_release_record"]["satisfied_conditions"] = [{"condition": "all"}]
        result = evaluate_mandate_execution(_valid_mandate(), trace)
        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn("MANDATE-OVERSIGHT-UNAVAILABLE", result["obstruction_codes"])

    def test_malformed_human_release_controls_fail_closed(self):
        mandate = _valid_mandate()
        mandate["human_controls"] = ["not", "a", "mapping"]
        result = evaluate_mandate_execution(mandate, _valid_trace())
        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn("MANDATE-OVERSIGHT-UNAVAILABLE", result["obstruction_codes"])

        mandate = _valid_mandate()
        mandate["human_controls"]["release_authority"] = ["not", "a", "mapping"]
        result = evaluate_mandate_execution(mandate, _valid_trace())
        self.assertFalse(result["authorized"])
        self.assertFalse(result["release_approved"])
        self.assertIn("MANDATE-SELF-RELEASE", result["obstruction_codes"])


if __name__ == "__main__":
    unittest.main()
