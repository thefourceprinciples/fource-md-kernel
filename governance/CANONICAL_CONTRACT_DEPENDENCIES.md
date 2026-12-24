# Canonical Contract Dependencies

## 1. Purpose and disposition

This proposed register records dependency direction for the research and verification contracts nominated in [Canonical Ownership](CANONICAL_OWNERSHIP.md). It does not adopt ownership, grant operational authority, or certify conformance. The Charter of Autonomous Stewardship and duly adopted governance instruments remain superior to technical contracts.

Status: Proposed. Adoption and cross-repository conformance review pending.

## 2. Contract inventory

| Contract | Nominated canonical location | Producer / consumer relationship |
|---|---|---|
| RESEARCH_MANDATE_V1 | kernel: schemas/research_mandate.v1.schema.json | Human-authorized issuance; research producers and reviewers must check scope and validity. Issuing implementation remains to be established. |
| RESEARCH_DOSSIER_V1 | kernel: schemas/research_dossier.v1.schema.json | Hoshi nominated producer; Lumen nominated consumer. Producer implementation and end-to-end exchange remain to be verified. |
| CLAIM_LEDGER_V1 | kernel: schemas/claim_ledger.v1.schema.json | Claim-producing systems and reviewing consumers must preserve claim/evidence distinctions; specific producer and consumer assignments remain open. |
| FOURCE_DELTA_STATE_V2 | kernel: schemas/fource_delta_state.v2.schema.json | Kernel DeltaFragment audit serialization; downstream consumers must validate the specified representation. Consumer bindings require verification. |

All kernel references above are relative to fource-md-kernel. Contract ownership is proposed, not inferred from schema location alone. A schema describes structure; it does not by itself establish authority or truth.

## 3. Dependency direction

1. A human-authorized mandate bounds research. A dossier binds to the mandate by identifier, schema version and SHA-256 digest.
2. A dossier references claim-ledger claims and preserves sources, evidence, uncertainty and review records.
3. Consumers must validate the applicable contract and check mandate, provenance and review context before promotion or release. A valid schema instance is not sufficient.
4. Kernel delta audit state is a separate contract family. Do not conflate it with Lumen's cycle DeltaFragment merely because both use the term delta.
5. Hoshi's producer-manifest and Lumen's outbox ownership are nominations in the ownership register; exact authoritative artifact paths, versions and exchange bindings remain unresolved here.

## 4. Derived copies

At review time, Lumen's four schemas under schemas/ match the kernel copies by Git blob identity. This is a snapshot observation, not a synchronization guarantee or proof of adoption. Record source repository, path, commit, version and content digest for each derived copy; review changes against the canonical source before use. Git blob identity is not a SHA-256 artifact digest.

## 5. Compatibility and change control

Before changing a contract, identify producers, consumers, schema and semantic changes, migration needs, and affected evidence. Pin source revisions and test both accepted and rejected fixtures. Record review and authorization separately from implementation and verification. Preserve superseded versions and decision lineage. Never silently promote a derived copy to canonical status.

## 6. Conformance gates

- Verify authority and applicable mandate, including scope, validity and revocation.
- Validate the exact schema version and required semantic invariants; schema validation alone is insufficient.
- Resolve referenced artifacts and verify digests using the specified serialization and hash preimage.
- Preserve evidence, interpretation, uncertainty and independent-review distinctions.
- Require trusted, non-conflicted review context where independent validation is claimed.
- Reject or hold unresolved ownership, incompatible versions, missing evidence or ambiguous authority; record the reason and refer to the appropriate steward.

A digest establishes identity, not empirical truth or authorization. No contract or gate may self-certify or authorize release.

## 7. Evidence and open work

- Kernel schemas exist for all four contracts; Lumen contains matching copies at the observed revisions.
- Lumen contains core/research_dossier_gate.py, which checks certain independent-review references and reviewer separation against caller-supplied authority context. This does not establish registry legitimacy or full conformance.
- Hoshi's current README describes a reconstruction archive; the proposed dossier producer and producer-manifest implementation require artifact-level confirmation.
- Lumen's core/schema.py defines a cycle DeltaFragment distinct from the kernel audit serialization. A mapping, if needed, must be specified and tested rather than assumed.
- Verify canonical artifact paths and actual producer/consumer bindings for mandate, ledger, producer manifest and outbox.
- Establish version-pinned fixtures, negative tests, provenance evidence and a documented cross-repository conformance report.

## 8. Review and adoption

Review this register alongside the ownership register and the applicable Charter instruments. Resolve open assignments and conflicts before adoption. Adoption, implementation and verification are separate decisions; preserve their evidence and dates. No runtime changes or authority transfers are effected by this document.
