"""
fource_md.deltas.materials_ms
=============================
Deterministic Python 3 Verification Module for CIF-MS-000 (Chapters MS-01 through MS-20)
and the 7 Derived Fource / CUC Engineering Principles.

Zero external dependencies (Python 3.10+ standard library only).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import math
from typing import Any, Dict, List, Optional


MS_PRESET_DB: Dict[str, Dict[str, Any]] = {
    "1045_STEEL":     {"name": "AISI 1045 Carbon Steel",         "family": "METAL_BCC",        "E": 205.0, "G": 80.0,  "Sy": 310.0,  "Sut": 565.0,  "rho": 7.85, "Tm": 1510.0, "cte": 11.5,  "nu": 0.29, "knee": True,  "dbtt": -15.0,  "Kic": 55.0,  "Tc_mag": 770.0},
    "4140_QT":        {"name": "AISI 4140 Cr-Mo Q&T",            "family": "METAL_BCC",        "E": 210.0, "G": 80.0,  "Sy": 655.0,  "Sut": 850.0,  "rho": 7.85, "Tm": 1480.0, "cte": 12.2,  "nu": 0.29, "knee": True,  "dbtt": -40.0,  "Kic": 75.0,  "Tc_mag": 760.0},
    "304_SS":         {"name": "AISI 304 Austenitic Stainless",  "family": "METAL_FCC",        "E": 193.0, "G": 77.0,  "Sy": 215.0,  "Sut": 505.0,  "rho": 8.00, "Tm": 1400.0, "cte": 17.2,  "nu": 0.29, "knee": True,  "dbtt": -200.0, "Kic": 120.0, "Tc_mag": 0.0},
    "GRAY_IRON":      {"name": "ASTM Class 40 Gray Iron",        "family": "BRITTLE_IRON",     "E": 110.0, "G": 44.0,  "Sy": 275.0,  "Sut": 290.0,  "rho": 7.20, "Tm": 1180.0, "cte": 11.0,  "nu": 0.26, "knee": False, "dbtt": 20.0,   "Kic": 14.0,  "Tc_mag": 740.0},
    "6061_T6":        {"name": "Aluminum 6061-T6 (FCC)",         "family": "METAL_FCC",        "E": 68.9,  "G": 26.0,  "Sy": 276.0,  "Sut": 310.0,  "rho": 2.70, "Tm": 650.0,  "cte": 23.6,  "nu": 0.33, "knee": False, "dbtt": -250.0, "Kic": 29.0,  "Tc_mag": 0.0},
    "7075_T6":        {"name": "Aluminum 7075-T6 Aerospace",     "family": "METAL_FCC",        "E": 71.7,  "G": 26.9,  "Sy": 503.0,  "Sut": 572.0,  "rho": 2.81, "Tm": 635.0,  "cte": 23.4,  "nu": 0.33, "knee": False, "dbtt": -250.0, "Kic": 24.0,  "Tc_mag": 0.0},
    "TI_6AL_4V":      {"name": "Titanium Ti-6Al-4V (α+β)",       "family": "METAL_HCP",        "E": 113.8, "G": 44.0,  "Sy": 880.0,  "Sut": 950.0,  "rho": 4.43, "Tm": 1660.0, "cte": 8.6,   "nu": 0.34, "knee": True,  "dbtt": -180.0, "Kic": 75.0,  "Tc_mag": 0.0},
    "C932_BRONZE":    {"name": "C932 Bearing Bronze",            "family": "METAL_FCC",        "E": 100.0, "G": 38.0,  "Sy": 125.0,  "Sut": 240.0,  "rho": 8.93, "Tm": 980.0,  "cte": 18.0,  "nu": 0.34, "knee": False, "dbtt": -200.0, "Kic": 40.0,  "Tc_mag": 0.0},
    "INCONEL_718":    {"name": "Inconel 718 Ni-Superalloy",      "family": "SUPERALLOY",       "E": 200.0, "G": 77.0,  "Sy": 1035.0, "Sut": 1240.0, "rho": 8.19, "Tm": 1336.0, "cte": 13.0,  "nu": 0.29, "knee": True,  "dbtt": -200.0, "Kic": 96.0,  "Tc_mag": 0.0},
    "BOROSILICATE":   {"name": "Borosilicate Glass (MS-10)",     "family": "CERAMIC_GLASS",    "E": 64.0,  "G": 26.0,  "Sy": 70.0,   "Sut": 70.0,   "rho": 2.23, "Tm": 820.0,  "cte": 3.3,   "nu": 0.20, "knee": False, "dbtt": 999.0,  "Kic": 0.8,   "Tc_mag": 0.0, "preComp": 85.0},
    "ALUMINA_CER":    {"name": "Alumina Ceramic 99.5% (MS-10)",  "family": "CERAMIC_GLASS",    "E": 375.0, "G": 152.0, "Sy": 260.0,  "Sut": 260.0,  "rho": 3.90, "Tm": 2050.0, "cte": 8.1,   "nu": 0.22, "knee": False, "dbtt": 999.0,  "Kic": 4.0,   "Tc_mag": 0.0, "preComp": 0.0},
    "CONCRETE_REINF": {"name": "Prestressed Concrete (MS-12)",   "family": "CONCRETE",         "E": 30.0,  "G": 12.5,  "Sy": 40.0,   "Sut": 4.0,    "rho": 2.40, "Tm": 1200.0, "cte": 10.5,  "nu": 0.20, "knee": False, "dbtt": 999.0,  "Kic": 1.2,   "Tc_mag": 0.0, "preComp": 12.0},
    "PEEK_POLY":      {"name": "PEEK Thermoplastic (MS-13)",     "family": "POLYMER",          "E": 3.6,   "G": 1.3,   "Sy": 95.0,   "Sut": 100.0,  "rho": 1.32, "Tm": 343.0,  "Tg": 143.0, "cte": 47.0, "nu": 0.38, "knee": False, "dbtt": -60.0, "Kic": 4.5, "Tc_mag": 0.0},
    "PTFE_TEFLON":    {"name": "PTFE Fluoropolymer (MS-13)",     "family": "POLYMER_SCISSION", "E": 0.5,   "G": 0.18,  "Sy": 23.0,   "Sut": 25.0,   "rho": 2.17, "Tm": 327.0,  "Tg": 115.0, "cte": 120.0,"nu": 0.46, "knee": False, "dbtt": -100.0,"Kic": 1.8, "Tc_mag": 0.0},
    "DOUG_FIR":       {"name": "Douglas Fir-Larch (MS-14)",      "family": "WOOD_ORTHO",       "E": 13.4,  "G": 0.85,  "Sy": 48.0,   "SyPerp": 5.5, "Sut": 55.0, "rho": 0.50, "Tm": 260.0, "cte": 4.0, "nu": 0.35, "knee": False, "dbtt": -100.0, "Kic": 11.0, "Tc_mag": 0.0},
    "PZT_PIEZO":      {"name": "PZT-5H Piezo Ceramic (MS-15)",   "family": "SMART_PIEZO",      "E": 62.0,  "G": 23.0,  "Sy": 65.0,   "Sut": 65.0,   "rho": 7.50, "Tm": 1150.0, "cte": 4.5,   "nu": 0.31, "knee": False, "dbtt": 999.0,  "Kic": 1.1,   "Tc_mag": 195.0},
    "CFRP_QUASI":     {"name": "CFRP [0/±45/90]s (MS-18)",       "family": "COMPOSITE",        "Ef": 230.0,"Em": 3.5,  "E": 70.0,   "G": 26.0,   "Sy": 600.0,"Sut": 650.0, "rho": 1.58, "Tm": 300.0, "Tg": 180.0, "cte": 2.5, "nu": 0.30, "knee": True, "dbtt": -150.0, "Kic": 35.0, "Tc_mag": 0.0},
    "GYROID_TI":      {"name": "Gyroid Ti-6Al-4V Lattice (MS-18)","family": "METAMATERIAL",    "E": 38.0,  "G": 14.5,  "Sy": 340.0,  "Sut": 390.0,  "rho": 1.77, "Tm": 1660.0, "cte": 8.6,   "nu": 0.34, "knee": True,  "dbtt": -180.0, "Kic": 42.0,  "Tc_mag": 0.0},
    "NITINOL_SMA":    {"name": "Nitinol NiTi SMA (MS-20)",       "family": "SMART_SMA",        "E": 75.0,  "G": 28.0,  "Sy": 560.0,  "Sut": 895.0,  "rho": 6.45, "Tm": 1310.0, "cte": 11.0,  "nu": 0.33, "knee": True,  "dbtt": -100.0, "Kic": 60.0,  "Tc_mag": 65.0},
    "YBCO_SUPER":     {"name": "YBCO Superconductor (MS-20)",    "family": "QUANTUM_SC",       "E": 155.0, "G": 60.0,  "Sy": 140.0,  "Sut": 140.0,  "rho": 6.30, "Tm": 1010.0, "cte": 13.0,  "nu": 0.28, "knee": False, "dbtt": 999.0,  "Kic": 1.5,   "Tc_mag": -181.0},
}
@dataclass
class MSConstitutiveState:
    """Verified constitutive & LGC-002 survival state across CIF-MS-000 (MS-01–MS-20)."""
    preset_key: str
    name: str
    family: str
    E_gpa: float
    G_gpa: float
    Sy_mpa: float
    Sut_mpa: float
    Se_mpa: float
    Th: float
    case_depth_mm: float
    c_env: float
    c_thermal: float
    c_fatigue: float
    ashby_merit: float
    c_global: float
    mr_yield_kpa: float
    zero_dissipation: bool
    alerts: List[str] = field(default_factory=list)
    active_laws: List[str] = field(default_factory=list)
    sha256_digest: str = ""

    def to_md_feed(self) -> Dict[str, Any]:
        """Exports deterministic parameters consumed by CIF-MD-000 nodes (Δ01–Δ19)."""
        return {
            "material_name": self.name,
            "family": self.family,
            "E_gpa": self.E_gpa,
            "G_gpa": self.G_gpa,
            "Sy_mpa": self.Sy_mpa,
            "Sut_mpa": self.Sut_mpa,
            "Se_mpa": self.Se_mpa,
            "Th": self.Th,
            "case_depth_mm": self.case_depth_mm,
            "c_env": self.c_env,
            "c_global": self.c_global,
            "mr_yield_kpa": self.mr_yield_kpa,
            "zero_dissipation": self.zero_dissipation,
            "alerts": list(self.alerts),
            "active_laws": list(self.active_laws),
            "sha256_digest": self.sha256_digest,
        }
def evaluate_ms_material(
    preset_key: str = "1045_STEEL",
    *,
    mult: float = 1.0,
    temp_c: float = 25.0,
    dt_shock: float = 20.0,
    hbw: Optional[float] = None,
    w_alpha: float = 1.0,
    ka: float = 0.92,
    temper_c: float = 400.0,
    case_hr: float = 4.0,
    fab: str = "MACHINED",
    delta_e_galv: float = 0.05,
    dielectric_isolated: bool = False,
    grain_deg: float = 0.0,
    wood_mc: float = 12.0,
    ashby_mode: str = "SHAFT",
    dpa: float = 0.0,
    vf: float = 0.60,
    b_field: float = 0.4,
    wc_ratio: float = 0.42,
    custom_db: Optional[Dict[str, Dict[str, Any]]] = None,
) -> MSConstitutiveState:
    """Evaluates all 20 chapters of CIF-MS-000 and the 7 Derived Fource Laws."""
    db = custom_db if custom_db is not None else MS_PRESET_DB
    p = db.get(preset_key, MS_PRESET_DB["1045_STEEL"])

    eff_e = float(p["E"])
    eff_g = float(p["G"])
    eff_sy = float(p["Sy"])
    eff_sut = float(p["Sut"])
    family = str(p["family"])
    alerts: List[str] = []
    active_laws: List[str] = []

    # MS-02 (2.8 & 2.15): Brinell HBW proxy or Heat-Treat / Cold-Work multiplier
    if hbw is not None and hbw > 0.0 and family.startswith("METAL"):
        eff_sut = hbw * 3.45
        eff_sy = eff_sut * 0.72
    elif family.startswith("METAL"):
        eff_sy *= mult
        eff_sut *= (1.0 + (mult - 1.0) * 0.75)

    # MS-06 (6.4): Lever Rule Phase Partitioning
    w_a = max(0.0, min(1.0, w_alpha))
    if not (w_a >= 0.99 or w_a <= 0.01):
        eff_sy *= (0.75 + 0.25 * w_a)

    # MS-07 (7.2 & 7.12): Fickian Diffusion Case Depth & Tempering Dissipation (Law 3)
    diff_coeff = 2.0e-5 * math.exp(-140000.0 / (8.314 * (920.0 + 273.15)))
    case_depth_mm = round(2.0 * math.sqrt(diff_coeff * max(0.0, case_hr) * 3600.0) * 1000.0, 2)
    if mult >= 1.8 and family.startswith("METAL"):
        temper_factor = 1.0 - 0.35 * ((temper_c - 150.0) / 500.0)
        eff_sy *= temper_factor
        active_laws.append("Law 3: Dissipation-Rate Bifurcation (Q&T)")

    # MS-11 / MS-12: Abrams' Water-Cement Law & Pre-Stress Shielding (Law 2)
    if family == "CONCRETE":
        fc28 = 96.0 / (7.0 ** wc_ratio)
        eff_sy = round(fc28, 1)
        eff_e = round(4.7 * math.sqrt(fc28), 1)
        active_laws.append("Law 2: Pre-Stress Shielding (Concrete)")

    # MS-13: Polymer Glass Transition Tg Gate
    c_thermal = 1.0
    tg = p.get("Tg")
    if tg is not None and temp_c > (float(tg) - 15.0):
        c_thermal *= 0.25
        eff_e *= 0.35
        eff_sy *= 0.35
        alerts.append(f"MS-13 GLASS TRANSITION SOFTENING (T={temp_c}°C > Tg={tg}°C)")

    # MS-14: Orthotropic Wood Hankinson Grain-Angle & Moisture Scaling
    if family == "WOOD_ORTHO":
        rad = math.radians(grain_deg)
        s_par = float(p["Sy"])
        s_perp = float(p.get("SyPerp", 5.5))
        hankinson = (s_par * s_perp) / (s_par * (math.sin(rad) ** 2) + s_perp * (math.cos(rad) ** 2))
        mc_factor = 1.0 - 0.025 * max(0.0, min(16.0, wood_mc - 12.0))
        eff_sy = hankinson * mc_factor
        eff_e = float(p["E"]) * ((math.cos(rad) ** 2) + 0.06 * (math.sin(rad) ** 2)) * mc_factor
        if wood_mc > 19.0:
            alerts.append(f"MS-14 BIOLOGICAL DECAY RISK (MC={wood_mc}% > 19%)")

    # MS-18: Composite Rule of Mixtures (Voigt / Reuss)
    if family == "COMPOSITE" and "Ef" in p and "Em" in p:
        ef, em = float(p["Ef"]), float(p["Em"])
        e1 = ef * vf + em * (1.0 - vf)
        e2 = (ef * em) / (ef * (1.0 - vf) + em * vf)
        eff_e = 0.375 * e1 + 0.625 * e2
        eff_g = eff_e / (2.0 * (1.0 + float(p["nu"])))
        eff_sy = float(p["Sy"]) * (vf / 0.60)
    # MS-09 & MS-19: Non-Associative Fabrication & Additive Z-Axis Gate (Law 6)
    fab_fatigue_mult = 1.0
    fab_upper = fab.upper()
    if fab_upper == "FORGED":
        fab_fatigue_mult = 1.10
    elif fab_upper == "CAST":
        fab_fatigue_mult = 0.80
        eff_sy *= 0.90
    elif fab_upper == "WELDED_HAZ":
        fab_fatigue_mult = 0.70
        if mult > 1.1:
            eff_sy /= mult
            alerts.append("LAW 6 / MS-09 HAZ SOFTENING: Weld after Q&T erased heat-treat gain")
            active_laws.append("Law 6: Non-Associative Process Penalty")
    elif fab_upper == "ELECTROPLATED":
        if eff_sut > 1000.0:
            alerts.append("MS-09 H-EMBRITTLEMENT ALERT: Bake at 195°C required (Sut > 1000 MPa)")
    elif fab_upper == "LPBF_Z":
        eff_sy *= 0.90
        fab_fatigue_mult = 0.55
        alerts.append("MS-19 AM Z-AXIS ANISOTROPY: As-built vertical fatigue derated (0.55x)")
    elif fab_upper == "LPBF_HIP":
        eff_sy *= 0.98
        fab_fatigue_mult = 0.95

    # MS-17: Radiation Displacement Damage (dpa) & DBTT Shift (Law 4)
    eff_dbtt = float(p["dbtt"])
    if dpa > 0.0:
        if family == "POLYMER_SCISSION" and dpa > 0.01:
            c_thermal *= 0.05
            eff_sy *= 0.15
            alerts.append("MS-17 PTFE RADIATION SCISSION BAN: Chain collapse under radiation")
        elif family.startswith("METAL") or family == "SUPERALLOY":
            eff_sy += 180.0 * math.sqrt(dpa)
            eff_dbtt = float(p["dbtt"]) + 35.0 * math.sqrt(dpa)

    # MS-02 (2.10) & MS-04 (4.7): Brittle Cliff & Thermal Shock Slew Gate (Law 4)
    if temp_c < eff_dbtt and family not in ("CERAMIC_GLASS", "CONCRETE", "SMART_PIEZO", "QUANTUM_SC"):
        c_thermal *= 0.35
        alerts.append(f"LAW 4 BRITTLE CLIFF: Temp ({temp_c}°C) < DBTT ({eff_dbtt:.0f}°C)")
        active_laws.append("Law 4: Brittle Cliff Violation")

    sigma_thermal_shock = (eff_e * 1e3 * float(p["cte"]) * 1e-6 * dt_shock) / (1.0 - float(p["nu"]))
    pre_comp = float(p.get("preComp", 0.0))
    if pre_comp > 0.0 or ka >= 1.1:
        active_laws.append("Law 2: Pre-Stress Shielding")
    if sigma_thermal_shock > (eff_sy + pre_comp):
        c_thermal *= 0.25
        alerts.append(f"MS-04 THERMAL SHOCK FRACTURE: σ_th={sigma_thermal_shock:.0f} MPa > Limit")
        active_laws.append("Law 4: Thermal Slew Violation")

    # MS-04 (4.1): Homologous Temperature Creep Gate (Th >= 0.40)
    th = (temp_c + 273.15) / (float(p["Tm"]) + 273.15)
    if th >= 0.40:
        creep_derate = max(0.25, 1.0 - 1.35 * (th - 0.40))
        eff_sy *= creep_derate
        c_thermal *= creep_derate
        alerts.append(f"MS-04 CREEP REGIME ACTIVE (Th = {th:.2f} >= 0.40)")
    elif temp_c > 25.0:
        mild_derate = max(0.55, 1.0 - 0.00075 * (temp_c - 25.0))
        eff_sy *= mild_derate

    # MS-03 (3.3 / 3.4): Endurance Limit Se & Marin Surface Factor
    se_prime = 0.50 * eff_sut
    se = round(ka * fab_fatigue_mult * se_prime, 1)
    c_fatigue = 1.0 if bool(p["knee"]) else 0.72

    # MS-05 (5.5 / 5.9): Galvanic Corrosion & Law 5 Apophatic Boundary Isolation
    eff_galv = 0.0 if dielectric_isolated else max(0.0, delta_e_galv)
    if dielectric_isolated:
        active_laws.append("Law 5: Apophatic Boundary Isolation")
    c_env = round(math.exp(-1.4 * eff_galv), 3)
    if eff_galv > 0.35:
        alerts.append(f"MS-05 GALVANIC CORROSION RISK (ΔE = {eff_galv:.2f}V -> C_env={c_env})")

    # MS-15 / MS-20: Curie Temp, Superconducting Zero-Dissipation & MR Fluid (Law 7)
    zero_dissipation = False
    tc_mag = float(p.get("Tc_mag", 0.0))
    if family == "QUANTUM_SC" and temp_c <= tc_mag:
        zero_dissipation = True
        active_laws.append("Law 7: Symmetry-Protected Zero Dissipation (ν→0)")
    elif tc_mag > 0.0 and temp_c >= (tc_mag - 20.0):
        alerts.append(f"MS-15 CURIE PHASE LOSS RISK (T={temp_c}°C near Tc={tc_mag}°C)")

    mr_yield_kpa = round(4.5 + 48.0 * (max(0.0, b_field) ** 1.75), 1)

    # MS-16: Ashby Merit Index & LGC-002 Multiplicative Survival Product (Law 1)
    mode_u = ashby_mode.upper()
    rho = float(p["rho"])
    if mode_u == "BEAM":
        ashby_m = math.sqrt(eff_e) / rho
    elif mode_u == "SHAFT":
        ashby_m = math.sqrt(eff_g) / rho
    elif mode_u == "PLATE":
        ashby_m = (eff_e ** (1.0 / 3.0)) / rho
    else:
        ashby_m = eff_sy / rho

    norm_merit = min(1.0, ashby_m / (210.0 if mode_u == "TIE" else 8.5))
    c_global = round(norm_merit * c_thermal * c_env * c_fatigue, 4)
    if c_global < 0.25:
        active_laws.append("Law 1: Weakest-Lens Veto Warning")

    dedup_laws = list(dict.fromkeys(active_laws))
    canonical_blob = json.dumps(
        {
            "preset_key": preset_key,
            "E_gpa": round(eff_e, 2),
            "G_gpa": round(eff_g, 2),
            "Sy_mpa": round(eff_sy, 1),
            "Sut_mpa": round(eff_sut, 1),
            "Se_mpa": se,
            "c_global": c_global,
            "alerts": alerts,
        },
        sort_keys=True,
    )
    digest = hashlib.sha256(canonical_blob.encode("utf-8")).hexdigest()

    return MSConstitutiveState(
        preset_key=preset_key,
        name=str(p["name"]),
        family=family,
        E_gpa=round(eff_e, 2),
        G_gpa=round(eff_g, 2),
        Sy_mpa=round(eff_sy, 1),
        Sut_mpa=round(eff_sut, 1),
        Se_mpa=se,
        Th=round(th, 3),
        case_depth_mm=case_depth_mm,
        c_env=c_env,
        c_thermal=round(c_thermal, 3),
        c_fatigue=c_fatigue,
        ashby_merit=round(ashby_m, 2),
        c_global=c_global,
        mr_yield_kpa=mr_yield_kpa,
        zero_dissipation=zero_dissipation,
        alerts=alerts,
        active_laws=dedup_laws,
        sha256_digest=digest,
    )
def rank_ms_candidates(**kwargs: Any) -> List[MSConstitutiveState]:
    """MS-16 Multi-Objective Ashby + LGC-002 Survival Auto-Select Ranker across all 20 presets."""
    results = [evaluate_ms_material(key, **kwargs) for key in MS_PRESET_DB]
    results.sort(key=lambda s: s.c_global, reverse=True)
    return results


def import_hte_compound_payload(hte_data: Dict[str, Any], **kwargs: Any) -> MSConstitutiveState:
    """Ingests an HTE-Resonance-Observatory JSON payload into CIF-MS-000."""
    formula = hte_data.get("formula") or hte_data.get("compound", {}).get("formula") or "UNKNOWN-ALLOY"
    overlay = str(hte_data.get("overlay_state", "STANDARD")).upper()
    modal_field = hte_data.get("modal_field", {})
    c_modal = float(modal_field.get("c_modal", hte_data.get("compound", {}).get("modal_coherence", 0.65)))
    f_lock = float(modal_field.get("fource_lock", 0.50))

    base_e = 190.0 + round(c_modal * 40.0)
    base_sy = 280.0 + round(f_lock * 240.0)
    if "ARMOR" in overlay:
        base_e, base_sy = 215.0, 620.0
    elif "PIEZO" in overlay:
        base_e, base_sy = 110.0, 180.0

    custom_entry = {
        "HTE_CUSTOM": {
            "name": f"HTE Import: {formula} [{overlay}]",
            "family": "SMART_PIEZO" if "PIEZO" in overlay else "METAL_BCC",
            "E": base_e,
            "G": round(base_e / 2.6, 1),
            "Sy": base_sy,
            "Sut": round(base_sy * 1.35),
            "rho": 7.80,
            "Tm": 1480.0,
            "cte": 11.5,
            "nu": 0.29,
            "knee": True,
            "dbtt": -20.0,
            "Kic": 65.0,
            "Tc_mag": 0.0,
        }
    }
    return evaluate_ms_material("HTE_CUSTOM", custom_db=custom_entry, **kwargs)

MATERIAL_ALIASES: Dict[str, str] = {
    "6061-T6 ALUMINUM": "6061_T6",
    "ALUMINUM 6061-T6": "6061_T6",
    "6061-T6": "6061_T6",
    "7075-T6 ALUMINUM": "7075_T6",
    "AISI 1045 CARBON STEEL": "1045_STEEL",
    "AISI 1045": "1045_STEEL",
    "AISI 4140": "4140_QT",
    "304 STAINLESS": "304_SS",
    "TI-6AL-4V": "TI_6AL_4V",
    "BOROSILICATE GLASS": "BOROSILICATE",
    "PEEK": "PEEK_POLY",
    "PTFE": "PTFE_TEFLON",
}


def resolve_ms_preset_key(material_label: str, default: str = "1045_STEEL") -> str:
    """Maps human-readable CAD material callouts to canonical MS_PRESET_DB keys."""
    if not material_label:
        return default
    norm = material_label.strip().upper()
    if norm in MS_PRESET_DB:
        return norm
    if norm in MATERIAL_ALIASES:
        return MATERIAL_ALIASES[norm]
    for key, entry in MS_PRESET_DB.items():
        if norm in str(entry["name"]).upper():
            return key
    return default
