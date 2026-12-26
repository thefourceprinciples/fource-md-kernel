from pathlib import Path

from conformance.run_structural import run


ROOT = Path(__file__).resolve().parents[1]


def test_structural_fixture_corpus_matches_and_remains_on_hold():
    report = run(ROOT)

    assert report["fixture_expectations_met"] is True
    assert report["coverage_complete"] is True
    assert report["disposition"] == "HOLD"
    assert report["conformance_level"] is None
    assert len(report["results"]) >= 12
    assert all(case["match"] for case in report["results"])
