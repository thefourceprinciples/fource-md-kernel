import math
import random
from typing import List, Optional
from ..algebra import Phasor
from ..ledger import DeltaFragment


def delta_13_brake_clutch(
    Ro_mm: float = 140.0,
    Ri_mm: float = 85.0,
    Fa_N: float = 3500.0,
    mu: float = 0.35,
    surfaces: int = 2,
    p_allow_MPa: float = 1.5,
) -> DeltaFragment:
    T_wear = 0.5 * surfaces * mu * Fa_N * ((Ro_mm + Ri_mm) / 1000.0)
    area_mm2 = math.pi * (Ro_mm ** 2 - Ri_mm ** 2)
    p_avg_MPa = Fa_N / max(area_mm2, 1e-6)
    p_max_MPa = p_avg_MPa * ((Ro_mm + Ri_mm) / max(2.0 * Ri_mm, 1e-6))
    violations: List[str] = []
    if p_max_MPa > p_allow_MPa:
        violations.append(f"Lining peak pressure {p_max_MPa:.2f} MPa > {p_allow_MPa:.2f} MPa")
    ok = len(violations) == 0
    return DeltaFragment(
        "Δ13", "CH13-MD-013",
        {"Ro_mm": Ro_mm, "Ri_mm": Ri_mm, "Fa_N": Fa_N, "mu": mu, "surfaces": surfaces},
        {"T_wear_Nm": round(T_wear, 2), "p_max_MPa": round(p_max_MPa, 3)},
        C_K=0.95 if ok else 0.30,
        C_T=0.95,
        violations=violations,
    )


def delta_14_helical_spring(
    d_mm: float = 4.0,
    D_mm: float = 32.0,
    Na: float = 10.0,
    F_max_N: float = 450.0,
    L0_mm: float = 85.0,
    alpha_end: float = 0.5,
    Ssy_MPa: float = 650.0,
) -> DeltaFragment:
    C = D_mm / d_mm
    Kw = ((4.0 * C - 1.0) / (4.0 * C - 4.0)) + (0.615 / C)
    tau_MPa = Kw * (8.0 * F_max_N * D_mm) / (math.pi * (d_mm ** 3))
    L_crit_mm = 2.63 * (D_mm / max(alpha_end, 0.1))
    violations: List[str] = []
    if not (4.0 <= C <= 12.0):
        violations.append(f"Spring index C={C:.2f} outside [4, 12]")
    if L0_mm >= L_crit_mm:
        violations.append(f"Free length {L0_mm:.1f} mm >= buckling limit {L_crit_mm:.1f} mm")
    if tau_MPa > Ssy_MPa:
        violations.append(f"Max shear {tau_MPa:.1f} MPa > Ssy {Ssy_MPa:.1f} MPa")
    ok = len(violations) == 0
    return DeltaFragment(
        "Δ14", "CH14-MD-014",
        {"d_mm": d_mm, "D_mm": D_mm, "Na": Na, "F_max_N": F_max_N, "L0_mm": L0_mm, "alpha_end": alpha_end},
        {
            "Spring_C": round(C, 2),
            "Kw": round(Kw, 3),
            "tau_max_MPa": round(tau_MPa, 1),
            "L_crit_mm": round(L_crit_mm, 1),
        },
        C_K=0.96 if ok else 0.30,
        C_T=0.96,
        violations=violations,
    )


def delta_15_power_screw(
    F_N: float = 12000.0,
    dm_mm: float = 28.0,
    lead_mm: float = 6.0,
    mu: float = 0.12,
) -> DeltaFragment:
    sec_a = 1.0 / math.cos(math.radians(14.5))
    self_locking = (math.pi * mu * dm_mm * sec_a) > lead_mm
    T_raise = (F_N * (dm_mm / 2000.0)) * (
        (lead_mm + math.pi * mu * dm_mm * sec_a) / (math.pi * dm_mm - mu * lead_mm * sec_a)
    )
    return DeltaFragment(
        "Δ15", "CH15-MD-015",
        {"F_N": F_N, "dm_mm": dm_mm, "lead_mm": lead_mm, "mu": mu},
        {"T_raise_Nm": round(T_raise, 2), "self_locking": self_locking},
        C_K=0.96,
        C_T=0.96,
    )


def delta_16_bolted_joint(
    At_mm2: float = 84.3,
    Sp_MPa: float = 830.0,
    kb: float = 4.2e5,
    km: float = 1.9e6,
    P_ext_N: float = 8000.0,
) -> DeltaFragment:
    Fp = At_mm2 * Sp_MPa
    Fi = 0.75 * Fp
    C = kb / (kb + km)
    Fb_max = Fi + C * P_ext_N
    proof_ratio = Fb_max / max(Fp, 1e-4)
    N_sep = Fi / max((1.0 - C) * P_ext_N, 1e-4)
    violations: List[str] = []
    if N_sep < 1.5:
        violations.append(f"Bolt separation SF {N_sep:.2f} < 1.5")
    if proof_ratio > 0.92:
        violations.append(f"Peak bolt tension {proof_ratio * 100:.1f}% > 92% proof load")
    ok = len(violations) == 0
    return DeltaFragment(
        "Δ16", "CH16-MD-016",
        {"At_mm2": At_mm2, "Sp_MPa": Sp_MPa, "kb": kb, "km": km, "P_ext_N": P_ext_N},
        {
            "Fi_N": round(Fi, 1),
            "C_stiff": round(C, 3),
            "N_sep": round(N_sep, 2),
            "proof_load_pct": round(proof_ratio * 100.0, 1),
        },
        C_K=0.97 if ok else 0.25,
        C_T=0.97,
        violations=violations,
    )


