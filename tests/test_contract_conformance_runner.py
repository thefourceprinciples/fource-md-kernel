import json
from pathlib import Path
import shutil
import unittest

from conformance.run_structural import run


ROOT = Path(__file__).resolve().parents[1]


def fixture_root(destination):
    shutil.copytree(ROOT / "schemas", destination / "schemas")
    shutil.copytree(
        ROOT / "conformance" / "fixtures",
        destination / "conformance" / "fixtures",
    )
    return destination


def read_manifest(root):
    path = root / "conformance" / "fixtures" / "manifest.json"
    return json.loads(path.read_text(encoding="utf-8"))


def write_manifest(root, manifest):
    path = root / "conformance" / "fixtures" / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


class TestStructuralContractRunner(unittest.TestCase):
    def test_corpus_matches_and_remains_on_hold(self):
        report = run(ROOT)
        self.assertTrue(report["fixture_expectations_met"])
        self.assertTrue(report["coverage_complete"])
        self.assertEqual(report["disposition"], "HOLD")
        self.assertIsNone(report["conformance_level"])
        self.assertEqual(report["runner_errors"], [])
        self.assertGreaterEqual(len(report["results"]), 12)
        self.assertTrue(all(case["match"] for case in report["results"]))

    def test_duplicate_fixture_ids_fail_closed(self):
        with self.subTest("duplicate id"):
            from tempfile import TemporaryDirectory
            with TemporaryDirectory() as directory:
                root = fixture_root(Path(directory))
                manifest = read_manifest(root)
                manifest["cases"][1]["id"] = manifest["cases"][0]["id"]
                write_manifest(root, manifest)
                report = run(root)
                self.assertFalse(report["fixture_expectations_met"])
                self.assertTrue(any("duplicate fixture id" in item for item in report["runner_errors"]))
                self.assertEqual(report["disposition"], "HOLD")

    def test_path_traversal_is_rejected(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            root = fixture_root(Path(directory))
            manifest = read_manifest(root)
            manifest["cases"][0]["file"] = "../../pyproject.toml"
            write_manifest(root, manifest)
            report = run(root)
            self.assertFalse(report["fixture_expectations_met"])
            self.assertTrue(any("escapes the fixture directory" in item for item in report["runner_errors"]))

    def test_non_finite_json_constant_is_rejected(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            root = fixture_root(Path(directory))
            fixtures = root / "conformance" / "fixtures"
            (fixtures / "nonfinite.json").write_text('{"value": NaN}', encoding="utf-8")
            manifest = read_manifest(root)
            manifest["cases"].append({
                "id": "nonfinite-input",
                "contract": "RESEARCH_MANDATE_V1",
                "file": "nonfinite.json",
                "expected": "invalid",
            })
            write_manifest(root, manifest)
            report = run(root)
            self.assertFalse(report["fixture_expectations_met"])
            self.assertTrue(any("Non-standard JSON numeric constant" in item for item in report["runner_errors"]))

    def test_boolean_does_not_satisfy_integer_resource_limit(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            root = fixture_root(Path(directory))
            path = root / "conformance" / "fixtures" / "mandate-positive.json"
            instance = json.loads(path.read_text(encoding="utf-8"))
            instance["resource_limits"]["maximum_duration_seconds"] = True
            path.write_text(json.dumps(instance, indent=2) + "\n", encoding="utf-8")
            report = run(root)
            case = next(item for item in report["results"] if item["id"] == "mandate-positive")
            self.assertEqual(case["observed"], "invalid")
            self.assertFalse(case["match"])

    def test_malformed_manifest_returns_hold_report(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            root = fixture_root(Path(directory))
            path = root / "conformance" / "fixtures" / "manifest.json"
            path.write_text('{"cases": [', encoding="utf-8")
            report = run(root)
            self.assertFalse(report["fixture_expectations_met"])
            self.assertEqual(report["disposition"], "HOLD")
            self.assertTrue(report["runner_errors"])


if __name__ == "__main__":
    unittest.main()
