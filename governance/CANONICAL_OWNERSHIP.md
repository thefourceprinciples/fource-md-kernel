# Canonical Ownership Register

## 1. Purpose

This register establishes the proposed canonical ownership of architectural contracts, governance artifacts, and operational responsibilities within the Living Knowledge Institution ecosystem.

Its purpose is to prevent competing sources of truth, undocumented authority, and conflicting implementations.

Canonical ownership establishes responsibility for a specification. It does not establish unrestricted authority over its consumers.

## 2. Authority and Scope

The Charter of Autonomous Stewardship remains the constitutional authority for the ecosystem.

This register operates beneath the Charter and its duly adopted governance instruments.

No repository acquires constitutional authority through technical dependency, implementation precedence, or possession of a canonical artifact.

## 3. Ownership States

Every registered ownership assignment shall have one of the following states:

- **Proposed:** Ownership has been nominated but not formally adopted.
- **Adopted:** Ownership has been approved through the applicable governance process.
- **Implemented:** The adopted assignment is reflected in repository artifacts.
- **Verified:** Implementation has passed documented conformance review.
- **Superseded:** The assignment has been replaced through an authorized change.

These states shall not be treated as interchangeable.

## 4. Canonical Ownership Assignments

| Domain | Proposed canonical owner |
|---|---|
| Constitutional authority | Charter of Autonomous Stewardship |
| Constitutional interpretation | Charter governance instruments |
| Research dossier contracts | fource-md-kernel |
| Mandate contracts | fource-md-kernel |
| Claim ledger contracts | fource-md-kernel |
| Delta contracts | fource-md-kernel |
| Mathematical foundations | CUC |
| Algebraic transformations | rune-forge |
| Producer manifest contracts | Hoshi |
| Outbox contracts | Lumen |

All assignments remain proposed pending dependency and conformance verification.

## 5. Research Dossier Ownership

### Contract

RESEARCH_DOSSIER_V1

### Proposed canonical owner

fource-md-kernel

### Producer

Hoshi

### Primary consumer

Lumen

### Ownership responsibilities

The canonical owner shall maintain:

- The authoritative contract specification.
- Version identification.
- Validation requirements.
- Compatibility requirements.
- Change history.
- Conformance criteria.

Producers shall generate artifacts conforming to the authoritative contract.

Consumers shall validate artifacts against the authoritative contract before accepting them.

Neither producers nor consumers may independently redefine the canonical contract.

## 6. Dependency Discipline

Cross-repository dependencies shall reference the authoritative specification.

Local copies shall be explicitly identified as derived artifacts.

A derived artifact shall not silently become an independent source of truth.

Changes to canonical contracts shall undergo compatibility and dependency review before adoption.

## 7. Ownership Transfer

Canonical ownership may be transferred only through a documented governance decision.

A transfer record shall identify:

1. The existing owner.
2. The proposed successor.
3. The reason for transfer.
4. Affected contracts and consumers.
5. Compatibility implications.
6. Migration requirements.
7. Verification evidence.
8. The effective adoption decision.

Until the transfer is adopted, the existing authoritative assignment remains in force.

## 8. Validation and Failure

Where ownership is unresolved, conflicting, or unverifiable, the affected contract shall not be represented as canonically established.

Validation shall fail closed when required authority or conformance evidence is absent.

A successful implementation shall not substitute for governance approval.

Governance approval shall not substitute for implementation verification.

## 9. Provenance

Ownership decisions shall preserve their supporting evidence and decision lineage.

Referenced artifacts shall retain identifiable versions and, where applicable, SHA-256 integrity digests.

Integrity verification establishes artifact identity, not constitutional legitimacy.

## 10. Conflict Resolution

Conflicts between ownership assignments shall be referred to the applicable governance process.

No repository shall unilaterally resolve a cross-repository authority conflict in its own favor.

Unresolved conflicts shall remain explicitly recorded.

## 11. Review Requirements

Before an assignment advances beyond Proposed, reviewers shall establish:

- The existence of the nominated canonical artifact.
- The actual producer and consumer relationships.
- The absence of conflicting canonical definitions.
- Compatibility with constitutional requirements.
- The applicable approval authority.
- The required conformance evidence.

## 12. Amendment

This register may be amended through the applicable governance procedure.

Amendments shall preserve historical assignments and their decision lineage.

No amendment shall silently overwrite an earlier ownership decision.

## 13. Current Disposition

Status: Proposed

Adoption: Pending

Implementation verification: Pending

Cross-repository conformance verification: Pending

This document establishes a proposed ownership register and does not itself constitute ratification of the assignments contained herein.
