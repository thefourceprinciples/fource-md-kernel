"""
fource_md.cad_bridge
====================
Applied CAD & Manufacturing Bridge for Lumen Parametric Assemblies.

Translates CAD part specifications (plates, cylinders/rings, and pocketed
cradles) into deterministic DeltaFragment records backed by CIF-MS-000
material cards without altering the core 18-chapter textbook modules.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List

from .deltas.materials_ms import (
    MS_PRESET_DB,
    evaluate_ms_material,
    resolve_ms_preset_key,
)
from .ledger import DeltaFragment

METRIC_FASTENER_HOLES: Dict[str, Dict[str, float]] = {
    "M3": {"hole_dia_mm": 3.4, "At_mm2": 5.03, "pitch_mm": 0.50},
    "M4": {"hole_dia_mm": 4.5, "At_mm2": 8.78, "pitch_mm": 0.70},
    "M5-TAP": {"hole_dia_mm": 4.2, "At_mm2": 14.20, "pitch_mm": 0.80},
    "M5": {"hole_dia_mm": 5.5, "At_mm2": 14.20, "pitch_mm": 0.80},
    "M6-TAP": {"hole_dia_mm": 5.0, "At_mm2": 20.10, "pitch_mm": 1.00},
    "M6": {"hole_dia_mm": 6.6, "At_mm2": 20.10, "pitch_mm": 1.00},
    "M8": {"hole_dia_mm": 9.0, "At_mm2": 36.60, "pitch_mm": 1.25},
}


def infer_metric_fastener(hole_dia_mm: float, tol_mm: float = 0.15) -> str:
    """Matches a clearance or tap-drill hole diameter to a standard metric thread."""
    best_label = "CUSTOM"
    best_err = tol_mm + 1.0
    for label, spec in METRIC_FASTENER_HOLES.items():
        err = abs(hole_dia_mm - spec["hole_dia_mm"])
        if err <= tol_mm and err < best_err:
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
    """Computes outer-to-bore, outer-to-hole, and inner-cavity-to-hole walls."""
    r_bore = center_bore_mm / 2.0
    half_pocket = pocket_square_mm / 2.0

    if shape == "cylinder":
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
        primary_wall_mm = (
            (min(width_mm, depth_mm) / 2.0) - max(r_bore, half_pocket)
        )
        outer_hole_walls = [
            min(
                (width_mm / 2.0) - abs(float(h["x"])) - (float(h["dia_mm"]) / 2.0),
                (depth_mm / 2.0) - abs(float(h["y"])) - (float(h["dia_mm"]) / 2.0),
            )
            for h in holes
        ]
        inner_hole_walls: List[float] = []
         for h in holes:
            hx, hy = abs(float(h["x"])), abs(float(h["y"]))
            r_h = float(h["dia_mm"]) / 2.0
            if half_pocket > 0.0:
                dx = max(0.0, hx - half_pocket)
                dy = max(0.0, hy - half_pocket)
                if hx < half_pocket and hy < half_pocket:
                    dist_to_pocket = -min(half_pocket - hx, half_pocket - hy)
                else:
                    dist_to_pocket = math.hypot(dx, dy)
                # Also check axis-aligned flange strip if hole lies along a thin pocket wall
                if hx < half_pocket + r_h and hy < half_pocket + r_h:
                    dist_to_pocket = min(dist_to_pocket, max(hx - half_pocket, hy - half_pocket))
                inner_hole_walls.append(dist_to_pocket - r_h)
               elif r_bore > 0.0:
                inner_hole_walls.append(
                    math.hypot(float(h["x"]), float(h["y"])) - r_bore - r_h
                )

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
    """Verifies a parametric CAD part ('plate', 'cylinder', or 'cradle') via CIF-MS + MD."""
    shape = str(part_spec.get("shape", "plate")).strip().lower()
    if shape not in {"plate", "cylinder", "cradle"}:
        raise ValueError(f"Unsupported CAD shape '{shape}' in cad_bridge")

    width_mm = float(part_spec.get("width_mm", 96.0))
    depth_mm = float(part_spec.get("depth_mm", 96.0))
    height_mm = float(part_spec.get("height_mm", 4.0))
    center_bore_mm = float(part_spec.get("center_bore_mm", 0.0))
    pocket_square_mm = float(part_spec.get("pocket_square_mm", 0.0))
    holes: List[Dict[str, Any]] = list(part_spec.get("holes") or [])
    raw_material = str(part_spec.get("material", "6061-T6 Aluminum"))

    preset_key = resolve_ms_preset_key(raw_material, default="6061_T6")
    ashby_mode = "SHAFT" if shape == "cylinder" else "PLATE"
    ms_state = evaluate_ms_material(preset_key, ashby_mode=ashby_mode)
    cte_um_mk = float(MS_PRESET_DB[preset_key]["cte"])
    rho_gcc = float(MS_PRESET_DB[preset_key]["rho"])

    walls = _compute_wall_metrics(
        shape, width_mm, depth_mm, center_bore_mm, pocket_square_mm, holes
    )

    # Pilkey finite-width stress concentration factor Kt around center bore
    if center_bore_mm > 0.0:
        rw = min(0.85, center_bore_mm / max(min(width_mm, depth_mm), 1e-6))
        kt = 3.0 - 3.14 * rw + 3.667 * (rw ** 2) - 1.527 * (rw ** 3)
    else:
        kt = 1.0

    # Constrained thermal hoop stress under optical/operational heating
    sigma_th_mpa = (ms_state.E_gpa * 1e3) * (cte_um_mk * 1e-6) * delta_T_K * kt
    sf_yield = ms_state.Sy_mpa / max(sigma_th_mpa, 1e-6)

    # Net solid volume & mass estimation
    if shape == "cylinder":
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
        violations.append(
            f"Minimum wall {walls['min_wall_mm']:.2f} mm < {min_wall_limit_mm:.2f} mm"
        )
    if sf_yield < sf_yield_limit:
        violations.append(
            f"Thermal yield SF {sf_yield:.2f} < {sf_yield_limit:.2f}"
        )

    ok = len(violations) == 0
    delta_tag = f"CAD-{shape.upper()}"
    return DeltaFragment(
        delta_tag,
        f"{part_spec.get('part_id', 'PART')}-MD-005",
        {
            "part_id": part_spec.get("part_id", "UNKNOWN"),
            "shape": shape,
            "preset_key": preset_key,
            "width_mm": width_mm,
            "depth_mm": depth_mm,
            "height_mm": height_mm,
            "center_bore_mm": center_bore_mm,
            "pocket_square_mm": pocket_square_mm,
            "hole_count": len(holes),
            "delta_T_K": delta_T_K,
        },
        {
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
        },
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
    """Audits a full multi-part CAD manifest and aggregates pass/hold status."""
    fragments = [evaluate_cad_part(p, delta_T_K=delta_T_K) for p in parts]
    flagged = [
        {"part_id": f.inputs["part_id"], "violations": f.violations}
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
