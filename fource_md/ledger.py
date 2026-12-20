```python
from __future__ import annotations

from dataclasses import dataclass, field, is_dataclass, asdict
from typing import Any, Dict, List, Mapping, Optional
import hashlib
import json
import math

from .algebra import Phasor, UnifiedCoherenceScore, fuse_group


HASH_SCHEMA_VERSION = "FOURCE_DELTA_STATE_V2"
PHYSICAL_CONSTRAINT_SCHEMA_VERSION = "PHYSICAL_CONSTRAINT_V1"


def _normalize_for_hash(obj: Any) -> Any:
    """
    Convert supported values into deterministic JSON-compatible data.

    Floats are rounded to six decimal places for cross-platform parity.
    Non-finite floats and unsupported objects are rejected rather than
    silently serialized into an ambiguous or non-deterministic digest.
    """
    if obj is None or isinstance(obj, (str, bool, int)):
        return obj

    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise ValueError("Non-finite numeric value cannot be hashed.")
        return round(obj, 6)

    if isinstance(obj, complex):
        if not math.isfinite(obj.real) or not math.isfinite(obj.imag):
            raise ValueError("Non-finite complex value cannot be hashed.")
        return {
            "__type__": "complex",
            "real": round(obj.real, 6),
            "imag": round(obj.imag, 6),
        }

    if isinstance(obj, Mapping):
        normalized = {}
        for key, value in obj.items():
            if not isinstance(key, str):
                raise TypeError("Canonical hash mappings require string keys.")
            normalized[key] = _normalize_for_hash(value)
        return normalized

    if isinstance(obj, (list, tuple)):
        return [_normalize_for_hash(value) for value in obj]

    if isinstance(obj, set):
        normalized_items = [_normalize_for_hash(value) for value in obj]
        return sorted(
            normalized_items,
            key=lambda value: json.dumps(
                value,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            ),
        )

    if is_dataclass(obj) and not isinstance(obj, type):
        return _normalize_for_hash(asdict(obj))

    if isinstance(obj, Phasor):
        mean_vec = obj._mean_vec
        return {
            "__type__": "Phasor",
            "amplitude": _normalize_for_hash(obj.A),
            "phase_rad": _normalize_for_hash(obj.phi),
            "sample_count": _normalize_for_hash(obj._m),
            "mean_vector": _normalize_for_hash(mean_vec),
        }

    raise TypeError(
        f"Unsupported canonical hash value type: {type(obj).__name__}"
    )


def canonical_sha256(payload: Any) -> str:
    """Compute a deterministic lowercase SHA-256 digest."""
    normalized = _normalize_for_hash(payload)
    raw = json.dumps(
        normalized,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class PhysicalConstraint:
    """
    Versioned physical constraint shared across CAD, delta verification,
    calibration, and runtime telemetry.

    `value` and its bounds use the declared `unit`.
    `verification_evidence` should contain provenance or evidence references,
    not unverified claims that the constraint has passed.
    """

    constraint_id: str
    revision: str
    value: float
    unit: str

    minimum: Optional[float] = None
    maximum: Optional[float] = None
    uncertainty: float = 0.0

    source: str = ""
    timestamp: str = ""
    calibration_id: str = ""

    verification_evidence: Dict[str, Any] = field(default_factory=dict)

    schema_version: str = PHYSICAL_CONSTRAINT_SCHEMA_VERSION

    def __post_init__(self) -> None:
        if not self.constraint_id or not self.constraint_id.strip():
            raise ValueError("PhysicalConstraint requires a non-empty constraint_id.")

        if not self.revision or not self.revision.strip():
            raise ValueError("PhysicalConstraint requires a non-empty revision.")

        if not self.unit or not self.unit.strip():
            raise ValueError("PhysicalConstraint requires a non-empty unit.")

        numeric_values = {
            "value": self.value,
            "uncertainty": self.uncertainty,
        }

        if self.minimum is not None:
            numeric_values["minimum"] = self.minimum

        if self.maximum is not None:
            numeric_values["maximum"] = self.maximum

        for name, number in numeric_values.items():
            try:
                finite = math.isfinite(float(number))
            except (TypeError, ValueError, OverflowError):
                finite = False

            if not finite:
                raise ValueError(
                    f"PhysicalConstraint {name} must be finite."
                )

        if self.uncertainty < 0:
            raise ValueError("PhysicalConstraint uncertainty must be non-negative.")

        if (
            self.minimum is not None
            and self.maximum is not None
            and self.minimum > self.maximum
        ):
            raise ValueError(
                "PhysicalConstraint minimum cannot exceed maximum."
            )

        if not isinstance(self.verification_evidence, dict):
            raise TypeError(
                "PhysicalConstraint verification_evidence must be a dictionary."
            )

    @property
    def within_bounds(self) -> bool:
        """Return whether the measured value satisfies the declared bounds."""
        if self.minimum is not None and self.value < self.minimum:
            return False

        if self.maximum is not None and self.value > self.maximum:
            return False

        return True

    def to_dict(self) -> Dict[str, Any]:
        """Return the complete versioned constraint record."""
        return {
            "schema_version": self.schema_version,
            "constraint_id": self.constraint_id,
            "revision": self.revision,
            "value": self.value,
            "unit": self.unit,
            "minimum": self.minimum,
            "maximum": self.maximum,
            "uncertainty": self.uncertainty,
            "source": self.source,
            "timestamp": self.timestamp,
            "calibration_id": self.calibration_id,
            "verification_evidence": self.verification_evidence,
            "within_bounds": self.within_bounds,
        }


@dataclass
class DeltaFragment:
    delta_id: str
    doc_id: str
    inputs: Dict[str, Any]
    outputs: Dict[str, Any]
    C_K: float
    C_T: float
    carriers: List[Phasor] = field(default_factory=list)
    ctr_density: float = 0.0
    tau_threshold: float = 0.50
    violations: List[str] = field(default_factory=list)
    upstream_hashes: List[str] = field(default_factory=list)

    # Appended to preserve the existing positional constructor contract.
    physical_constraints: List[PhysicalConstraint] = field(default_factory=list)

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
        return (
            len(self.violations) == 0
            and self.C_total >= self.tau_threshold
        )

    def _carrier_state(self) -> List[Dict[str, Any]]:
        """Capture every carrier component used by the group fusion."""
        state = []

        for carrier in self.carriers:
            if not isinstance(carrier, Phasor):
                raise TypeError(
                    "DeltaFragment carriers must contain Phasor instances."
                )

            state.append({
                "amplitude": carrier.A,
                "phase_rad": carrier.phi,
                "sample_count": carrier._m,
                "mean_vector": carrier._mean_vec,
            })

        return state

    def _canonical_state(self) -> Dict[str, Any]:
        """
        Capture all stored and derived verification state.

        Any change capable of changing the audit result or its interpretation
        changes this payload and therefore changes state_hash.
        """
        return {
            "schema_version": HASH_SCHEMA_VERSION,
            "delta_id": self.delta_id,
            "doc_id": self.doc_id,

            "inputs": self.inputs,
            "outputs": self.outputs,

            "coherence_inputs": {
                "C_K": self.C_K,
                "C_T": self.C_T,
                "ctr_density": self.ctr_density,
                "tau_threshold": self.tau_threshold,
            },

            "carriers": self._carrier_state(),

            "derived_verification": {
                "group_lock_r": self.group_lock_r,
                "C_ctr": self.score.C_ctr,
                "C_total": self.C_total,
                "E_total": self.E_total,
                "passed": self.passed,
            },

            "violations": list(self.violations),
            "upstream_hashes": list(self.upstream_hashes),

            "physical_constraints": [
                constraint.to_dict()
                for constraint in self.physical_constraints
            ],
        }

    @property
    def state_hash(self) -> str:
        """
        SHA-256 seal of the complete canonical verification state.

        `allow_nan=False` is enforced by canonical_sha256. A fragment
        containing NaN or infinity cannot receive a valid state hash.
        """
        return canonical_sha256(self._canonical_state())

    def to_audit_dict(self) -> Dict[str, Any]:
        """Serialize fragment into the canonical Spec_Sheet.md Section 6.2 schema."""
        return {
            "delta_id": self.delta_id,
            "doc_id": self.doc_id,

            "inputs": _normalize_for_hash(self.inputs),
            "outputs": _normalize_for_hash(self.outputs),

            "coherence": {
                "C_K": _normalize_for_hash(self.C_K),
                "C_T": _normalize_for_hash(self.C_T),
                "C_phi": _normalize_for_hash(self.group_lock_r),
                "C_ctr": _normalize_for_hash(self.score.C_ctr),
                "C_total": _normalize_for_hash(self.C_total),
                "E_distortion": _normalize_for_hash(self.E_total),
            },

            "physical_constraints": [
                _normalize_for_hash(constraint.to_dict())
                for constraint in self.physical_constraints
            ],

            "violations": list(self.violations),
            "passed": self.passed,
            "upstream_hashes": list(self.upstream_hashes),
            "state_hash": self.state_hash,
        }
```