def delta_17_welds_adhesives(
    F_N: float = 25000.0,
    weld_len_mm: float = 200.0,
    leg_h_mm: float = 6.0,
    Sut_filler_MPa: float = 480.0,
) -> DeltaFragment:
    tau_throat = F_N / (0.707 * leg_h_mm * weld_len_mm)
    sf = (0.30 * Sut_filler_MPa) / tau_throat
    ok = sf >= 1.5
    return DeltaFragment(
        "Δ17", "CH17-MD-017",
        {"F_N": F_N, "weld_len_mm": weld_len_mm, "leg_h_mm": leg_h_mm, "Sut_filler_MPa": Sut_filler_MPa},
        {"tau_throat_MPa": round(tau_throat, 2), "SF_weld": round(sf, 2)},
        C_K=0.95 if ok else 0.30,
        C_T=0.96,
        violations=[] if ok else [f"Weld throat SF {sf:.2f} < 1.5"],
    )


def delta_18_axisymmetric(
    d_shaft_mm: float = 35.0,
    hub_od_mm: float = 75.0,
    delta_rad_mm: float = 0.022,
    hub_L_mm: float = 35.0,
    Torque_req_Nm: float = 100.0,
    E_GPa: float = 207.0,
    mu: float = 0.15,
    Sy_hub_MPa: float = 350.0,
) -> DeltaFragment:
    R, Ro, d = d_shaft_mm / 2000.0, hub_od_mm / 2000.0, delta_rad_mm / 1000.0
    ratio_sq = (R / Ro) ** 2
    p = ((E_GPa * 1e9) * d / (2.0 * R)) * (1.0 - ratio_sq)
    p_MPa = p / 1e6
    sigma_hoop_MPa = p_MPa * ((1.0 + ratio_sq) / max(1.0 - ratio_sq, 1e-6))
    T_slip = 2.0 * math.pi * (R ** 2) * (hub_L_mm / 1000.0) * mu * p
    sf_slip = T_slip / max(Torque_req_Nm, 1e-4)
    violations: List[str] = []
    if sf_slip < 2.0:
        violations.append(f"Shrink-fit slip SF {sf_slip:.2f} < 2.0")
    if sigma_hoop_MPa >= Sy_hub_MPa:
        violations.append(f"Hub hoop stress {sigma_hoop_MPa:.1f} MPa >= Sy {Sy_hub_MPa:.1f} MPa")
    ok = len(violations) == 0
    return DeltaFragment(
        "Δ18", "CH18-MD-018",
        {
            "d_shaft_mm": d_shaft_mm,
            "hub_od_mm": hub_od_mm,
            "delta_rad_mm": delta_rad_mm,
            "hub_L_mm": hub_L_mm,
            "Torque_req_Nm": Torque_req_Nm,
            "E_GPa": E_GPa,
            "mu": mu,
        },
        {
            "p_fit_MPa": round(p_MPa, 2),
            "sigma_hoop_MPa": round(sigma_hoop_MPa, 2),
            "T_slip_Nm": round(T_slip, 1),
            "SF_slip": round(sf_slip, 2),
        },
        C_K=0.95 if ok else 0.30,
        C_T=0.96,
        violations=violations,
    )


def delta_19_phase_lock(
    n_rotors: int = 6,
    K_coupling: float = 2.4,
    K_crit: float = 1.2,
    omega_spread: float = 0.6,
    z6_pin_gain: float = 0.25,
    dt: float = 0.02,
    steps: int = 250,
    omega_max: float = 15.0,
    seed: Optional[int] = 42,
) -> DeltaFragment:
    """Δ19 Phase-Lock / LGC Rotor Synchronization with Z6 harmonic pinning."""
    rng = random.Random(seed)
    thetas = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(n_rotors)]
    omegas = [rng.uniform(-omega_spread, omega_spread) for _ in range(n_rotors)]

    for _ in range(steps):
        new_thetas = list(thetas)
        for i in range(n_rotors):
            coupling_sum = sum(math.sin(thetas[j] - thetas[i]) for j in range(n_rotors))
            z6_term = -z6_pin_gain * math.sin(6.0 * thetas[i])
            dtheta = omegas[i] + (K_coupling / max(n_rotors, 1)) * coupling_sum + z6_term
            dtheta = max(-omega_max, min(omega_max, dtheta))
            new_thetas[i] = (thetas[i] + dtheta * dt) % (2.0 * math.pi)
        thetas = new_thetas

    re = sum(math.cos(t) for t in thetas) / max(n_rotors, 1)
    im = sum(math.sin(t) for t in thetas) / max(n_rotors, 1)
    r_alpha = math.hypot(re, im)

    if K_coupling > K_crit and r_alpha > 0.75:
        regime = "LOCKED"
    elif r_alpha > 0.45:
        regime = "CHIMERIC"
    else:
        regime = "DRIFTING"

    carriers = [Phasor(magnitude=1.0, phase=t) for t in thetas]
    violations: List[str] = []
    if regime == "DRIFTING":
        violations.append(f"LGC rotors drifting (r_alpha={r_alpha:.3f} <= 0.45)")

    return DeltaFragment(
        "Δ19", "CH19-MD-019",
        {
            "n_rotors": n_rotors,
            "K_coupling": K_coupling,
            "K_crit": K_crit,
            "omega_spread": omega_spread,
            "z6_pin_gain": z6_pin_gain,
            "steps": steps,
            "seed": seed,
        },
        {
            "r_alpha": round(r_alpha, 6),
            "regime": regime,
            "thetas_rad": [round(t, 6) for t in thetas],
        },
        C_K=0.96 if regime == "LOCKED" else (0.72 if regime == "CHIMERIC" else 0.25),
        C_T=0.96,
        carriers=carriers,
        violations=violations,
    )
