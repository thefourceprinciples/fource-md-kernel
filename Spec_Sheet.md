# FOURCE-MD-KERNEL — MASTER SYSTEM SPECIFICATION & WORKFLOW (`Spec_Sheet.md`)

* **Repository:** `thefourceprinciples/fource-md-kernel`
* **Specification Version:** `1.0.0-canonical`
* **Package Version:** `0.1.0`
* **License:** Apache-2.0
* **Runtime Targets:** Python `>=3.10` (Standard Library Only) & Zero-Dependency HTML5/ES2022 Browser Workbench (`docs/`)

---

## 1. SYSTEM ARCHITECTURE & END-TO-END WORKFLOW

`fource-md-kernel` is a deterministic, zero-dependency mechanical design (`CIF-MD-000`) and materials science (`CIF-MS-000`) verification engine. Both the Python kernel (`fource_md/`) and the standalone browser workbench (`docs/index.html`) must implement identical equations, gating thresholds, canonical unit conversions, and SHA-256 provenance digests.

### 1.1 End-to-End Execution Pipeline

```text
[1. INPUT / INGESTION]
    ├── Manual Parameter Entry (Browser UI or Python API)
    ├── Preset Material Selection (20 Canonical CIF-MS Presets)
    └── HTE Compound JSON Import (`HTE_CUSTOM` Overlay Mapping)
          │
          ▼
[2. UNIT NORMALIZATION BOUNDARY]
    └── Convert all UI/external inputs to Canonical Internal SI Units
        (mm, N, MPa, GPa, kg/m³, K, rad, rad/s, hours)
          │
          ▼
[3. MATERIALS GATE — CIF-MS-000 (MS-01 to MS-20)]
    ├── Compute derated mechanical properties (E_eff, G_eff, Sy_eff, Sut_eff, Se)
    ├── Evaluate environmental/regime lenses (Creep, Galvanic, Radiation, Tg, HAZ, Anisotropy)
    └── Apply Weakest-Lens Veto & Global Survival Score (C_F)
          │
          ▼
[4. MECHANICAL VERIFICATION DAG — CIF-MD-000 (Δ01 to Δ19)]
    ├── Topological Execution with Upstream Hash Invalidation
    ├── Part 1: Foundations (Δ01–Δ06)
    ├── Part 2: Rotary & Power Transmission (Δ07–Δ12)
    ├── Part 3: Joints, Axisymmetric & Phase-Lock Dynamics (Δ13–Δ19)
    └── Circuit-Breaker Evaluation (Hard Safety Factors & Regime Gates)
          │
          ▼
[5. COHERENCE UNDER CONSTRAINT (CUC) & DISTORTION SCORING]
    ├── Compute Unified Coherence Score (C_total) & Distortion Energy (E)
    └── Enforce Global Pass Condition: `len(violations) == 0` AND `C_total >= 0.50`
          │
          ▼
[6. CRYPTOGRAPHIC PROVENANCE & ARTIFACT EXPORT]
    ├── Canonical Key-Sorted JSON Serialization (UTF-8)
    ├── Full 64-Char SHA-256 Digest (Web Crypto API in Browser / `hashlib` in Python)
    └── Export: Lumen Audit Payload, Phase-Lock JSON, ESP32 LUT CSV, Shop BOM CSV, Print/PDF
```

---

## 2. CANONICAL UNITS & CONVERSION CONTRACT

All internal calculations in Python and JavaScript **must** execute strictly in Canonical SI Units. Unit conversion is permitted **only** at the UI/IO boundary.

