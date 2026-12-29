import json
import unittest
from pathlib import Path

from fource_md.layer_b_verifier import (
    _is_finite_number,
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


class TestLayerBConformance(unittest.TestCase):
    def test_oversized_integer_is_rejected_without_exception(self):
        self.assertFalse(_is_finite_number(10 ** 10000))
        self.assertFalse(_is_finite_number(-(10 ** 10000)))

    def test_layer_b_schemas_are_valid_json(self):
        claim_schema, delta_schema = load_layer_b_schemas()
        self.assertEqual(claim_schema["title"], "CLAIM_LEDGER_V1")
        self.assertEqual(delta_schema["title"], "FOURCE_DELTA_STATE_V2")
        self.assertNotIn("$data", json.dumps(delta_schema))

    def test_layer_b_conformance_vectors(self):
        suite = _load_fixtures()
        vectors = suite["vectors"]
        expectations = suite["suite_expectations"]

        self.assertEqual(len(vectors), expectations["vector_count"])

        valid_count = 0
        invalid_count = 0

        for vector in vectors:
            result = verify_conformance_vector(vector)
            self.assertEqual(
                result["valid"],
                vector["expected_valid"],
                f"Vector {vector['id']} ({vector['name']}) validity mismatch: "
                f"got {result['valid']}, expected {vector['expected_valid']} "
                f"(codes={result['obstruction_codes']})",
            )
            self.assertEqual(
                result["obstruction_codes"],
                vector["expected_obstruction_codes"],
                f"Vector {vector['id']} ({vector['name']}) obstruction codes mismatch: "
                f"got {result['obstruction_codes']}, expected {vector['expected_obstruction_codes']}",
            )
            if result["valid"]:
                valid_count += 1
            else:
                invalid_count += 1

        self.assertEqual(valid_count, expectations["expected_valid_count"])
        self.assertEqual(invalid_count, expectations["expected_invalid_count"])

    def test_delta_hash_tamper_detection(self):
        suite = _load_fixtures()
        lb010 = next(v for v in suite["vectors"] if v["id"] == "LB-010")
        tampered_payload = dict(lb010["payload"])
        tampered_payload["outputs"] = {"result": "tampered"}

        codes = verify_delta_state_v2(tampered_payload, lb010["canonical_preimage"])
        self.assertIn("DELTA-HASH-MISMATCH", codes)


if __name__ == "__main__":
    unittest.main()
