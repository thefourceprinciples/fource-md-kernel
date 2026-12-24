# Cross-Repository Contract Conformance Framework

Status: Proposed. No adoption, runtime authorization, or verification is implied by this document.

## 1. Purpose

Establish reproducible evidence that producers and consumers honor the canonical contracts identified in [Canonical Contract Dependencies](CANONICAL_CONTRACT_DEPENDENCIES.md). This framework supplements the ownership register and applicable Charter instruments; it does not supersede them.

## 2. Scope

Initial contracts: RESEARCH_MANDATE_V1, RESEARCH_DOSSIER_V1, CLAIM_LEDGER_V1 and FOURCE_DELTA_STATE_V2. Evaluate each producer-consumer pair separately. Hoshi and Lumen roles remain nominations until evidenced. Lumen cycle deltas and kernel audit deltas are distinct representations.

## 3. Conformance levels

| Level | Required evidence |
|---|---|
| C0 — Identified | Owner, producer, consumer and contract version identified; unresolved assignments recorded. |
| C1 — Structural | Pinned schema and positive and negative fixtures validated. |
| C2 — Semantic | Required invariants, provenance, reference resolution and authority boundaries tested. |
| C3 — Interoperable | Actual producer output accepted by actual consumer at pinned revisions; invalid inputs rejected. |
| C4 — Independently reviewed | Evidence and limitations reviewed by an authorized, non-conflicted reviewer. |

Levels are cumulative and scoped to a specific contract, pair and revision. No level is inferred from a matching schema alone. C4 is not release authorization.

## 4. Required test matrix

- Mandate: missing, expired, revoked, out-of-scope and unauthorized mandates must be held or rejected.
- Dossier: mismatched mandate identity or digest, unresolved claim references, missing provenance and scope deviations must be detected.
- Claim ledger: distinguish evidence from interpretation; synthetic evidence must be labeled; no hash-only promotion or self-certification.
- Kernel delta: validate audit serialization, hash preimage specification, upstream references and semantic constraints. A passing flag alone is not proof.
- Review: missing, untrusted, conflicted or out-of-scope independent review must not promote claims.
- Exchange: incompatible versions, malformed payloads, duplicate identifiers and unavailable dependencies must produce explicit failure or hold outcomes.

Tests must distinguish structural rejection from semantic rejection and identify the responsible gate. Do not claim existing implementations satisfy this matrix without execution evidence.

## 5. Evidence package

For each test run record contract and schema revision, producer and consumer commits, fixture identifiers and digests, environment and commands, expected and observed results, failures, reviewer identity and scope, limitations, and disposition. Specify serialization and hash preimages. Preserve failed runs and superseded evidence.

## 6. Failure and escalation

Missing evidence, ambiguous ownership, unresolved authority or incompatible versions result in HOLD, not implicit acceptance. Record the reason and refer it to the designated steward. A system may report its own test results but cannot independently certify them or authorize release.

## 7. Initial implementation sequence

1. Resolve owner and producer-consumer assignments against the canonical registers.
2. Pin schema and implementation revisions; inventory existing tests and gaps.
3. Assemble positive and negative fixtures with provenance.
4. Execute isolated contract tests and record results.
5. Exercise actual cross-repository exchange without granting production authority.
6. Obtain independent review and submit a scoped conformance report for stewardship decision.

## 8. Initial evidence gaps

The matching Lumen schema copies establish snapshot identity only. Lumen's dossier gate checks selected review references against caller-supplied trust context; registry legitimacy and full conformance remain separate. Hoshi's dossier producer, producer manifest, Lumen outbox and exchange bindings require artifact-level verification. No cross-repository conformance level is asserted here.

## 9. Change control

Reassess affected evidence when schemas, implementations, trust context or semantics change. Preserve prior results with their revision scope. Record proposed, adopted, implemented, verified and superseded states separately. Adoption requires the applicable governance process; merging this proposal is not evidence of implementation or verification.
