# Contract conformance harness (proposed)

This is a structural test scaffold, not a certification mechanism. It is stacked on the proposed cross-repository conformance framework. It grants no runtime or release authority.

## Run

From the repository root, in an isolated Python 3 environment:

```sh
python -m pip install 'jsonschema[format]==4.23.0'
python conformance/run_structural.py --report conformance-report.json
```

Exit 0 means the listed structural expectations matched and both positive and negative fixtures exist for each of the four contracts. Exit 1 means an expectation failed; exit 2 means coverage is incomplete. Exceptions (including missing schemas or invalid JSON) are execution failures, never a pass. The report always says HOLD: even exit 0 does not establish semantic conformance, interoperability, independent review or release authorization.

## Initial coverage

- All four contracts: empty-object rejection.
- Kernel delta: one structurally valid synthetic fixture and one malformed digest rejection. The positive fixture is not a valid hash assertion or a verified delta.
- Mandate, dossier and ledger: positive fixtures and targeted negative cases remain outstanding. The initial run is therefore expected to return 2 if expectations match.

Fixtures are synthetic test data, not empirical evidence. The manifest selects schemas from the kernel checkout; it does not establish ownership or pin external producers. Schema and fixture digests in the report are SHA-256 of raw file bytes, not contract artifact hashes or Git blob IDs. Format checking uses jsonschema's FormatChecker; this does not establish trusted time or authority.

## Next gates

1. Add schema-valid positive fixtures and targeted negative cases for each contract; distinguish schema rejection from semantic rejection.
2. Pin producer, consumer and schema revisions; record environment, command, fixture provenance and results.
3. Implement separately reviewed semantic checks for mandate validity and revocation, scope, references, evidence and review authority. Do not infer trust from fixture content.
4. Specify and test delta preimage reconstruction and recomputation against the actual kernel implementation; audit serialization alone is insufficient.
5. Exercise actual producer-consumer exchanges at pinned revisions and obtain independent review.

Preserve failed runs and limitations. This scaffold does not execute the kernel's runtime gates, validate external producer output, or claim C1–C4. Review the governing framework and canonical dependency register before adoption.