| Quantity | Canonical Internal Unit | Browser `MM` Display | Browser `INCH` Display | Conversion Factor (`INCH` → `SI`) |
| :--- | :--- | :--- | :--- | :--- |
| Length / Diameter / Wall | `mm` | `mm` | `in` | `val * 25.4` |
| Force / Load | `N` | `N` (or `kN`) | `lbf` | `val * 4.448221615` |
| Torque / Moment | `N·m` | `N·m` | `lbf·in` | `val * 0.112984829` |
| Stress / Pressure / Strength | `MPa` | `MPa` | `ksi` | `val * 6.894757293` |
| Elastic / Shear Modulus | `GPa` | `GPa` | `Mpsi` | `val * 6.894757293` |
| Density | `kg/m³` | `kg/m³` | `lb/in³` | `val * 27679.90471` |
| Temperature | `K` | `°C` (`K - 273.15`) | `°F` | `(val - 32) * (5/9) + 273.15` |
| Angle / Slope / Phase | `rad` | `rad` / `deg` | `rad` / `deg` | `deg * (π / 180)` |
| Angular Velocity | `rad/s` | `RPM` / `rad/s` | `RPM` / `rad/s` | `RPM * (2π / 60)` |

* **Rule:** UI state toggles must strictly standardize on `"MM"` and `"INCH"` (eliminating legacy `"IMPERIAL"` string checks).

---

## 3. MATERIALS SCIENCE ENGINE (`CIF-MS-000` / `MS-01`–`MS-20`)

### 3.1 Canonical 20-Material Preset Registry
Every preset stores baseline room-temperature properties: `E_GPa`, `G_GPa`, `Sy_MPa`, `Sut_MPa`, `rho_kg_m3`, `Tm_K`, `cte_1e6_K`, `nu`, `family`, and regime-specific thresholds (`Tg_K`, `Tc_K`, `dpa_limit`, `galvanic_V`).

1. `AISI_1045` (Carbon Steel)
2. `AISI_4140` (Alloy Steel)
3. `SS_304` (Austenitic Stainless)
4. `GRAY_IRON_G3000` (Cast Iron)
5. `AL_6061_T6` (Aluminum Alloy)
6. `AL_7075_T6` (High-Strength Aluminum)
7. `TI_6AL_4V` (Titanium Alloy)
8. `BRONZE_C932` (Bearing Bronze)
9. `INCONEL_718` (Nickel Superalloy)
10. `BOROSILICATE_GLASS` (Technical Glass)
11. `ALUMINA_99` (Technical Ceramic)
12. `CONCRETE_REINF` (Structural Composite)
13. `PEEK` (High-Temp Thermoplastic)
14. `PTFE` (Fluoropolymer)
15. `DOUGLAS_FIR` (Orthotropic Wood)
16. `PZT_5H` (Piezoceramic)
17. `CFRP_QUASI` (Carbon Fiber Composite)
18. `TI_GYROID_AM` (Additive Lattice Metal)
19. `NITINOL_SMA` (Shape-Memory Alloy)
20. `YBCO_HTS` (High-Temp Superconductor)

### 3.2 Active Lens Evaluators & Circuit Breakers

