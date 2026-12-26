import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from fource_md.research_dossier_gate import verify_research_dossier


def _valid_dossier():
    return {
        "claim_ledger_binding": {
            "claim_references": [{
                "claim_id": "claim-001",
                "evidence_status": "independently_validated",
                "independent_validation_review_id": "review-001",
            }]
        },
        "review_status": {
            "review_records": [{
                "review_id": "review-001",
                "review_type": "independent_evidence_review",
                "review_status": "passed",
                "reviewer_authority_id": "reviewer-independent-01",
                "claim_ids": ["claim-001"],
            }]
        },
    }


class TestResearchDossierGate(unittest.TestCase):
    def _verify(self, dossier=None, trusted=None, prohibited=None):
        return verify_research_dossier(
            _valid_dossier() if dossier is None else dossier,
            trusted_reviewer_authority_ids=(
                {"reviewer-independent-01"} if trusted is None else trusted
            ),
            prohibited_authority_ids=(
                {"issuer-01", "revoker-01", "release-01", "researcher-01"}
                if prohibited is None else prohibited
            ),
        )


    def test_schema_requires_claim_scope_for_independent_evidence_reviews(self):
        root = Path(__file__).resolve().parent.parent
        schema_path = root / "schemas" / "research_dossier.v1.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        review_schema = {
            "$schema": schema["$schema"],
            "$defs": schema["$defs"],
            "$ref": "#/$defs/reviewRecord",
        }
        validator = Draft202012Validator(review_schema)

        review = {
            "review_id": "review-001",
            "review_type": "independent_evidence_review",
            "review_status": "passed",
            "reviewed_at": "2026-12-20T11:00:00Z",
            "reviewer_authority_id": "reviewer-01",
            "claim_ids": ["claim-001"],
        }
        self.assertEqual(list(validator.iter_errors(review)), [])

        missing_scope = dict(review)
        missing_scope.pop("claim_ids")
        self.assertTrue(list(validator.iter_errors(missing_scope)))

    def test_valid_independent_review(self):
        self.assertEqual(self._verify(), [])

    def test_missing_trust_context_fails_closed(self):
        self.assertIn("DOSSIER-TRUST-CONTEXT-MISSING", self._verify(trusted=set()))
        self.assertIn("DOSSIER-TRUST-CONTEXT-MISSING", self._verify(prohibited=set()))

    def test_conflicting_trust_context_fails_closed(self):
        self.assertIn(
            "DOSSIER-REVIEWER-NOT-INDEPENDENT",
            self._verify(prohibited={"reviewer-independent-01"}),
        )

    def test_missing_reference_rejected(self):
        dossier = _valid_dossier()
        del dossier["claim_ledger_binding"]["claim_references"][0]["independent_validation_review_id"]
        self.assertIn("DOSSIER-INDEPENDENT-REVIEW-REFERENCE-MISSING", self._verify(dossier))

    def test_unknown_reference_rejected(self):
        dossier = _valid_dossier()
        dossier["claim_ledger_binding"]["claim_references"][0]["independent_validation_review_id"] = "unknown"
        self.assertIn("DOSSIER-INDEPENDENT-REVIEW-NOT-FOUND", self._verify(dossier))

    def test_duplicate_review_ids_are_ambiguous(self):
        dossier = _valid_dossier()
        dossier["review_status"]["review_records"].append(copy.deepcopy(dossier["review_status"]["review_records"][0]))
        codes = self._verify(dossier)
        self.assertIn("DOSSIER-REVIEW-ID-DUPLICATE", codes)
        self.assertIn("DOSSIER-INDEPENDENT-REVIEW-AMBIGUOUS", codes)

    def test_wrong_review_type_rejected(self):
        dossier = _valid_dossier()
        dossier["review_status"]["review_records"][0]["review_type"] = "methodology_review"
        self.assertIn("DOSSIER-INDEPENDENT-REVIEW-TYPE-INVALID", self._verify(dossier))

    def test_non_passed_review_rejected(self):
        for status in ("failed", "inconclusive", "pending"):
            with self.subTest(status=status):
                dossier = _valid_dossier()
                dossier["review_status"]["review_records"][0]["review_status"] = status
                self.assertIn("DOSSIER-INDEPENDENT-REVIEW-NOT-PASSED", self._verify(dossier))

    def test_out_of_scope_review_rejected(self):
        dossier = _valid_dossier()
        dossier["review_status"]["review_records"][0]["claim_ids"] = ["claim-other"]
        self.assertIn("DOSSIER-INDEPENDENT-REVIEW-SCOPE-MISMATCH", self._verify(dossier))

    def test_untrusted_reviewer_rejected(self):
        self.assertIn("DOSSIER-REVIEWER-NOT-TRUSTED", self._verify(trusted={"other"}))

    def test_prohibited_authority_cannot_review(self):
        self.assertIn(
            "DOSSIER-REVIEWER-NOT-INDEPENDENT",
            self._verify(prohibited={"reviewer-independent-01"}),
        )

    def test_duplicate_claim_ids_rejected(self):
        dossier = _valid_dossier()
        dossier["claim_ledger_binding"]["claim_references"].append(copy.deepcopy(dossier["claim_ledger_binding"]["claim_references"][0]))
        self.assertIn("DOSSIER-CLAIM-ID-DUPLICATE", self._verify(dossier))

    def test_empty_claim_and_review_collections_fail_closed(self):
        dossier = _valid_dossier()
        dossier["claim_ledger_binding"]["claim_references"] = []
        self.assertIn("DOSSIER-CLAIM-REFERENCES-MISSING", self._verify(dossier))

        dossier = _valid_dossier()
        dossier["review_status"]["review_records"] = []
        self.assertIn("DOSSIER-REVIEW-RECORDS-MISSING", self._verify(dossier))

    def test_non_mapping_review_record_is_rejected(self):
        dossier = _valid_dossier()
        dossier["review_status"]["review_records"].append("not-a-review")
        self.assertIn("DOSSIER-REVIEW-RECORD-INVALID", self._verify(dossier))

    def test_review_and_claim_identifiers_are_normalized(self):
        dossier = _valid_dossier()
        claim = dossier["claim_ledger_binding"]["claim_references"][0]
        review = dossier["review_status"]["review_records"][0]
        claim["claim_id"] = " claim-001 "
        claim["independent_validation_review_id"] = " review-001 "
        review["review_id"] = "review-001"
        review["claim_ids"] = ["claim-001"]
        self.assertEqual(self._verify(dossier), [])

    def test_malformed_review_scope_fails_closed(self):
        dossier = _valid_dossier()
        dossier["review_status"]["review_records"][0]["claim_ids"] = [{"claim_id": "claim-001"}]
        self.assertIn("DOSSIER-INDEPENDENT-REVIEW-SCOPE-MISMATCH", self._verify(dossier))

    def test_non_string_claim_and_review_ids_are_rejected(self):
        dossier = _valid_dossier()
        dossier["claim_ledger_binding"]["claim_references"][0]["claim_id"] = {"id": "claim-001"}
        dossier["review_status"]["review_records"][0]["review_id"] = ["review-001"]
        codes = self._verify(dossier)
        self.assertIn("DOSSIER-CLAIM-ID-INVALID", codes)
        self.assertIn("DOSSIER-REVIEW-ID-INVALID", codes)

    def test_duplicate_ids_after_whitespace_normalization_are_rejected(self):
        dossier = _valid_dossier()
        duplicate = copy.deepcopy(dossier["claim_ledger_binding"]["claim_references"][0])
        duplicate["claim_id"] = "claim-001 "
        dossier["claim_ledger_binding"]["claim_references"].append(duplicate)
        self.assertIn("DOSSIER-CLAIM-ID-DUPLICATE", self._verify(dossier))


if __name__ == "__main__":
    unittest.main()
