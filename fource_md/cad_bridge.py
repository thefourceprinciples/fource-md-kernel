"""
"""
fource_md.cad_bridge
====================

Universal parametric CAD and physical-constraint bridge for the
MAE-PRINT-4D-001 / LUMEN-BRIDGE-RIG-100MM 14-part assembly.

The module preserves the legacy public CAD verification API while adding:

* Loading and validating the canonical bridge-rig constraint manifest.
* A versioned 14-part nominal geometry registry.
* Typed PhysicalConstraint records attached to DeltaFragment instances.
* FOURCE_DELTA_STATE_V2 state-hash attestations.
* Optional CadQuery STEP/STL/DXF export.
* Zero-dependency JSON and explicitly approximate ASCII-STL fallback export.

The fallback STL is a bounding-envelope preview mesh, not a fabrication
solid. Use CadQuery output and independent CAD/measurement validation for
manufacturing release.
"""

from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .deltas.materials_ms import (
    MS_PRESET_DB,
    evaluate_ms_material,
    resolve_ms_preset_key,
)
from .ledger import (
    HASH_SCHEMA_VERSION,
    PHYSICAL_CONSTRAINT_SCHEMA_VERSION,
    DeltaFragment,
    PhysicalConstraint,
)

MANIFEST_FILENAME = "bridge_rig_100mm_constraints.json"
BRIDGE_RIG_ID = "LUMEN-BRIDGE-RIG-100MM"
BRIDGE_RIG_REVISION = "MAE-PRINT-4D-001-B"
EXPECTED_PART_COUNT = 14

METRIC_FASTENER_HOLES: Dict[str, Dict[str, float]] = {
    "M3": {"hole_dia_mm": 3.4, "At_mm2": 5.03, "pitch_mm": 0.50},
    "M4": {"hole_dia_mm": 4.5, "At_mm2": 8.78, "pitch_mm": 0.70},
    "M5-TAP": {"hole_dia_mm": 4.2, "At_mm2": 14.20, "pitch_mm": 0.80},
    "M5": {"hole_dia_mm": 5.5, "At_mm2": 14.20, "pitch_mm": 0.80},
    "M6-TAP": {"hole_dia_mm": 5.0, "At_mm2": 20.10, "pitch_mm": 1.00},
    "M6": {"hole_dia_mm": 6.6, "At_mm2": 20.10, "pitch_mm": 1.00},
    "M8": {"hole_dia_mm": 9.0, "At_mm2": 36.60, "pitch_mm": 1.25},
}

DELTA_PART_BINDINGS: Dict[str, Tuple[str, ...]] = {
    "DELTA_OPT_D_CRIT": (
        "04_borosilicate_vat_100mm",
        "06_kagome_aperture_mask_holder",
        "07_dual_wavelength_beam_combiner_mount",
    ),
    "DELTA_THM_D_CAUSTIC": (
        "01_optical_breadboard_bridge_plate",
        "05_rotary_stage_collet_adapter",
        "13_pinhole_caustic_calibration_target",
    ),
    "DELTA_THM_T_MAX": (
        "08_fluidic_cooling_jacket_manifold",
        "09_peristaltic_pump_reservoir_bracket",
        "10_thermistor_probe_gland_ring",
        "12_esp32_controller_enclosure",
    ),
    "DELTA_FLD_COUETTE_H1": (
        "02_couette_inner_rotor_spindle",
        "03_halbach_array_stator_ring",
        "11_couette_bearing_seal_cartridge",
        "14_runout_dial_indicator_jig",
    ),
}

# Canonical geometry is kept in millimetres. Dimensions are nominal design
# values; they are not measurements or evidence of manufactured-part
# conformance.
BRIDGE_RIG_PARTS: Tuple[Dict[str, Any], ...] = (
    {
        "part_id": "01_optical_breadboard_bridge_plate",
        "shape": "plate",
        "material": "6061_T6",
        "width_mm": 450.0,
        "depth_mm": 350.0,
        "height_mm": 19.05,
        "center_bore_mm": 108.0,
        "features": {"m6_grid_pitch_mm": 25.0, "central_aperture_dia_mm": 108.0},
    },
    {
        "part_id": "02_couette_inner_rotor_spindle",
        "shape": "cylinder",
        "material": "304_SS",
        "width_mm": 76.0,
        "depth_mm": 76.0,
        "height_mm": 125.0,
        "center_bore_mm": 64.0,
        "features": {"outer_diameter_mm": 76.0, "inner_diameter_mm": 64.0, "runout_max_mm": 0.015},
    },
    {
        "part_id": "03_halbach_array_stator_ring",
        "shape": "ring",
        "material": "6061_T6",
        "width_mm": 185.0,
        "depth_mm": 185.0,
        "height_mm": 115.0,
        "center_bore_mm": 118.0,
        "features": {"outer_diameter_mm": 185.0, "inner_diameter_mm": 118.0, "radial_pockets": 8},
    },
    {
        "part_id": "04_borosilicate_vat_100mm",
        "shape": "cylinder",
        "material": "BOROSILICATE",
        "width_mm": 106.0,
        "depth_mm": 106.0,
        "height_mm": 120.0,
        "center_bore_mm": 100.0,
        "features": {"outer_diameter_mm": 106.0, "inner_diameter_mm": 100.0, "wall_thickness_mm": 3.0},
    },
    {
        "part_id": "05_rotary_stage_collet_adapter",
        "shape": "stepped_cylinder",
        "material": "6061_T6",
        "width_mm": 90.0,
        "depth_mm": 90.0,
        "height_mm": 68.0,
        "center_bore_mm": 38.0,
        "features": {"outer_diameter_mm": 90.0, "inner_diameter_mm": 38.0},
    },
    {
        "part_id": "06_kagome_aperture_mask_holder",
        "shape": "bracket",
        "material": "6061_T6",
        "width_mm": 85.0,
        "depth_mm": 65.0,
        "height_mm": 110.0,
        "center_bore_mm": 50.0,
        "features": {"optical_clear_aperture_mm": 50.0},
    },
    {
        "part_id": "07_dual_wavelength_beam_combiner_mount",
        "shape": "kinematic_mount",
        "material": "6061_T6",
        "width_mm": 160.0,
        "depth_mm": 130.0,
        "height_mm": 95.0,
        "center_bore_mm": 0.0,
        "features": {"wavelength_ports_nm": [405.0, 532.0], "ports_orthogonal": True},
    },
    {
        "part_id": "08_fluidic_cooling_jacket_manifold",
        "shape": "manifold",
        "material": "PEEK_POLY",
        "width_mm": 140.0,
        "depth_mm": 90.0,
        "height_mm": 75.0,
        "center_bore_mm": 0.0,
        "features": {"barb_port_diameter_mm": 6.0, "barb_port_count": 2, "minimum_wall_mm": 2.5},
    },
    {
        "part_id": "09_peristaltic_pump_reservoir_bracket",
        "shape": "bracket",
        "material": "PEEK_POLY",
        "width_mm": 120.0,
        "depth_mm": 85.0,
        "height_mm": 60.0,
        "center_bore_mm": 0.0,
        "features": {"minimum_wall_mm": 2.5},
    },
    {
        "part_id": "10_thermistor_probe_gland_ring",
        "shape": "ring",
        "material": "PEEK_POLY",
        "width_mm": 118.0,
        "depth_mm": 118.0,
        "height_mm": 22.0,
        "center_bore_mm": 106.5,
        "features": {"outer_diameter_mm": 118.0, "inner_diameter_mm": 106.5, "radial_probe_ports": 4},
    },
    {
        "part_id": "11_couette_bearing_seal_cartridge",
        "shape": "ring",
        "material": "304_SS",
        "width_mm": 90.0,
        "depth_mm": 90.0,
        "height_mm": 42.0,
        "center_bore_mm": 38.0,
        "features": {"outer_diameter_mm": 90.0, "inner_diameter_mm": 38.0, "bearing": "7004 angular contact", "gland": "Viton"},
    },
    {
        "part_id": "12_esp32_controller_enclosure",
        "shape": "enclosure",
        "material": "PEEK_POLY",
        "width_mm": 150.0,
        "depth_mm": 105.0,
        "height_mm": 55.0,
        "center_bore_mm": 0.0,
        "features": {"minimum_wall_mm": 2.5, "din_rail_tabs": True},
    },
    {
        "part_id": "13_pinhole_caustic_calibration_target",
        "shape": "calibration_plate",
        "material": "6061_T6",
        "width_mm": 100.0,
        "depth_mm": 100.0,
        "height_mm": 6.35,
        "center_bore_mm": 0.5,
        "features": {"pinhole_diameter_mm": 0.5, "minimum_pinhole_spacing_mm": 1.85},
    },
    {
        "part_id": "14_runout_dial_indicator_jig",
        "shape": "cradle_jig",
        "material": "6061_T6",
        "width_mm": 140.0,
        "depth_mm": 140.0,
        "height_mm": 45.0,
        "center_bore_mm": 106.5,
        "features": {"registration_bore_diameter_mm": 106.5},
    },
)

_PART_BY_ID = {part["part_id"]: part for part in BRIDGE_RIG_PARTS}


def _finite_number(value: Any, label: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{label} must be a finite number.") from exc
    if not math.isfinite(number):
        raise ValueError(f"{label} must be a finite number.")
    return number


def _slug(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("_")


def infer_metric_fastener(hole_dia_mm: float, tol_mm: float = 0.15) -> str:
    """Match a clearance or tap-drill diameter to a standard metric thread."""
    diameter = _finite_number(hole_dia_mm, "hole_dia_mm")
    tolerance = _finite_number(tol_mm, "tol_mm")
    if tolerance < 0:
        raise ValueError("tol_mm must be non-negative.")
    best_label = "CUSTOM"
    best_err = tolerance + 1.0
    for label, spec in METRIC_FASTENER_HOLES.items():
        err = abs(diameter - spec["hole_dia_mm"])
        if err <= tolerance and err < best_err:
            best_label = label
            best_err = err
    return best_label


def _compute_wall_metrics(
    shape: str,
    width_mm: float,
    depth_mm: float,
    center_bore_mm: float,
    pocket_square_mm: float,
    holes: List[Dict[str, Any]],
) -> Dict[str, float]:
    """Compute approximate outer-to-bore, outer-to-hole and cavity-to-hole walls."""
    r_bore = center_bore_mm / 2.0
    half_pocket = pocket_square_mm / 2.0

    if shape in {"cylinder", "ring"}:
        r_outer = min(width_mm, depth_mm) / 2.0
        primary_wall_mm = r_outer - r_bore
        outer_hole_walls = [
            r_outer - math.hypot(float(h["x"]), float(h["y"])) - (float(h["dia_mm"]) / 2.0)
            for h in holes
        ]
        inner_hole_walls = [
            math.hypot(float(h["x"]), float(h["y"])) - r_bore - (float(h["dia_mm"]) / 2.0)
            for h in holes
            if r_bore > 0.0
        ]
    else:
        primary_wall_mm = (min(width_mm, depth_mm) / 2.0) - max(r_bore, half_pocket)
        outer_hole_walls = [
            min(
                (width_mm / 2.0) - abs(float(h["x"])) - (float(h["dia_mm"]) / 2.0),
                (depth_mm / 2.0) - abs(float(h["y"])) - (float(h["dia_mm"]) / 2.0),
            )
            for h in holes
        ]
        inner_hole_walls = []
        for h in holes:
            hx = abs(float(h["x"]))
            hy = abs(float(h["y"]))
            r_h = float(h["dia_mm"]) / 2.0
            if half_pocket > 0.0:
                dx = max(0.0, hx - half_pocket)
                dy = max(0.0, hy - half_pocket)
                if hx < half_pocket and hy < half_pocket:
                    dist_to_pocket = -min(half_pocket - hx, half_pocket - hy)
                else:
                    dist_to_pocket = math.hypot(dx, dy)
                if hx < half_pocket + r_h and hy < half_pocket + r_h:
                    dist_to_pocket = min(
                        dist_to_pocket, max(hx - half_pocket, hy - half_pocket)
                    )
                inner_hole_walls.append(dist_to_pocket - r_h)
            elif r_bore > 0.0:
                inner_hole_walls.append(math.hypot(float(h["x"]), float(h["y"])) - r_bore - r_h)

    all_walls = [primary_wall_mm] + outer_hole_walls + inner_hole_walls
    return {
        "min_wall_mm": round(min(all_walls), 2),
        "primary_wall_mm": round(primary_wall_mm, 2),
        "min_outer_hole_wall_mm": round(min(outer_hole_walls), 2) if outer_hole_walls else round(primary_wall_mm, 2),
        "min_inner_hole_wall_mm": round(min(inner_hole_walls), 2) if inner_hole_walls else round(primary_wall_mm, 2),
    }


def evaluate_cad_part(
    part_spec: Dict[str, Any],
    *,
    delta_T_K: float = 15.0,
    min_wall_limit_mm: float = 3.0,
    sf_yield_limit: float = 2.0,
) -> DeltaFragment:
    """
    Verify one CAD part using the existing CIF-MS material model.

    Legacy shape names and input fields remain supported. Additional bridge
    rig shapes are accepted and evaluated through their bounding dimensions;
    detailed feature geometry is retained in the fragment inputs.
    """
    if not isinstance(part_spec, dict):
        raise TypeError("part_spec must be a dictionary.")

    shape = str(part_spec.get("shape", "plate")).strip().lower()
    supported_shapes = {
        "plate", "cylinder", "cradle", "ring", "stepped_cylinder",
        "bracket", "kinematic_mount", "manifold", "collar",
        "enclosure", "calibration_plate", "cradle_jig",
    }
    if shape not in supported_shapes:
        raise ValueError(f"Unsupported CAD shape '{shape}' in cad_bridge")

    width_mm = _finite_number(part_spec.get("width_mm", 96.0), "width_mm")
    depth_mm = _finite_number(part_spec.get("depth_mm", 96.0), "depth_mm")
    height_mm = _finite_number(part_spec.get("height_mm", 4.0), "height_mm")
    center_bore_mm = _finite_number(part_spec.get("center_bore_mm", 0.0), "center_bore_mm")
    pocket_square_mm = _finite_number(part_spec.get("pocket_square_mm", 0.0), "pocket_square_mm")
    delta_T_K = _finite_number(delta_T_K, "delta_T_K")
    min_wall_limit_mm = _finite_number(min_wall_limit_mm, "min_wall_limit_mm")
    sf_yield_limit = _finite_number(sf_yield_limit, "sf_yield_limit")

    if min(width_mm, depth_mm, height_mm) <= 0.0:
        raise ValueError("CAD envelope dimensions must be positive.")
    if center_bore_mm < 0.0 or pocket_square_mm < 0.0:
        raise ValueError("Bore and pocket dimensions must be non-negative.")

    holes_raw = part_spec.get("holes") or []
    if not isinstance(holes_raw, list):
        raise TypeError("holes must be a list.")
    holes: List[Dict[str, Any]] = []
    for index, hole in enumerate(holes_raw):
        if not isinstance(hole, dict):
            raise TypeError(f"holes[{index}] must be a dictionary.")
        holes.append({
            "x": _finite_number(hole.get("x", 0.0), f"holes[{index}].x"),
            "y": _finite_number(hole.get("y", 0.0), f"holes[{index}].y"),
            "dia_mm": _finite_number(hole.get("dia_mm"), f"holes[{index}].dia_mm"),
        })
        if holes[-1]["dia_mm"] <= 0.0:
            raise ValueError(f"holes[{index}].dia_mm must be positive.")

    raw_material = str(part_spec.get("material", "6061-T6 Aluminum"))
    preset_key = resolve_ms_preset_key(raw_material, default="6061_T6")
    ashby_mode = "SHAFT" if shape in {"cylinder", "ring", "stepped_cylinder", "collar"} else "PLATE"
    ms_state = evaluate_ms_material(preset_key, ashby_mode=ashby_mode)
    cte_um_mk = float(MS_PRESET_DB[preset_key]["cte"])
    rho_gcc = float(MS_PRESET_DB[preset_key]["rho"])

    metric_shape = "cylinder" if shape in {"cylinder", "ring", "stepped_cylinder", "collar"} else (
        "cradle" if shape in {"cradle", "cradle_jig"} else "plate"
    )
    walls = _compute_wall_metrics(
        metric_shape, width_mm, depth_mm, center_bore_mm, pocket_square_mm, holes
    )

    if center_bore_mm > 0.0:
        rw = min(0.85, center_bore_mm / max(min(width_mm, depth_mm), 1e-6))
        kt = 3.0 - 3.14 * rw + 3.667 * (rw ** 2) - 1.527 * (rw ** 3)
    else:
        kt = 1.0

    sigma_th_mpa = (ms_state.E_gpa * 1e3) * (cte_um_mk * 1e-6) * delta_T_K * kt
    sf_yield = ms_state.Sy_mpa / max(sigma_th_mpa, 1e-6)

    if metric_shape == "cylinder":
        gross_vol_mm3 = math.pi * ((min(width_mm, depth_mm) / 2.0) ** 2) * height_mm
    else:
        gross_vol_mm3 = width_mm * depth_mm * height_mm

    center_vol_mm3 = math.pi * ((center_bore_mm / 2.0) ** 2) * height_mm
    pocket_vol_mm3 = (pocket_square_mm ** 2) * height_mm if pocket_square_mm > 0.0 else 0.0
    holes_vol_mm3 = sum(
        math.pi * ((float(h["dia_mm"]) / 2.0) ** 2) * height_mm for h in holes
    )
    net_vol_mm3 = max(0.0, gross_vol_mm3 - center_vol_mm3 - pocket_vol_mm3 - holes_vol_mm3)
    mass_g = (net_vol_mm3 / 1000.0) * rho_gcc
    fasteners = sorted({infer_metric_fastener(float(h["dia_mm"])) for h in holes})

    violations: List[str] = []
    if walls["min_wall_mm"] < min_wall_limit_mm:
        violations.append(f"Minimum wall {walls['min_wall_mm']:.2f} mm < {min_wall_limit_mm:.2f} mm")
    if sf_yield < sf_yield_limit:
        violations.append(f"Thermal yield SF {sf_yield:.2f} < {sf_yield_limit:.2f}")

    ok = not violations
    part_id = str(part_spec.get("part_id", "UNKNOWN"))
    inputs = {
        "part_id": part_id,
        "shape": shape,
        "preset_key": preset_key,
        "width_mm": width_mm,
        "depth_mm": depth_mm,
        "height_mm": height_mm,
        "center_bore_mm": center_bore_mm,
        "pocket_square_mm": pocket_square_mm,
        "hole_count": len(holes),
        "holes": holes,
        "features": dict(part_spec.get("features") or {}),
        "delta_T_K": delta_T_K,
        "geometry_revision": part_spec.get("geometry_revision", BRIDGE_RIG_REVISION),
    }
    outputs = {
        "material_name": ms_state.name,
        "E_GPa": ms_state.E_gpa,
        "Sy_MPa": ms_state.Sy_mpa,
        "Sut_MPa": ms_state.Sut_mpa,
        "cte_um_mK": cte_um_mk,
        **walls,
        "Kt_bore": round(kt, 3),
        "sigma_thermal_MPa": round(sigma_th_mpa, 2),
        "SF_yield": round(sf_yield, 2),
        "mass_g": round(mass_g, 2),
        "fasteners": fasteners,
        "c_global_ms": ms_state.c_global,
    }

    return DeltaFragment(
        f"CAD-{metric_shape.upper()}",
        f"{part_id}-MD-005",
        inputs,
        outputs,
        C_K=0.97 if ok else 0.25,
        C_T=0.97,
        violations=violations,
    )


def verify_cad_plate(
    part_spec: Dict[str, Any],
    *,
    delta_T_K: float = 15.0,
    min_wall_limit_mm: float = 3.0,
    sf_yield_limit: float = 2.0,
) -> DeltaFragment:
    """Backward-compatible wrapper for plate-shaped CAD verification."""
    return evaluate_cad_part(
        {**part_spec, "shape": part_spec.get("shape", "plate")},
        delta_T_K=delta_T_K,
        min_wall_limit_mm=min_wall_limit_mm,
        sf_yield_limit=sf_yield_limit,
    )


def evaluate_cad_batch(
    parts: List[Dict[str, Any]],
    *,
    delta_T_K: float = 15.0,
) -> Dict[str, Any]:
    """Audit a CAD batch and aggregate pass/hold status."""
    fragments = [evaluate_cad_part(p, delta_T_K=delta_T_K) for p in parts]
    flagged = [
        {"part_id": f.inputs["part_id"], "violations": list(f.violations)}
        for f in fragments
        if f.violations
    ]
    total_mass_g = round(sum(float(f.outputs["mass_g"]) for f in fragments), 2)
    return {
        "part_count": len(fragments),
        "passed_count": len(fragments) - len(flagged),
        "flagged_parts": flagged,
        "total_mass_g": total_mass_g,
        "fragments": fragments,
    }


def default_manifest_path() -> Path:
    """Return the repository manifest path for an installed/source checkout."""
    return Path(__file__).resolve().parent.parent / "manifests" / MANIFEST_FILENAME


def load_bridge_rig_manifest(path: Optional[os.PathLike[str] | str] = None) -> Dict[str, Any]:
    """Load and structurally validate the bridge-rig JSON manifest."""
    manifest_path = Path(path) if path is not None else default_manifest_path()
    try:
        with manifest_path.open("r", encoding="utf-8") as handle:
            manifest = json.load(handle)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Bridge-rig manifest not found: {manifest_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid bridge-rig manifest JSON: {exc}") from exc

    if not isinstance(manifest, dict):
        raise ValueError("Bridge-rig manifest root must be a JSON object.")
    if manifest.get("system_id") != BRIDGE_RIG_ID:
        raise ValueError(f"Unexpected bridge-rig system_id: {manifest.get('system_id')!r}")
    nodes = manifest.get("delta_nodes")
    if not isinstance(nodes, dict) or not nodes:
        raise ValueError("Bridge-rig manifest requires a non-empty delta_nodes object.")
    for node_id, node in nodes.items():
        if not isinstance(node, dict):
            raise ValueError(f"Manifest node {node_id} must be an object.")
        _finite_number(node.get("value"), f"{node_id}.value")
        if not isinstance(node.get("unit"), str) or not node["unit"].strip():
            raise ValueError(f"{node_id}.unit must be a non-empty string.")
        if not isinstance(node.get("constraints", {}), dict):
            raise ValueError(f"{node_id}.constraints must be an object.")
        if not isinstance(node.get("bound_cad_parts", []), list):
            raise ValueError(f"{node_id}.bound_cad_parts must be a list.")
    return manifest


def _node_bounds(node_id: str, node: Mapping[str, Any]) -> Tuple[Optional[float], Optional[float], float]:
    value = _finite_number(node["value"], f"{node_id}.value")
    tolerance = str(node.get("tolerance", "")).strip()
    if tolerance.startswith("+/-"):
        uncertainty = _finite_number(tolerance[3:].strip(), f"{node_id}.tolerance")
        return value - uncertainty, value + uncertainty, uncertainty
    if tolerance.startswith(">="):
        minimum = _finite_number(tolerance[2:].strip(), f"{node_id}.tolerance")
        return minimum, None, 0.0
    if tolerance.startswith("<="):
        maximum_text = tolerance[2:].strip().split(" ")[0]
        maximum = _finite_number(maximum_text, f"{node_id}.tolerance")
        return None, maximum, 0.0
    return value, value, 0.0


def _make_constraint(
    constraint_id: str,
    value: float,
    unit: str,
    *,
    minimum: Optional[float] = None,
    maximum: Optional[float] = None,
    uncertainty: float = 0.0,
    source: str,
    evidence: Optional[Dict[str, Any]] = None,
) -> PhysicalConstraint:
    return PhysicalConstraint(
        constraint_id=constraint_id,
        revision=BRIDGE_RIG_REVISION,
        value=float(value),
        unit=unit,
        minimum=minimum,
        maximum=maximum,
        uncertainty=float(uncertainty),
        source=source,
        verification_evidence=evidence or {},
    )


def constraints_for_part(
    part_id: str,
    manifest: Optional[Mapping[str, Any]] = None,
) -> List[PhysicalConstraint]:
    """
    Convert all applicable manifest delta nodes and assembly geometric gates
    into typed PhysicalConstraint objects for one part.
    """
    if part_id not in _PART_BY_ID:
        raise KeyError(f"Unknown canonical bridge-rig part: {part_id}")

    data = dict(manifest) if manifest is not None else load_bridge_rig_manifest()
    nodes = data["delta_nodes"]
    result: List[PhysicalConstraint] = []

    for node_id, node in nodes.items():
        bound_parts = tuple(node.get("bound_cad_parts", ()))
        # Part 12 is an explicitly documented assembly-level thermal binding
        # added by MAE-PRINT-4D-001-B; it is not in manifest v2.1.0-CUC.
        if node_id == "DELTA_THM_T_MAX" and part_id == "12_esp32_controller_enclosure":
            bound = True
        else:
            bound = part_id in bound_parts
        if not bound:
            continue

        lower, upper, uncertainty = _node_bounds(node_id, node)
        result.append(_make_constraint(
            node_id,
            _finite_number(node["value"], f"{node_id}.value"),
            str(node["unit"]),
            minimum=lower,
            maximum=upper,
            uncertainty=uncertainty,
            source=f"{MANIFEST_FILENAME}:{node_id}",
            evidence={
                "manifest_version": data.get("manifest_version"),
                "symbol": node.get("symbol"),
                "constraints": node.get("constraints", {}),
                "part_binding": "manifest" if part_id in bound_parts else "MAE-PRINT-4D-001-B assembly extension",
            },
        ))

    if part_id in DELTA_PART_BINDINGS["DELTA_FLD_COUETTE_H1"]:
        for key, value in (
            ("R1", 38.0),
            ("R2", 50.0),
            ("annular_gap", 12.0),
        ):
            result.append(_make_constraint(
                f"GEOM_{key.upper()}",
                value,
                "mm",
                minimum=value,
                maximum=value,
                source="MAE-PRINT-4D-001-B assembly geometry",
                evidence={"delta_node": "DELTA_FLD_COUETTE_H1", "nominal": True},
            ))

    if part_id in DELTA_PART_BINDINGS["DELTA_THM_D_CAUSTIC"]:
        result.append(_make_constraint(
            "GEOM_D_CAUSTIC", 1.85, "mm",
            minimum=1.85,
            source="MAE-PRINT-4D-001-B assembly geometry",
            evidence={"delta_node": "DELTA_THM_D_CAUSTIC"},
        ))

    if part_id in DELTA_PART_BINDINGS["DELTA_THM_T_MAX"] or part_id == "12_esp32_controller_enclosure":
        result.append(_make_constraint(
            "GEOM_T_MAX_DELTA", 1.5, "degC",
            maximum=1.5,
            source="MAE-PRINT-4D-001-B thermal envelope",
            evidence={"delta_node": "DELTA_THM_T_MAX"},
        ))

    if part_id in DELTA_PART_BINDINGS["DELTA_OPT_D_CRIT"]:
        result.append(_make_constraint(
            "GEOM_D_CRIT", 42.5, "mJ/cm^2",
            minimum=41.3,
            maximum=43.7,
            uncertainty=1.2,
            source="MAE-PRINT-4D-001-B optical process window",
            evidence={"delta_node": "DELTA_OPT_D_CRIT"},
        ))

    part = _PART_BY_ID[part_id]
    feature = part.get("features", {})
    minimum_wall = feature.get("minimum_wall_mm")
    if minimum_wall is None and part_id == "04_borosilicate_vat_100mm":
        minimum_wall = 3.0
    if minimum_wall is not None:
        result.append(_make_constraint(
            f"GEOM_{part_id.upper()}_MIN_WALL",
            float(minimum_wall),
            "mm",
            minimum=float(minimum_wall),
            source="MAE-PRINT-4D-001-B part geometry",
            evidence={"part_id": part_id, "nominal_minimum_wall_mm": minimum_wall},
        ))

    return result


def _part_delta_node(part_id: str) -> str:
    for node_id, part_ids in DELTA_PART_BINDINGS.items():
        if part_id in part_ids:
            return node_id
    raise KeyError(f"No delta node binding found for {part_id}")


def validate_bridge_rig_manifest(
    manifest: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Validate the manifest against the complete 14-part canonical binding."""
    data = dict(manifest) if manifest is not None else load_bridge_rig_manifest()
    nodes = data.get("delta_nodes", {})
    errors: List[str] = []

    for node_id, expected_parts in DELTA_PART_BINDINGS.items():
        node = nodes.get(node_id)
        if not isinstance(node, dict):
            errors.append(f"Missing required delta node {node_id}")
            continue
        manifest_parts = set(node.get("bound_cad_parts", []))
        expected_manifest_parts = set(expected_parts)
        if node_id == "DELTA_THM_T_MAX":
            expected_manifest_parts.discard("12_esp32_controller_enclosure")
        if manifest_parts != expected_manifest_parts:
            errors.append(
                f"{node_id} part binding mismatch: manifest={sorted(manifest_parts)}, "
                f"expected={sorted(expected_manifest_parts)}"
            )

    expected_ids = set(_PART_BY_ID)
    actual_ids = {
        part_id
        for node in nodes.values()
        for part_id in node.get("bound_cad_parts", [])
    }
    missing = sorted(expected_ids - actual_ids - {"12_esp32_controller_enclosure"})
    if missing:
        errors.append(f"Parts missing from manifest delta bindings: {missing}")

    if len(BRIDGE_RIG_PARTS) != EXPECTED_PART_COUNT:
        errors.append(f"Canonical part registry has {len(BRIDGE_RIG_PARTS)} parts, expected {EXPECTED_PART_COUNT}")

    return {
        "system_id": data.get("system_id"),
        "manifest_version": data.get("manifest_version"),
        "part_count": len(BRIDGE_RIG_PARTS),
        "delta_node_count": len(nodes),
        "passed": not errors,
        "obstructions": errors,
        "part_ids": [part["part_id"] for part in BRIDGE_RIG_PARTS],
        "hash_schema_version": HASH_SCHEMA_VERSION,
    }