| Lens ID | Domain / Mechanism | Governing Equation / Logic | Circuit Breaker / Gate |
| :--- | :--- | :--- | :--- |
| **MS-01** | Family Classification | Assigns baseline constitutive law (ductile, brittle, polymer, orthotropic, composite, superconductor) | Must match valid family enum |
| **MS-02** | Hardness & Cold Work | `Sy_eff = Sy * k_cw`; `HBW` empirical conversion (`Sut ≈ 3.45 * HBW` for steels) | `k_cw > 0` |
| **MS-03** | Endurance Limit | `Se' = min(0.5 * Sut, 1400 MPa)` (steels); `Se = Se' * ka * kb * kc * kd * ke` | `Se > 0` |
| **MS-04** | Creep & Thermal Shock | Homologous temp `Th = T_service / Tm`; thermal stress `σ_th = E * α * ΔT / (1 - ν)` | Warning/Veto at `Th >= 0.40`; brittle shock if `σ_th > Sut` |
| **MS-05** | Galvanic Corrosion | Potential delta `ΔV = |V_mat - V_couple|` when `dielectric_isolated == False` | Veto if `ΔV > 0.25 V` (marine/wet) or `> 0.50 V` (ambient) |
| **MS-06** | Phase Fraction (Lever Rule) | `P_eff = f_α * P_α + (1 - f_α) * P_β` | `0.0 <= f_α <= 1.0` |
| **MS-07** | Diffusion & Tempering | Case depth `d_case ∝ √(D(T) * t)`; tempering softening curve vs. `T_temper` | `T_temper < Tm` |
| **MS-08** | Baseline Elasticity | Hookean isotropic/orthotropic compliance tensor `S_ij` | `0 < ν < 0.5` (isotropic) |
| **MS-09** | Fabrication & Weld HAZ | Applies knockdown factor `k_haz` to `Sy` and `Sut` in heat-affected zones | `0 < k_haz <= 1.0` |
| **MS-10** | Environmental Exposure | Derates strength/modulus for moisture, UV, or chemical media | Informational / derating |
| **MS-11** | Abrams Concrete Law | `f_c' = A / B^(w/c)` | `0.30 <= w/c <= 0.70` |
| **MS-12** | Prestressed Concrete | Net compressive pre-stress retention after creep/shrinkage losses | No net tensile cracking |
| **MS-13** | Polymer Glass Transition | Service temp vs. `Tg` | Hard Veto if `T_service >= Tg` for structural load |
| **MS-14** | Hankinson Wood Anisotropy | `N_θ = (P * Q) / (P * sin²θ + Q * cos²θ)` + moisture knockdown | Moisture content `< 20%` structural gate |
| **MS-15** | Magnetic / Curie / MR Yield | Curie temperature `T_C` demagnetization; MR shear yield `τ_y(B)` | `T_service < T_C` for magnetic duty |
| **MS-16** | Ashby Merit & Survival (`C_F`) | `M_s = √E / ρ`, `M_u = Sut^(2/3) / ρ`; multiplicative lens score `C_F = ∏ L_i` | Weakest-lens warning if `min(L_i) < 0.25` |
| **MS-17** | Radiation Damage & DBTT | Neutron dose `dpa` embrittlement shift `ΔDBTT` | Veto if `dpa > dpa_limit` or `T_service < DBTT_shifted` |
| **MS-18** | Composite Rule of Mixtures | `E_1 = V_f * E_f + (1 - V_f) * E_m`; `E_2 = (V_f/E_f + (1-V_f)/E_m)^(-1)` | `0.10 <= V_f <= 0.75` |
| **MS-19** | Additive Mfg. Anisotropy | Build-direction (`Z` vs `XY`) strength/elongation knockdown factor | Explicit build orientation required |
| **MS-20** | Superconductor Gate | Zero-dissipation regime check (`T < Tc`, `B < Bc2`, `J < Jc`) | Hard Veto if `T >= Tc` |

---

## 4. MECHANICAL VERIFICATION KERNEL (`CIF-MD-000` / `Δ01`–`Δ19`)

Every delta node accepts canonical SI inputs, consumes active `CIF-MS-000` material properties (never hardcoded steel defaults unless explicitly overridden), and outputs a `DeltaFragment`.

### 4.1 Part 1: Foundations (`Δ01`–`Δ06`)

| Node | Name | Governing Equations | Circuit Breaker / Pass Gate |
| :--- | :--- | :--- | :--- |
| **Δ01** | Reliability Index | `P_f = 0.5 * erfc(β / √2)` | `β >= β_target` (default `3.5`) |
| **Δ02** | Material Index | `M_s = √E / ρ`, `M_u = Sut^(2/3) / ρ` | Informational (`M_s > 0`, `M_u > 0`) |
| **Δ03** | Fatigue Endurance | `Se = Se' * ka * kb * kc * kd * ke` | `Se > 0` |
| **Δ04** | Tolerance Stack-Up | `WC = ∑ |t_i|`; `RSS = √(∑ t_i²)` | `RSS <= t_max_allowed` |
| **Δ05** | Stress & Buckling | Principal stresses `σ_1, σ_2`, von Mises `σ'`; Euler `P_cr = π² * E_eff * I / L_e²` | Buckling `SF = P_cr / P >= 2.0`; `σ' <= Sy_eff` |
| **Δ06** | Static & Fatigue Failure | Goodman `N_f = (σ_a / Se + σ_m / Sut_eff)^(-1)`; Langer `N_y = Sy_eff / (σ_a + σ_m)` | `N_f >= 1.5` AND `N_y >= 1.5` |

