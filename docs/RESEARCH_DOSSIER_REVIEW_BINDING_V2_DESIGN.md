# Research Dossier Independent Review Binding V2 — Design

**Status:** Proposed engineering contract; not yet implemented or ratified.  
**Related issue:** [#17 — Bind independent dossier reviews to exact claim content](https://github.com/thefourceprinciples/fource-md-kernel/issues/17)

## 1. Problem and security boundary

The V1 runtime verifier associates an independently validated claim with a passed independent review using identifiers and a claim-ID coverage list. It does not establish that the review covered the exact claim content represented by the claim's current `claim_hash`.

A claim ID is a locator, not an immutable content identity. If content changes while the ID is reused, an old review can appear to cover the new content.

The required invariant is:

> An independent review can satisfy the V2 independent-review gate only for the exact claim digest and review context that its binding commits to.

This is an integrity and association guarantee only. It does **not** prove that the source was authentic, that the reviewer is who they claim to be, that the reviewer was competent or unbiased, that the review was substantively correct, or that the claim is true.

## 2. Versioning and compatibility

1. Keep `RESEARCH_DOSSIER_V1` and its schema unchanged. Do not silently add mandatory fields to V1 or reinterpret old V1 records as possessing this safeguard.
2. Introduce an explicit `RESEARCH_DOSSIER_V2` schema and a V2 runtime verification path.
3. V2 dossiers with `evidence_status = independently_validated` MUST contain exactly one valid claim binding for the referenced independent review and claim.
4. Missing, malformed, duplicate, stale, or mismatched V2 bindings MUST fail closed.
5. A V1 dossier remains a V1 record. Its legacy verification result must not be described as satisfying V2 content-bound review verification. Migration requires generating a new V2 dossier and obtaining or re-issuing review bindings against the exact claim hashes. Do not fabricate historical bindings from current content.
6. Dispatch by the explicit dossier schema version. Unknown versions MUST be rejected, not guessed.

## 3. Binding model

Each `independent_evidence_review` review record in V2 contains a `claim_bindings` array. There is one binding object per covered claim. A binding object contains:

- `binding_schema`: constant `RESEARCH_DOSSIER_CLAIM_REVIEW_BINDING_V1`;
- `digest_algorithm`: constant `SHA-256`;
- `claim_id`: exact claim identifier;
- `claim_hash`: exact SHA-256 claim digest reviewed;
- `binding_digest`: SHA-256 digest of the canonical binding payload defined below.

The binding payload is reconstructed by the verifier from the enclosing dossier, claim, review, and binding. It is not accepted as an arbitrary caller-supplied blob. The verifier MUST compare the binding's claim ID and claim hash to the current claim reference and compare all review fields to the enclosing review record.

### 3.1 Canonical payload

The canonical payload is a JSON object with exactly these keys:

```json
{
  "binding_schema": "RESEARCH_DOSSIER_CLAIM_REVIEW_BINDING_V1",
  "claim_hash": "<lowercase 64-character SHA-256 hex>",
  "claim_id": "<exact claim identifier>",
  "dossier_id": "<exact dossier identifier>",
  "dossier_schema_version": "RESEARCH_DOSSIER_V2",
  "review_id": "<exact review identifier>",
  "review_status": "passed",
  "review_type": "independent_evidence_review",
  "reviewed_at": "<exact review timestamp string>",
  "reviewer_authority_id": "<exact reviewer authority identifier>"
}
```

The canonical byte representation is defined as follows:

1. Construct the object with exactly the keys shown above; no additional keys are permitted.
2. Every value is a string. Numeric, boolean, null, array, and nested-object values are not permitted in this payload.
3. Serialize as JSON with keys sorted lexicographically by their ASCII key names, no insignificant whitespace, UTF-8 encoding, and JSON string escaping enabled (`ensure_ascii=true` equivalent). No byte-order mark is included.
4. The key set is fixed and ASCII-only. String values are preserved exactly as stored; no Unicode normalization, trimming, case folding, or timestamp rewriting occurs during digest calculation. Unpaired surrogate code points MUST be rejected. Thus visually similar but differently encoded Unicode identifiers are distinct identifiers.
5. Hash the resulting bytes using SHA-256. Encode the digest as exactly 64 lowercase hexadecimal characters.

This deliberately uses a small, fixed, all-string payload rather than claiming general-purpose JSON canonicalization. Implementations in other languages must reproduce these exact serialization rules and pass shared byte-for-byte conformance vectors before being considered conformant.

### 3.2 What is and is not bound

The binding commits to dossier identity and schema version, claim identity and exact claim digest, and review identity/type/status/time/reviewer-authority identifier.

It does not hash the entire dossier or the enclosing review record. This avoids a circular dependency in which a review record contains a digest of a dossier that itself contains that review record. It also avoids treating unrelated dossier edits as changes to the reviewed claim.

The claim's `claim_hash` must itself be computed under a separately specified and verifiable claim-content hashing contract. This review-binding design does not redefine that contract.

**Audit finding / implementation blocker:** the current dossier schema only constrains `claim_hash` to a SHA-256-shaped string; it does not define the claim-hash preimage. The repository's `fource_md/ledger.py::canonical_sha256` is used for canonical verification-state hashing, including `FOURCE_DELTA_STATE_V2`; it normalizes floating-point values to six decimal places and serializes with `ensure_ascii=false`. The current audit has not established that dossier claim hashes are generated by this function, nor that its input is the canonical claim object. It must not be assumed to be the claim-hash contract merely because it exists.

Before implementation can claim to bind exact claim content, a separate audit must identify every producer and consumer of dossier `claim_hash`, define the exact claim projection and its version, specify numeric and Unicode treatment, and add known-answer tests. If no producer exists, the V2 contract must define one. The review-binding digest then commits to that verified claim digest. Until this prerequisite is resolved, implementation can prove only that a review is associated with a supplied digest string—not that it is associated with the canonical claim content.

## 3.3 Required claim-hash prerequisite

The implementation PR MUST resolve the claim-hash contract before enabling V2 independent-validation status:

1. Trace the claim-hash field from all dossier producers, transformations, and consumers.
2. Define a versioned canonical claim projection that includes every field material to the claim's meaning and excludes only explicitly enumerated metadata.
3. Define canonical serialization, supported value types, numeric precision, Unicode behavior, and SHA-256 encoding for that projection.
4. Add known-answer vectors and mutation tests proving that every material claim-content change changes the digest, while explicitly excluded metadata does not.
5. Ensure the V2 verifier can recompute the digest from the claim content it receives. If it receives only a reference plus opaque digest, it cannot independently establish content binding and MUST NOT report that stronger guarantee.

The claim-content digest and the review-binding digest are separate layers with separate version identifiers. Do not reuse the Delta-fragment hash contract without an explicit compatibility analysis and specification update.

## 4. Runtime verification requirements

For each claim marked `independently_validated`, the V2 verifier MUST:

1. Validate dossier schema version and non-empty dossier identity.
2. Resolve exactly one referenced review record by review ID; reject missing or duplicate matches.
3. Require review type `independent_evidence_review` and status `passed`.
4. Require the review's claim scope to include the claim exactly once.
5. Require exactly one matching binding for the claim ID; reject duplicate or malformed bindings.
6. Require supported binding schema and digest algorithm constants.
7. Validate the claim hash and binding digest as lowercase SHA-256 hex strings.
8. Require binding claim ID and claim hash to match the current claim reference exactly.
9. Reconstruct the canonical payload from the current dossier, claim, and review values, compute SHA-256, and compare the result using a constant-time digest comparison where available.
10. Preserve the existing trusted-reviewer and dossier-specific prohibited-authority checks.

Any failed condition produces a stable error code and prevents the claim from passing the V2 independent-review gate. Do not silently downgrade a malformed V2 dossier to V1 behavior.

The verifier should validate only fields required for this guarantee. It must not imply that a syntactically valid reviewer authority ID is authenticated or that a supplied trust registry is legitimate.

## 5. Schema requirements

The V2 schema should be a deliberate versioned successor to the current V1 schema, not a permissive overlay that leaves the V1 `schema_version` constant in place.

For V2:

- Change the top-level schema title and `schema_version` constant to `RESEARCH_DOSSIER_V2`.
- Add `claim_bindings` to the review-record definition.
- Require `claim_bindings` for `independent_evidence_review` records.
- Define each binding object with `additionalProperties: false`, required fields, fixed binding schema and digest algorithm constants, non-empty claim ID, and SHA-256 patterns for claim and binding digests.
- Require unique claim IDs within a review's bindings.
- Retain the existing V1 fields and safeguards unless a separate, documented V2 change is justified.
- Keep optional `review_record_digest` and `dossier_digest` fields explicitly outside this guarantee until their own preimages and runtime verification are specified. Their mere presence must not be reported as verified.

## 6. Required adversarial and conformance tests

At minimum, tests must demonstrate:

- valid unchanged claim/review binding passes;
- changing the claim hash after review fails;
- reusing a claim ID with a different claim hash fails;
- changing any bound review field (review ID, type, status, timestamp, reviewer authority ID) fails;
- changing dossier ID or schema version fails;
- changing the binding digest fails;
- missing, duplicate, malformed, or extra-key bindings fail;
- unsupported binding schema or digest algorithm fails;
- uppercase, malformed, or wrong-length digest strings fail;
- whitespace and Unicode edge cases produce deterministic canonical bytes, while unpaired surrogates fail;
- a V1 dossier is not silently accepted as V2, and V2 is not silently downgraded;
- existing reviewer trust and conflict-of-interest checks remain enforced;
- shared canonicalization test vectors match byte-for-byte across implementations.

Tests should also prove that unrelated changes outside the bound projection do not invalidate the claim review binding, while a change to any bound field does.

## 7. Migration and operational behavior

- Existing V1 dossiers remain readable under the V1 contract and must be labeled as legacy/unbound when discussing this specific safeguard.
- A migration tool may copy dossier content into V2 only if it preserves provenance and explicitly records migration lineage. It must not invent a review binding.
- To obtain V2 independent-validation status, a reviewer must review the exact claim digest and issue a new binding under this contract.
- A V2 dossier that cannot establish a binding remains unverified, inconclusive, or otherwise appropriately classified; it must not retain `independently_validated` merely because a V1 record used that label.

## 8. Explicit non-goals

This contract does not:

- authenticate a human or cryptographic signing key;
- establish the legitimacy, governance, or freshness of the trusted-reviewer registry;
- prove reviewer independence beyond the existing supplied trust/prohibition checks;
- prove source authenticity or chain of custody;
- prove claim truth, evidence sufficiency, or methodological soundness;
- authorize release, publication, or institutional promotion;
- replace the LKI-wide distinction between truth, provenance, epistemic status, and institutional authority.

## 9. Implementation sequence

1. Review and freeze this payload and serialization contract.
2. Add shared canonicalization test vectors.
3. Add the V2 schema and V2 verifier without weakening V1 behavior.
4. Add adversarial tests and migration documentation.
5. Run Python 3.10, 3.11, and 3.12 CI.
6. Review the final diff and verify that no V1 dossier is silently upgraded or downgraded.
7. Close issue #17 only after the implementation PR is merged and the acceptance criteria are met.


## 10. Cross-repository artifact-resolution dependency

The LKI artifact interchange contract is being reviewed separately in [The-Living-Knowledge-Institution PR #27](https://github.com/thefourceprinciples/The-Living-Knowledge-Institution/pull/27). That document is currently a proposed v0.1 contract, not an adopted API or implemented integration.

The V2 verifier must not treat a storage locator as claim identity:

- A CUCFS `stalk_id` is volume-local and is not a globally stable claim ID.
- A CUCFS logical URI/path is a locator and may change.
- A CUCFS BLAKE3 payload digest identifies the exact raw payload bytes for integrity checking; it is not the kernel's canonical claim-content digest.
- A Lumen IndexedDB key, SQLite row ID, or Hoshi memory identifier is likewise not a substitute for the immutable claim identity and content digest.
- A successful CUCFS fsck or payload-digest check does not establish schema validity, claim correctness, reviewer identity, or institutional authority.

Before the V2 verifier can claim exact content binding across repositories, the implementation must define a resolver contract that returns:
1. the complete immutable claim object or its exact serialized bytes;
2. the declared claim schema and version;
3. the artifact identity/version and storage locator as separate fields;
4. the raw-byte digest algorithm, scope, and verified result;
5. the parsed claim object used for claim-content digest recomputation; and
6. a structured failure when the object is missing, ambiguous, quarantined, unsupported, or fails integrity checks.

The verifier MUST recompute the claim-content digest from the resolved claim content. It MUST NOT accept an opaque digest string from a dossier reference as proof that the referenced content was retrieved or verified.

This design PR does not choose the final CUCFS adapter shape (Rust API, stable CLI protocol, or local service), and it does not make the LKI contract normative. Those are cross-repository review decisions. Until the resolver and claim-content hashing contract are implemented and tested, PR #18 remains design-only and the stronger exact-content-binding guarantee remains unimplemented.
