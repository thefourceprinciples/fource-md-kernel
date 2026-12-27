import copy
import json
import unittest
from pathlib import Path

from conformance.claim_ledger_semantics import (
    semantic_gate_report,
    validate_claim_ledger_semantics,
)


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "conformance" / "fixtures"


def load_fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def independently_validated_ledger():
    ledger = load_fixture("ledger-positive.json")
    claim = ledger["claims"][0]
    claim["origin_system"] = "origin-system"
    claim["verifier_system"] = "independent-verifier"
    claim["evidence_status"] = "independently_validated"
    claim["evidence"] = [{
        "evidence_id": "evidence-001",
        "evidence_kind": "primary_document",
        "origin": "archive:primary-source",
        "acquired_at": "2026-01-01T00:00:00Z",
        "method": "documentary examination",
        "empirical_status": "empirical",
    }]
    claim["verification"].update({
        "verifier_system": "independent-verifier",
        "method": "independent_documentary_examination",
        "independent": True,
        "checks": [{
            "check_id": "check-001",
            "result": "passed",
            "description": "Primary document examined.",
            "evidence_ids": ["evidence-001"],
        }],
    })
    return ledger


class TestClaimLedgerSemanticGuards(unittest.TestCase):
    def test_existing_unverified_positive_fixture_passes(self):
        ledger = load_fixture("ledger-positive.json")
        self.assertEqual(validate_claim_ledger_semantics(ledger), [])

    def test_independent_validation_requires_distinct_origin_and_verifier(self):
        ledger = independently_validated_ledger()
        self.assertEqual(validate_claim_ledger_semantics(ledger), [])

        ledger["claims"][0]["verifier_system"] = "origin-system"
        codes = {
            item["failure_code"]
            for item in validate_claim_ledger_semantics(ledger)
        }
        self.assertIn("CLAIM-SELF-CERTIFICATION", codes)

    def test_claim_and_verification_verifier_must_match(self):
        ledger = independently_validated_ledger()
        ledger["claims"][0]["verification"]["verifier_system"] = "other-verifier"
        codes = {
            item["failure_code"]
            for item in validate_claim_ledger_semantics(ledger)
        }
        self.assertIn("CLAIM-VERIFIER-MISMATCH", codes)

    def test_hash_only_cannot_promote_and_requires_explicit_block_reason(self):
        ledger = load_fixture("ledger-positive.json")
        claim = ledger["claims"][0]
        claim["evidence_status"] = "independently_validated"
        claim["verification"].update({
            "method": "hash_only",
            "independent": False,
        })
        codes = {
            item["failure_code"]
            for item in validate_claim_ledger_semantics(ledger)
        }
        self.assertIn("CLAIM-HASH-NON-PROMOTION", codes)
        self.assertIn("CLAIM-HASH-BLOCK-REASON", codes)
        self.assertIn("CLAIM-INDEPENDENT-EVIDENCE-REQUIRED", codes)

    def test_signature_only_is_also_non_promoting(self):
        ledger = load_fixture("ledger-positive.json")
        claim = ledger["claims"][0]
        claim["verification"].update({
            "method": "signature_only",
            "independent": False,
        })
        claim["anti_promotion"]["promotion_block_reason"] = "Signature authenticates publisher only."
        claim["evidence_status"] = "provisionally_supported"
        self.assertEqual(validate_claim_ledger_semantics(ledger), [])

        claim["evidence_status"] = "independently_validated"
        codes = {
            item["failure_code"]
            for item in validate_claim_ledger_semantics(ledger)
        }
        self.assertIn("CLAIM-HASH-NON-PROMOTION", codes)

    def test_internal_consistency_is_not_independent_validation(self):
        ledger = independently_validated_ledger()
        ledger["claims"][0]["verification"].update({
            "method": "internal_consistency_check",
            "independent": False,
        })
        codes = {
            item["failure_code"]
            for item in validate_claim_ledger_semantics(ledger)
        }
        self.assertIn("CLAIM-METHOD-NOT-INDEPENDENT", codes)

    def test_verification_checks_must_reference_declared_evidence(self):
        ledger = independently_validated_ledger()
        ledger["claims"][0]["verification"]["checks"][0]["evidence_ids"] = [
            "evidence-does-not-exist"
        ]
        codes = {
            item["failure_code"]
            for item in validate_claim_ledger_semantics(ledger)
        }
        self.assertIn("CLAIM-CHECK-EVIDENCE-REFERENCE", codes)

    def test_duplicate_evidence_ids_are_reported(self):
        ledger = independently_validated_ledger()
        duplicate = copy.deepcopy(ledger["claims"][0]["evidence"][0])
        ledger["claims"][0]["evidence"].append(duplicate)
        codes = {
            item["failure_code"]
            for item in validate_claim_ledger_semantics(ledger)
        }
        self.assertIn("CLAIM-DUPLICATE-EVIDENCE-ID", codes)

    def test_structural_negative_fixture_is_rejected_semantically(self):
        ledger = load_fixture("ledger-negative.json")
        codes = {
            item["failure_code"]
            for item in validate_claim_ledger_semantics(ledger)
        }
        self.assertIn("CLAIM-SELF-CERTIFICATION", codes)
        self.assertIn("CLAIM-HASH-NON-PROMOTION", codes)

    def test_successful_semantic_checks_still_return_hold(self):
        report = semantic_gate_report(independently_validated_ledger())
        self.assertTrue(report["checks_passed"])
        self.assertEqual(report["disposition"], "HOLD")
        self.assertIsNone(report["conformance_level"])
        self.assertTrue(any("Does not authenticate" in item for item in report["limitations"]))

    def test_malformed_ledger_fails_closed(self):
        self.assertTrue(validate_claim_ledger_semantics(None))
        self.assertTrue(validate_claim_ledger_semantics({"claims": "not-an-array"}))


if __name__ == "__main__":
    unittest.main()