### 4.2 Part 2: Rotary & Power Transmission (`Δ07`–`Δ12`)

| Node | Name | Governing Equations | Circuit Breaker / Pass Gate |
| :--- | :--- | :--- | :--- |
| **Δ07** | Shaft Fatigue & Deflection | DE-Goodman diameter `d`; Euler-Bernoulli slope `θ_bearing` using `E_eff` | Bearing slope `|θ| < 0.001 rad` AND `N_f >= 1.5` |
| **Δ08** | Journal Bearing | Sommerfeld number `S = (R / c)² * μ * (N / 60) / P` | `S >= 0.05` |
| **Δ09** | Rolling Element Bearing | Equivalent load `P_eq = X * F_r + Y * F_a` (`0.56 F_r + 1.45 F_a` nominal); `L_10h = (10⁶ / (60 N)) * (C / P_eq)^p` | `L_10h >= 20,000 hours` |
| **Δ10** | Spur Gear Mesh | Pitch velocity `V = π * d_p * n / 60`; `W_t = P / V`; `W_r = W_t * tan(φ)` | Pinion teeth `Z >= 18` (undercut gate) |
| **Δ11** | Helical Gear Mesh | Transverse pressure angle `φ_t = atan(tan(φ_n) / cos(ψ))`; `W_a = W_t * tan(ψ)` | `Z_virtual >= 18` AND contact stress within limit |
| **Δ12** | Belt & Chain Drive | Pitch speed `V`; chain chordal speed variation `ΔV/V = 100 * (1 - cos(π / Z))` | `V <= 30 m/s` AND sprocket `Z >= 17` |

### 4.3 Part 3: Joints, Axisymmetric & Phase-Lock Dynamics (`Δ13`–`Δ19`)

Use code with caution.

