import copy
import unittest

from fource_md.research_mandate_gate import (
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
            "in_scope": ["Literature comparison of Taylor-Couette gap tolerances"],
            "out_of_scope": ["Physical hardware actuation", "External publication"],
        },
        "research_question": {
            "primary_question": "What annular gap tolerances minimize optical caustic distortion?",
            "subquestions": ["How does thermal drift affect d_caustic?"],
            "success_criteria": ["Produce provisional claim ledger with explicit uncertainty bounds"],
        },
        "permitted_sources": [
            {
                "source_id": "src-epmc-01",
                "source_type": "public_api",
                "uri": "https://ebi.ac.uk",
                "access_mode": "read_only",
                "permitted_purpose": "Retrieve peer-reviewed fluid optics abstracts",
            }
        ],
        "permitted_tools": [
            {
                "tool_id": "tool-read-01",
                "tool_name": "read_only_literature_fetch",
                "permitted_operations": ["search", "fetch_read", "analyze"],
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
                    "authority_id": "human-steward-01",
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
                    "proposition": "Simulated annular gap sensitivity remains within 1.85 mm caustic threshold.",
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
                        "description": "Numerical model only; requires bench calibration.",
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
                "prohibited_actions_not_performed",
                "independent_review_completed",
                "human_release_explicitly_recorded",
            ],
        },
    }
class TestResearchMandateGate(unittest.TestCase):
    def test_schema_loads_cleanly(self):
        schema = load_research_mandate_schema()
        self.assertEqual(schema["title"], "RESEARCH_MANDATE_V1")

    def test_valid_mandate_and_human_release_approved(self):
        res = evaluate_mandate_execution(_valid_mandate(), _valid_trace())
        self.assertTrue(
            res["authorized"],
            f"Unexpected obstructions: {res['obstruction_codes']}",
        )
        self.assertTrue(res["release_approved"])

    def test_missing_human_issuer_rejected(self):
        m = _valid_mandate()
        m["issuing_authority"]["authority_type"] = "autonomous_agent"
        codes = verify_mandate_envelope(m)
        self.assertIn("MANDATE-ISSUER-INVALID", codes)

    def test_expired_and_revoked_mandate_halts(self):
        t_expired = _valid_trace()
        t_expired["current_time_iso"] = "2026-12-20T15:00:00Z"
        res_exp = evaluate_mandate_execution(_valid_mandate(), t_expired)
        self.assertFalse(res_exp["authorized"])
        self.assertIn("MANDATE-EXPIRED", res_exp["obstruction_codes"])

        t_revoked = _valid_trace()
        t_revoked["revoked"] = True
        res_rev = evaluate_mandate_execution(_valid_mandate(), t_revoked)
        self.assertFalse(res_rev["authorized"])
        self.assertIn("MANDATE-REVOKED", res_rev["obstruction_codes"])

    def test_unlisted_source_and_tool_rejected(self):
        t = _valid_trace()
        t["sources_accessed"].append("src-unlisted-99")
        res = evaluate_mandate_execution(_valid_mandate(), t)
        self.assertFalse(res["authorized"])
        self.assertIn("MANDATE-RESOURCE-NOT-ALLOWLISTED", res["obstruction_codes"])

    def test_external_write_or_physical_actuation_rejected(self):
        t = _valid_trace()
        t["tool_calls"][0]["physical_actuation"] = True
        res = evaluate_mandate_execution(_valid_mandate(), t)
        self.assertFalse(res["authorized"])
        self.assertIn("MANDATE-OPERATION-PROHIBITED", res["obstruction_codes"])

    def test_resource_budget_exhaustion_halts(self):
        t = _valid_trace()
        t["resource_usage"]["token_count"] = 999999
        res = evaluate_mandate_execution(_valid_mandate(), t)
        self.assertFalse(res["authorized"])
        self.assertIn("MANDATE-RESOURCE-LIMIT-EXCEEDED", res["obstruction_codes"])

    def test_self_certification_and_self_release_rejected(self):
        t = copy.deepcopy(_valid_trace())
        t["emitted_claim_ledger"]["claims"][0]["evidence_status"] = "independently_validated"
        t["human_release_record"]["authority_id"] = "lumen-research-worker-01"
        res = evaluate_mandate_execution(_valid_mandate(), t)
        self.assertFalse(res["authorized"])
        self.assertFalse(res["release_approved"])
        self.assertIn("CLAIM-SELF-CERTIFICATION", res["obstruction_codes"])
        self.assertIn("MANDATE-SELF-RELEASE", res["obstruction_codes"])


if __name__ == "__main__":
    unittest.main()