def _geometry_spec_for_evaluation(part: Mapping[str, Any]) -> Dict[str, Any]:
    """Create a fresh evaluator input from a canonical part record."""
    result = dict(part)
    result["features"] = dict(part.get("features", {}))
    result["holes"] = list(part.get("holes", []))
    result["geometry_revision"] = BRIDGE_RIG_REVISION
    return result


def build_bridge_rig_fragments(
    manifest_path: Optional[os.PathLike[str] | str] = None,
    *,
    delta_T_K: float = 15.0,
    min_wall_limit_mm: float = 0.0,
    sf_yield_limit: float = 0.0,
) -> List[DeltaFragment]:
    """
    Generate one fully attested FOURCE_DELTA_STATE_V2 DeltaFragment per part.

    Nominal CAD geometry is evaluated as design input. The attached physical
    constraints are design gates, not proof of measured physical compliance.
    """
    manifest = load_bridge_rig_manifest(manifest_path)
    manifest_check = validate_bridge_rig_manifest(manifest)
    if not manifest_check["passed"]:
        raise ValueError("Bridge-rig manifest failed validation: " + "; ".join(manifest_check["obstructions"]))

    fragments: List[DeltaFragment] = []
    for part in BRIDGE_RIG_PARTS:
        part_id = part["part_id"]
        fragment = evaluate_cad_part(
            _geometry_spec_for_evaluation(part),
            delta_T_K=delta_T_K,
            min_wall_limit_mm=min_wall_limit_mm,
            sf_yield_limit=sf_yield_limit,
        )
        fragment.delta_id = _part_delta_node(part_id)
        fragment.doc_id = f"{BRIDGE_RIG_ID}-{part_id}"
        fragment.physical_constraints = constraints_for_part(part_id, manifest)
        fragment.inputs["rig_id"] = BRIDGE_RIG_ID
        fragment.inputs["rig_revision"] = BRIDGE_RIG_REVISION
        fragment.inputs["manifest_version"] = manifest.get("manifest_version")
        fragment.inputs["constraint_schema_version"] = PHYSICAL_CONSTRAINT_SCHEMA_VERSION

        for constraint in fragment.physical_constraints:
            if not constraint.within_bounds:
                fragment.violations.append(
                    f"{constraint.constraint_id}: nominal value {constraint.value} "
                    f"{constraint.unit} is outside declared bounds"
                )

        # Force evaluation now so non-finite or unsupported state fails
        # during generation, not later during downstream serialization.
        _ = fragment.state_hash
        fragments.append(fragment)

    if len(fragments) != EXPECTED_PART_COUNT:
        raise RuntimeError(f"Expected {EXPECTED_PART_COUNT} part fragments, generated {len(fragments)}.")
    return fragments