Node	Name	Governing Equations	Circuit Breaker / Pass Gate
Δ13	Brake & Clutch	Uniform-wear torque T = 0.5 * n_faces * μ * F_a * (R_o + R_i); lining pressure p_max	p_max <= p_allow AND T >= T_req
Δ14	Helical Compression Spring	Spring index C = D / d; Wahl factor K_w = (4C - 1)/(4C - 4) + 0.615/C; τ = K_w * 8 F D / (π d³); buckling check L_0 < 2.63 * D / α_end	4 <= C <= 12, τ <= S_sy, and stable L_0
Δ15	Power Screw	Raise torque T_R = (F * d_m / 2) * ((l + π f d_m) / (π d_m - f l)); self-locking π f d_m > l	Reports self-locking boolean; thread shear SF >= 1.5
Δ16	Bolted Joint	Preload F_i = 0.75 * A_t * S_p; stiffness ratio C = k_b / (k_b + k_m); separation N_0 = F_i / ((1 - C) * P_ext)	Separation SF >= 1.5 AND peak bolt tension <= 0.92 * A_t * S_p
Δ17	Fillet Weld	Throat area A_w = 0.707 * h * L; shear stress τ = F / A_w; allowable 0.30 * Sut_filler	Weld SF >= 1.5
Δ18	Press / Shrink Fit	Lamé interface pressure p (computed from active shaft/hub E_eff, ν); slip torque T_slip = 0.5 * π * μ * p * d² * L	Slip SF = T_slip / T_applied >= 2.0 AND hub hoop stress < Sy_hub
Δ19	Phase-Lock / LGC Rotor Dynamics	Kuramoto order parameter `r_α =	(1/N) ∑ e^(i θ_k)


5. COHERENCE UNDER CONSTRAINT (CUC) & DAG ENGINE


5.1 Unified Coherence Score (C_total) & Distortion Energy (E)

Both Python (fource_md/ledger.py) and Browser (docs/app.js) must compute the four-factor Unified Coherence Score:
$$C_{\text{total}} = (C_K)^a \cdot (C_T)^b \cdot (C_\phi)^c \cdot (C_{\text{ctr}})^d$$
Where:
• $C_K \in [0, 1]$: Kinetic / mechanical safety-margin coherence.
• $C_T \in [0, 1]$: Thermal / materials survival coherence (CIF-MS-000 C_F).
• $C_\phi \in [0, 1]$: Phase-lock / synchronization order parameter ($r_\alpha$).
• $C_{\text{ctr}} = e^{-\gamma d_{\text{ctr}}}$ ($\gamma = 2.0$ default): Contradiction coherence across coupled nodes.
• Default exponents: $a = b = c = d = 1.0$.
Distortion Energy is defined as:
$$E = -\ln(C_{\text{total}} + \epsilon), \quad \epsilon = 10^{-6}$$

5.2 Global Pass/Fail Gate & Hypothesis Selection

• Fragment Pass Condition: len(violations) == 0 AND C_total >= 0.50.
• Branch Selection: When evaluating competing design hypotheses in CUCGraph, the optimal branch is selected by minimizing total distortion energy: $\arg\min \sum E_i$.
• DAG Invalidation: Modifying any upstream node or CIF-MS-000 parameter invalidates the state_hash of that node and forces recomputation of all downstream dependent nodes in topological order.

6. CRYPTOGRAPHIC PROVENANCE & DATA SCHEMAS


6.1 Deterministic SHA-256 Provenance Contract

To ensure 100% parity between Python and Browser execution, FNV-1a quick hashing is deprecated. Both environments must compute full 64-character lowercase hexadecimal SHA-256 digests:
• Python: hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()
• Browser: crypto.subtle.digest("SHA-256", new TextEncoder().encode(canonical_json))
• Canonical JSON Serialization Rules:
	1. Object keys sorted lexicographically (sort_keys=True in Python; recursive key-sort in JS).
	2. No insignificant whitespace (separators=(",", ":") in Python; JSON.stringify without spaces in JS).
	3. All floating-point values rounded to 6 decimal places (round(val, 6)) prior to hashing to prevent cross-platform IEEE-754 trailing-bit drift.

6.2 DeltaFragment Canonical Schema

json { "delta_id": "Δ07", "inputs": { "M_a_Nm": 120.0, "T_m_Nm": 250.0, "E_GPa": 205.0, "Sy_MPa": 415.0 }, "outputs": { "d_min_mm": 32.4512, "bearing_slope_rad": 0.000412, "N_f": 2.18 }, "coherence": { "C_K": 0.91, "C_T": 0.96, "C_phi": 1.0, "C_ctr": 1.0, "C_total": 0.8736, "E_distortion": 0.135131 }, "violations": [], "passed": true, "upstream_hashes": ["a1b2c3...64hex"], "state_hash": "9f8e7d...64hex" } 

6.3 HTE Compound Import Schema (HTE_CUSTOM)

Accepted input structure for import_hte_compound_payload() (Python) and FileReader JSON ingestion (Browser):
json { "formula": "Ti3AlC2-MAX", "overlay_state": "ARMOR", "modal_field": { "c_modal": 0.88, "fource_lock": 0.92 } } 
• Overlay Mapping Rules:
	• overlay_state == "ARMOR" → E_GPa = 215.0, Sy_MPa = 620.0
	• overlay_state == "PIEZO" → E_GPa = 110.0, Sy_MPa = 180.0
	• Default / Unspecified → E_GPa = 190.0 + round(40.0 * c_modal), Sy_MPa = 280.0 + round(240.0 * fource_lock)

6.4 Lumen / Hoshi Audit Payload Schema

Generated by copyLumenAuditPayload() for direct ingestion into Lumen (2. Lab Engineer archetype) and Hoshi canon vaults:
json { "schema_version": "fource-audit-1.0", "kernel_version": "0.1.0", "timestamp_utc": "2026-12-06T19:53:00Z", "materials_state": { "preset": "AISI_4140", "E_GPa": 205.0, "Sy_MPa": 415.0, "Sut_MPa": 655.0, "C_F": 0.94, "ms_hash": "64-char-sha256" }, "assembly_ledger": [ { "delta_id": "Δ07", "passed": true, "C_total": 0.8736, "violations": [], "state_hash": "64-char-sha256" } ], "global_verdict": { "passed": true, "min_C_total": 0.8736, "audit_root_hash": "64-char-sha256" } } 

6.5 ESP32 Lookup Table (fource_md_esp32_lut_<timestamp>.csv)

Header and deterministic row format exported from Δ19:
csv node_id,theta_rad,theta_deg,omega_rad_s 0,0.000000,0.000000,62.831853 

7. REPOSITORY STRUCTURE & GOVERNANCE RULES

text fource-md-kernel/ ├── .github/workflows/ci.yml      # CI matrix: Python 3.10–3.12 + browser parity checks ├── docs/ │   ├── index.html                # Standalone zero-CDN browser workbench │   ├── style.css                 # Dark-mode & @media print shop-traveler styles │   ├── app.js                    # Unit boundary, Web Crypto SHA-256, Δ01–Δ07 & orchestrator │   ├── app_extra.js              # Δ08–Δ19 calculators & seeded PRNG │   ├── panels.js                 # Dynamic DOM builders (Part 1 & Δ07) │   ├── panels_extra.js           # Dynamic DOM builders (Part 2, Part 3 & Δ19) │   ├── CIF-MS-000.md             # Materials Science canonical spec │   └── CIF-MD-000.md             # Machine Design canonical spec ├── examples/ │   ├── README.md                 # Validated example index │   ├── helical_gearbox_audit.py  # Multi-node DAG demonstration │   └── cuc_neural_network.py     # Deterministic PFA/CUC classifier demo ├── fource_md/ │   ├── __init__.py               # Public package exports │   ├── algebra.py                # PFA, Kuramoto order, CS distortion, COA projection │   ├── ledger.py                 # DeltaFragment, C_total, full 64-char SHA-256 state_hash │   ├── graph.py                  # CUCGraph DAG, cycle detection, topological invalidation │   └── deltas/ │       ├── __init__.py           # Exports Δ01–Δ19 & CIF-MS-000 │       ├── part1_foundations.py  # Δ01–Δ06 │       ├── part2_rotary.py       # Δ07–Δ12 │       ├── part3_joints_axisym.py# Δ13–Δ19 (includes seeded Δ19 phase-lock) │       └── materials_ms.py       # 20 presets + MS-01–MS-20 evaluator ├── tests/ │   ├── test_fource_algebra.py    # Algebra, DAG cycles/invalidation, Δ01–Δ19 parity │   ├── test_materials_ms.py      # All 20 presets, MS gates, HTE import │   └── test_provenance.py        # Canonical JSON + 64-char SHA-256 cross-platform vectors ├── LICENSE                       # Apache-2.0 (must match pyproject.toml & GitHub metadata) ├── pyproject.toml                # Package build config (`fource-md-kernel`, Apache-2.0) ├── README.md                     # Quickstart & architecture summary └── Spec_Sheet.md                 # This master specification & workflow contract 

3. Cross-Platform Hash Equivalence: Given identical SI inputs and seeded PRNG state, fource_md (Python) and docs/ (JavaScript) must produce the exact same 64-character state_hash.
4. No Hardcoded Steel Overrides: Mechanical nodes (Δ05, Δ07, Δ18) must read E_GPa, Sy_MPa, Sut_MPa, and nu from the active CIF-MS-000 evaluation state unless explicitly overridden by the caller.
