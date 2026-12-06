from dataclasses import dataclass, field
from typing import Any, Dict, List
import hashlib
import json
from .algebra import Phasor, UnifiedCoherenceScore, fuse_group


def _normalize_for_hash(obj: Any) -> Any:
    """Recursively round floats to 6 decimal places for cross-platform SHA-256 parity."""
    if isinstance(obj, float):
        return round(obj, 6)
    if isinstance(obj, dict):
        return {str(k): _normalize_for_hash(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_normalize_for_hash(v) for v in obj]
    return obj


def canonical_sha256(payload: Dict[str, Any]) -> str:
    """Compute a deterministic 64-character lowercase SHA-256 digest."""
    normalized = _normalize_for_hash(payload)
    raw = json.dumps(normalized, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class DeltaFragment:
    delta_id: str
    doc_id: str
    inputs: Dict[str, Any]
    outputs: Dict[str, Any]
    C_K: float                                       # Constraint feasibility coherence [0, 1]
    C_T: float                                       # Code/provenance trust coherence [0, 1]
    carriers: List[Phasor] = field(default_factory=list)
    ctr_density: float = 0.0
    tau_threshold: float = 0.50                      # Compatibility threshold tau in (0, 1]
    violations: List[str] = field(default_factory=list)
    upstream_hashes: List[str] = field(default_factory=list)

    @property
    def group_lock_r(self) -> float:
        if not self.carriers:
            return 1.0
        _, r = fuse_group(self.carriers)
        return round(r, 6)

    @property
    def score(self) -> UnifiedCoherenceScore:
        return UnifiedCoherenceScore(
            C_K=self.C_K,
            C_T=self.C_T,
            C_phi_group=self.group_lock_r,
            ctr_density=self.ctr_density,
        )

    @property
    def C_total(self) -> float:
        return self.score.C_total

    @property
    def E_total(self) -> float:
        return self.score.E_total

    @property
    def passed(self) -> bool:
        return len(self.violations) == 0 and self.C_total >= self.tau_threshold

    @property
    def state_hash(self) -> str:
        return canonical_sha256({
            "delta_id": self.delta_id,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "upstream_hashes": self.upstream_hashes,
        })

    def to_audit_dict(self) -> Dict[str, Any]:
        """Serialize fragment into the canonical Spec_Sheet.md Section 6.2 schema."""
        return {
            "delta_id": self.delta_id,
            "doc_id": self.doc_id,
            "inputs": _normalize_for_hash(self.inputs),
            "outputs": _normalize_for_hash(self.outputs),
            "coherence": {
                "C_K": round(self.C_K, 6),
                "C_T": round(self.C_T, 6),
                "C_phi": round(self.group_lock_r, 6),
                "C_ctr": round(self.score.C_ctr, 6),
                "C_total": round(self.C_total, 6),
                "E_distortion": round(self.E_total, 6),
            },
            "violations": list(self.violations),
            "passed": self.passed,
            "upstream_hashes": list(self.upstream_hashes),
            "state_hash": self.state_hash,
        }