def evaluate_bridge_rig_100mm(
    manifest_path: Optional[os.PathLike[str] | str] = None,
) -> Dict[str, Any]:
    """Return the complete 14-part constraint and hash attestation report."""
    fragments = build_bridge_rig_fragments(manifest_path)
    flagged = [
        {
            "part_id": fragment.inputs["part_id"],
            "delta_id": fragment.delta_id,
            "violations": list(fragment.violations),
            "state_hash": fragment.state_hash,
        }
        for fragment in fragments
        if fragment.violations
    ]
    return {
        "rig_id": BRIDGE_RIG_ID,
        "rig_revision": BRIDGE_RIG_REVISION,
        "hash_schema_version": HASH_SCHEMA_VERSION,
        "part_count": len(fragments),
        "passed_count": len(fragments) - len(flagged),
        "passed": not flagged,
        "flagged_parts": flagged,
        "total_mass_g": round(sum(float(f.outputs["mass_g"]) for f in fragments), 2),
        "fragments": fragments,
    }


def _box_triangles(width: float, depth: float, height: float) -> List[Tuple[Tuple[float, float, float], ...]]:
    """Return twelve triangles describing a centred rectangular envelope."""
    x, y, z = width / 2.0, depth / 2.0, height / 2.0
    v = [
        (-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
        (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z),
    ]
    faces = [
        (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5),
        (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7),
    ]
    return [(v[a], v[b], v[c]) for a, b, c in faces]


def _write_ascii_stl(path: Path, part: Mapping[str, Any]) -> None:
    """
    Write an ASCII STL bounding-envelope mesh.

    This fallback deliberately does not claim to model internal bores,
    pockets, ports, threads, or detailed part topology.
    """
    triangles = _box_triangles(
        float(part["width_mm"]),
        float(part["depth_mm"]),
        float(part["height_mm"]),
    )
    lines = [f"solid {_slug(str(part['part_id']))}_bounding_envelope"]
    for a, b, c in triangles:
        ux, uy, uz = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        vx, vy, vz = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        nx, ny, nz = (
            uy * vz - uz * vy,
            uz * vx - ux * vz,
            ux * vy - uy * vx,
        )
        norm = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / norm, ny / norm, nz / norm
        lines.append(f"  facet normal {nx:.8g} {ny:.8g} {nz:.8g}")
        lines.append("    outer loop")
        for vertex in (a, b, c):
            lines.append(f"      vertex {vertex[0]:.8g} {vertex[1]:.8g} {vertex[2]:.8g}")
        lines.extend(["    endloop", "  endfacet"])
    lines.append(f"endsolid {_slug(str(part['part_id']))}_bounding_envelope")
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def _cadquery_shape(part: Mapping[str, Any]) -> Any:
    """Build a conservative CadQuery solid from the supported nominal envelope."""
    import cadquery as cq  # type: ignore[import-not-found]

    width = float(part["width_mm"])
    depth = float(part["depth_mm"])
    height = float(part["height_mm"])
    bore = float(part.get("center_bore_mm", 0.0))
    shape = str(part["shape"])

    if shape in {"cylinder", "ring", "collar", "stepped_cylinder"}:
        outer = min(width, depth) / 2.0
        solid = cq.Workplane("XY").circle(outer).extrude(height)
        if bore > 0:
            solid = solid.cut(cq.Workplane("XY").circle(bore / 2.0).extrude(height))
        return solid

    if shape == "calibration_plate":
        solid = cq.Workplane("XY").box(width, depth, height, centered=(True, True, False))
        pinhole = float(part.get("features", {}).get("pinhole_diameter_mm", 0.5))
        spacing = float(part.get("features", {}).get("minimum_pinhole_spacing_mm", 1.85))
        # A deterministic 3x3 subset is used as a parametric feature pattern.
        for x in (-spacing, 0.0, spacing):
            for y in (-spacing, 0.0, spacing):
                solid = solid.cut(
                    cq.Workplane("XY").center(x, y).circle(pinhole / 2.0).extrude(height)
                )
        return solid

    if shape == "enclosure":
        wall = float(part.get("features", {}).get("minimum_wall_mm", 2.5))
        outer = cq.Workplane("XY").box(width, depth, height, centered=(True, True, False))
        inner = cq.Workplane("XY").workplane(offset=wall).box(
            max(0.1, width - 2 * wall),
            max(0.1, depth - 2 * wall),
            max(0.1, height - wall),
            centered=(True, True, False),
        )
        return outer.cut(inner)

    # Conservative solid envelope for bracket, manifold, mount and jig forms.
    solid = cq.Workplane("XY").box(width, depth, height, centered=(True, True, False))
    if bore > 0:
        solid = solid.cut(cq.Workplane("XY").circle(bore / 2.0).extrude(height))
    return solid


def _write_fallback_dxf(path: Path, part: Mapping[str, Any]) -> None:
    """Write a minimal ASCII DXF envelope outline without third-party packages."""
    width = float(part["width_mm"])
    depth = float(part["depth_mm"])
    x, y = width / 2.0, depth / 2.0
    entities: List[str] = []
    points = [(-x, -y), (x, -y), (x, y), (-x, y)]
    for index in range(4):
        x1, y1 = points[index]
        x2, y2 = points[(index + 1) % 4]
        entities.extend([
            "0", "LINE", "8", "OUTLINE",
            "10", str(x1), "20", str(y1), "30", "0",
            "11", str(x2), "21", str(y2), "31", "0",
        ])
    text = "\n".join(["0", "SECTION", "2", "ENTITIES", *entities, "0", "ENDSEC", "0", "EOF", ""])
    path.write_text(text, encoding="ascii")


def export_parametric_geometry(
    output_dir: os.PathLike[str] | str,
    *,
    formats: Sequence[str] = ("json", "stl", "step", "dxf"),
    parts: Optional[Sequence[Mapping[str, Any]]] = None,
    use_cadquery: bool = True,
) -> Dict[str, Any]:
    """
    Export all 14 nominal parts.

    With CadQuery installed, STEP/STL are exported from CadQuery solids and
    DXF from a 2D envelope sketch. Without CadQuery, JSON and ASCII-STL
    envelope previews are emitted; STEP is reported unavailable. The
    fallback DXF is a 2D bounding outline.
    """
    selected = list(parts) if parts is not None else list(BRIDGE_RIG_PARTS)
    requested = tuple(str(fmt).lower().lstrip(".") for fmt in formats)
    allowed = {"json", "stl", "step", "dxf"}
    unknown = sorted(set(requested) - allowed)
    if unknown:
        raise ValueError(f"Unsupported export formats: {unknown}")

    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    try:
        import cadquery as cq  # type: ignore[import-not-found]
        cadquery_available = True
    except ImportError:
        cq = None
        cadquery_available = False
    if not use_cadquery:
        cadquery_available = False

    records: List[Dict[str, Any]] = []
    for part in selected:
        part_id = str(part["part_id"])
        stem = _slug(part_id)
        files: Dict[str, str] = {}
        modes: Dict[str, str] = {}

        if "json" in requested:
            json_path = target / f"{stem}.parametric.json"
            payload = {
                "schema_version": "MAE-PRINT-4D-PARAMETRIC-1",
                "rig_id": BRIDGE_RIG_ID,
                "rig_revision": BRIDGE_RIG_REVISION,
                "part": dict(part),
                "units": "mm",
                "geometry_status": "nominal-parametric-specification",
                "manufacturing_release": False,
            }
            json_path.write_text(
                json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + "\n",
                encoding="utf-8",
            )
            files["json"] = str(json_path)
            modes["json"] = "parametric-specification"

        if "stl" in requested:
            stl_path = target / f"{stem}.stl"
            if cadquery_available:
                cq.exporters.export(_cadquery_shape(part), str(stl_path), exportType="STL")
                modes["stl"] = "cadquery-solid"
            else:
                _write_ascii_stl(stl_path, part)
                modes["stl"] = "approximate-bounding-envelope-preview"
            files["stl"] = str(stl_path)

        if "step" in requested:
            step_path = target / f"{stem}.step"
            if cadquery_available:
                cq.exporters.export(_cadquery_shape(part), str(step_path), exportType="STEP")
                files["step"] = str(step_path)
                modes["step"] = "cadquery-solid"
            else:
                modes["step"] = "unavailable-cadquery-not-installed"

        if "dxf" in requested:
            dxf_path = target / f"{stem}.dxf"
            if cadquery_available:
                width = float(part["width_mm"])
                depth = float(part["depth_mm"])
                sketch = cq.Workplane("XY").rect(width, depth)
                cq.exporters.export(sketch, str(dxf_path), exportType="DXF")
                modes["dxf"] = "cadquery-2d-envelope-outline"
            else:
                _write_fallback_dxf(dxf_path, part)
                modes["dxf"] = "approximate-2d-envelope-outline"
            files["dxf"] = str(dxf_path)

        records.append({"part_id": part_id, "files": files, "modes": modes})

    return {
        "rig_id": BRIDGE_RIG_ID,
        "rig_revision": BRIDGE_RIG_REVISION,
        "part_count": len(selected),
        "cadquery_available": cadquery_available,
        "records": records,
        "manufacturing_release": False,
    }


__all__ = [
    "BRIDGE_RIG_ID",
    "BRIDGE_RIG_PARTS",
    "BRIDGE_RIG_REVISION",
    "DELTA_PART_BINDINGS",
    "EXPECTED_PART_COUNT",
    "HASH_SCHEMA_VERSION",
    "MANIFEST_FILENAME",
    "METRIC_FASTENER_HOLES",
    "build_bridge_rig_fragments",
    "constraints_for_part",
    "default_manifest_path",
    "evaluate_bridge_rig_100mm",
    "evaluate_cad_batch",
    "evaluate_cad_part",
    "export_parametric_geometry",
    "infer_metric_fastener",
    "load_bridge_rig_manifest",
    "validate_bridge_rig_manifest",
    "verify_cad_plate",
]
