# LKI Interoperability Conformance Profile v1

**Status:** Proposed profile; no ownership transfer, adoption, certification or release authorization  
**Owner:** To be confirmed under the existing Canonical Ownership Register  
**Scope:** Use of fource-md-kernel contracts at LKI component boundaries

## 1. Purpose

This profile explains how the existing kernel contract and conformance system participates in LKI interoperability. It supplements, and does not supersede:

- `governance/CANONICAL_OWNERSHIP.md`
- `governance/CANONICAL_CONTRACT_DEPENDENCIES.md`
- `governance/CROSS_REPOSITORY_CONFORMANCE.md`
- `conformance/README.md`

The kernel validates only the contracts and constraints it actually implements. It does not define all institutional record semantics and does not grant institutional authority.

## 2. Contract layer boundaries

| Layer | Responsibility | Relationship to kernel |
|---|---|---|
| LKI knowledge envelope | Stable institutional record identity, record type, lifecycle and provenance | External institutional envelope; kernel may validate references but must not silently redefine it |
| LKI artifact interchange | Artifact/version identity, payload metadata, digest scope, storage locator and transformations | External proposed interchange contract; kernel consumes explicit references as needed |
| RESEARCH_MANDATE_V1 | Research authorization scope and mandate binding | Existing kernel contract; issuer legitimacy and revocation context require independent authority evidence |
| RESEARCH_DOSSIER_V1 | Research methods, sources, evidence, findings, claims, uncertainty and review references | Existing kernel contract; Hoshi producer and Lumen consumer remain nominations until pinned exchange evidence |
| CLAIM_LEDGER_V1 | Claim, evidence, verification and review lifecycle data | Existing kernel contract; structural and semantic checks do not prove evidence truth or reviewer authority |
| FOURCE_DELTA_STATE_V2 | Kernel audit delta serialization | Distinct from Lumen cycle deltas and institutional lifecycle events |

Do not introduce a new universal `CUC-ingest-v1` contract as a replacement for these layers. Any new contract requires an evidenced gap, nominated owner, compatibility analysis and steward review.

## 3. Conformance levels

Use the existing C0-C4 definitions. Report a level only for a specific contract, producer/consumer pair, schema revision and implementation revision.

- C0: ownership, producer, consumer and version identified.
- C1: structural positive and negative fixtures validated.
- C2: semantic invariants and authority boundaries tested.
- C3: actual producer output accepted by actual consumer at pinned revisions; invalid input rejected.
- C4: independent review of the evidence and limitations.

C4 is not release authorization. A passing test report is not an institutional approval.

## 4. Cross-boundary semantic safeguards

### 4.1 Integrity is not truth

Digest checks must specify the exact bytes and serialization. A digest mismatch is a structural/integrity failure. A matching digest does not establish source authenticity, factual truth, evidentiary sufficiency, or institutional acceptance.

### 4.2 Preserve source metrics

Do not convert Euclidean-distance coherence metrics into multiplicative CUC values or declare one superseding the other without a separately specified, experimentally justified mapping.

Every metric should retain:
- Original name and definition.
- Numeric representation and units/range.
- Algorithm and implementation revision.
- Inputs and configuration.
- Provenance and uncertainty.
- Any derived normalization as a separate field with its own method/version.

Do not assume all confidence values are bounded in [0,1]. Validate against the source contract; preserve raw values when transforming.

### 4.3 Darkness threshold semantics

Threshold comparison operators, boundary inclusivity, units, sampling window and version are semantic contract details. Do not silently normalize `>=` to `>` or select a canonical threshold without source-level evidence and steward-reviewed specification.

### 4.4 Witness namespacing

Keep cryptographic signer, execution verifier, evidence witness and human reviewer as distinct typed roles. A signature does not establish independent review or authority.

### 4.5 Delta separation

Kernel audit deltas, Lumen cycle deltas and LKI lifecycle events have separate schemas and purposes. Any mapping must be explicit, loss-aware and tested. Do not infer equivalence from a shared term.

## 5. Required interoperability evidence

For each proposed producer/consumer pair, record:

1. Repository, branch and exact commit SHA for producer and consumer.
2. Contract and schema identifiers, versions and raw-byte digests.
3. Positive and negative fixture identifiers and provenance.
4. Exact serialization and digest preimage rules.
5. Commands, runtime versions and environment.
6. Expected and observed behavior.
7. Failure reasons and HOLD/REJECT behavior.
8. Limitations and unresolved authority questions.
9. Independent reviewer and scope, where C4 is claimed.

Do not report C3 based on matching schemas, copied fixtures, or a mock producer. Do not report C4 based on the implementer's own review.

## 6. Initial test matrix

| Boundary | Positive case | Required negative cases |
|---|---|---|
| LKI envelope reference | Known supported record type and version | Unknown mandatory version, malformed identity, unresolved source reference |
| Artifact digest | Digest matches exact declared payload bytes | Mismatch, ambiguous scope, unsupported algorithm, malformed encoding |
| Mandate binding | Dossier references a valid pinned mandate fixture | Wrong digest, expired/revoked mandate, scope mismatch, unverified issuer |
| Dossier | Valid source/evidence/method/claim bindings | Missing provenance, unresolved claim reference, synthetic evidence mislabeled as primary |
| Claim ledger | Claim and evidence states remain distinct | Hash-only promotion, verifier/origin conflation, missing evidence reference |
| Review boundary | Independent reviewer context is represented | Self-review, unknown authority, conflict or out-of-scope review |
| Dependency invalidation | Revised/revoked claim marks dependents for reassessment | Dependent record silently remains current |
| Delta | Exact serialization can be reconstructed and checked | Changed preimage, missing parent reference, ambiguous representation |

These are proposed cases. Add them to the existing harness only after exact schemas, fixture shapes and responsible gates are identified. Do not fabricate a positive semantic fixture merely to make a coverage percentage look complete.

## 7. Failure behavior

Missing, malformed, incompatible, untrusted or semantically unresolved input must produce an explicit HOLD or rejection with a reason. A verifier may report its own result but cannot authorize release or promote the claim.

A failure in an optional integration must not corrupt or make inaccessible the source record. Preserve the original payload and failure report for later retry or review.

## 8. Implementation sequence

1. Pin existing contract and schema revisions.
2. Reconcile the LKI envelope and artifact interchange proposal with the kernel's existing contracts.
3. Build a producer/consumer crosswalk without changing ownership.
4. Add missing fixtures to the existing conformance harness.
5. Run structural and semantic checks separately.
6. Exercise actual Hoshi-to-Lumen exchange at pinned revisions.
7. Obtain independent review before reporting C4.
8. Record adoption or release authorization separately through the applicable human process.

## 9. Non-goals

This profile does not:
- Make CUC the universal metric or truth criterion.
- Make the kernel a universal institutional authority.
- Transfer ownership of the LKI envelope.
- Adopt proposed Hoshi/Lumen producer-consumer assignments.
- Declare any external repository conformant.
- Authorize runtime deployment or migration.

**Completion condition:** Every claimed interoperability level is traceable to pinned, reproducible evidence, and verification remains distinct from institutional authority.
