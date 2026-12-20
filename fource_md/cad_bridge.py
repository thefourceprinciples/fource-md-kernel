"""
fource_md.cad_bridge
====================
Applied CAD & Manufacturing Bridge for Lumen Parametric Assemblies.

Translates CAD part specifications (plates, optical apertures, mounting hole
arrays, and multi-part tolerance stacks) into deterministic DeltaFragment
records backed by CIF-MS-000 material cards without altering the core
18-chapter textbook modules.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from .deltas.materials_ms import (
    MS_PRESET_DB,
    evaluate_ms_material,
    resolve_ms_preset_key,
)
from .ledger import DeltaFragment


METRIC_CLEARANCE_FASTENERS: Dict[str, Dict[str, float]] = {
    "M3": {"hole_dia_mm": 3.4, "At_mm2": 5.03, "pitch_mm": 0.50},
    "M4": {"hole_dia_mm": 4.5, "At_mm2": 8.78, "pitch_mm": 0.70},
    "M5": {"hole_dia_mm": 5.5, "At_mm2": 14.20, "pitch_mm": 0.80},
    "M6": {"hole_dia_mm": 6.6, "At_mm2": 20.10, "pitch_mm": 1.00},
    "M8": {"hole_dia_mm": 9.0, "At_mm2": 36.60, "pitch_mm": 1.25},
}


def infer_metric_fastener(hole_dia_mm: float, tol_mm: float = 0.25) -> str:
    """Matches a close-fit clearance hole diameter to a standard metric screw."""
    for label, spec in METRIC_CLEARANCE_FASTENERS.items():
        if abs(hole_dia_mm - spec["hole_dia_mm"]) <= tol_mm:
            return label
    return "CUSTOM"


def verify_cad_plate(
    part_spec: Dict[str, Any],
    *,
    delta_T_K: float = 15.0,
    min_wall_limit_mm: float = 3.0,
    sf_yield_limit: float = 2.0,
) -> DeltaFragment:
    """Verifies a parametric CAD plate (e.g., optical pinhole target) via CIF-MS + MD."""
    width_mm = float(part_spec.get("width_mm", 96.0))
    depth_mm = float(part_spec.get("depth_mm", 96.0))
    height_mm = float(part_spec.get("height_mm", 4.0))
    center_bore_mm = float(part_spec.get("center_bore_mm", 0.0))
    holes: List[Dict[str, Any]] = list(part_spec.get("holes") or [])
    raw_material = str(part_spec.get("material", "6061-T6 Aluminum"))

    preset_key = resolve_ms_preset_key(raw_material, default="6061_T6")
    ms_state = evaluate_ms_material(preset_key, ashby_mode="PLATE")
    cte_um_mk = float(MS_PRESET_DB[preset_key]["cte"])
    rho_gcc = float(MS_PRESET_DB[preset_key]["rho"])

    # 1. Wall & ligament checks (center aperture + perimeter mounting holes)
    center_wall_mm = (
        (min(width_mm, depth_mm) / 2.0) - (center_bore_mm / 2.0)
        if center_bore_mm > 0.0
        else min(width_mm, depth_mm) / 2.0
    )
    edge_walls = [
        min(
            (width_mm / 2.0) - abs(float(h["x"])) - (float(h["dia_mm"]) / 2.0),
            (depth_mm / 2.0) - abs(float(h["y"])) - (float(h["dia_mm"]) / 2.0),
        )
        for h in holes
    ]
    min_wall_mm = min([center_wall_mm] + edge_walls)

    # 2. Pilkey finite-width plate stress concentration factor Kt around center bore
    if center_bore_mm > 0.0:
        rw = center_bore_mm / max(width_mm, 1e-6)
        kt = 3.0 - 3.14 * rw + 3.667 * (rw ** 2) - 1.527 * (rw ** 3)
    else:
        kt = 1.0

    # 3. Constrained thermal hoop stress at aperture rim under optical heating
    sigma_th_mpa = (ms_state.E_gpa * 1e3) * (cte_um_mk * 1e-6) * delta_T_K * kt
    sf_yield = ms_state.Sy_mpa / max(sigma_th_mpa, 1e-6)

    # 4. Net solid volume & mass estimation
    blank_vol_mm3 = width_mm * depth_mm * height_mm
    center_vol_mm3 = math.pi * ((center_bore_mm / 2.0) ** 2) * height_mm
    holes_vol_mm3 = sum(
        math.pi * ((float(h["dia_mm"]) / 2.0) ** 2) * height_mm for h in holes
    )
    net_vol_mm3 = max(0.0, blank_vol_mm3 - center_vol_mm3 - holes_vol_mm3)
    mass_g = (net_vol_mm3 / 1000.0) * rho_gcc

    fasteners = sorted({infer_metric_fastener(float(h["dia_mm"])) for h in holes})

    violations: List[str] = []
    if min_wall_mm < min_wall_limit_mm:
        violations.append(
            f"Minimum edge wall {min_wall_mm:.2f} mm < {min_wall_limit_mm:.2f} mm"
        )
    if sf_yield < sf_yield_limit:
        violations.append(
            f"Aperture thermal yield SF {sf_yield:.2f} < {sf_yield_limit:.2f}"
        )

    ok = len(violations) == 0
    return DeltaFragment(
        "CAD-PLATE",
        f"{part_spec.get('part_id', 'PLATE')}-MD-005",
        {
            "part_id": part_spec.get("part_id", "UNKNOWN"),
            "preset_key": preset_key,
            "width_mm": width_mm,
            "depth_mm": depth_mm,
            "height_mm": height_mm,
            "center_bore_mm": center_bore_mm,
            "hole_count": len(holes),
            "delta_T_K": delta_T_K,
        },
        {
            "material_name": ms_state.name,
            "E_GPa": ms_state.E_gpa,
            "Sy_MPa": ms_state.Sy_mpa,
            "Sut_MPa": ms_state.Sut_mpa,
            "cte_um_mK": cte_um_mk,
            "min_wall_mm": round(min_wall_mm, 2),
            "center_wall_mm": round(center_wall_mm, 2),
            "Kt_pinhole": round(kt, 3),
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


def evaluate_cad_part(
    part_spec: Dict[str, Any],
    *,
    delta_T_K: float = 15.0,
) -> DeltaFragment:
    """Routes a parametric CAD JSON payload to the appropriate verification check."""
    shape = str(part_spec.get("shape", "plate")).strip().lower()
    if shape == "plate":
        return verify_cad_plate(part_spec, delta_T_K=delta_T_K)
    raise ValueError(f"Unsupported CAD shape '{shape}' in cad_bridge")
