# EX-02 // Benchmark Verification Packet
## Ti-6Al-4V Aerospace Actuator Bellcrank & Clevis Joint (`JOB-2026-EX02`, Rev A)

**Kernel Schema:** `fource-audit-1.0` (`Spec_Sheet.md` `v1.0.0-canonical`)  
**Controlled Print Witness:** `DWG-EX02-REV-A` (Datum `-A-`: Main Pivot Bore Axis; Datum `-B-`: Clevis Mounting Flange Face)  
**Governing Material Standard:** AMS 4911 / AMS 4928 (`Ti-6Al-4V` Grade 5, Mill-Annealed Condition, 30–36 HRC)

---

## 1. Materials State (`CIF-MS-000`)

| Parameter | Input / Setting | Kernel Output / Verification |
| :--- | :--- | :--- |
| **Material Preset (`MS-08`)** | `TI6AL4V` (`Ti-6Al-4V (Grade 5)`) | $E = 114\text{ GPa}$, $G = 44\text{ GPa}$, $\rho = 4{,}430\text{ kg/m}^3$ |
| **Strength Baseline (`MS-01/02`)** | `Annealed / Baseline (1.00x)` (AMS 4911) | $S_y = 880\text{ MPa}$, $S_{ut} = 950\text{ MPa}$, $S_e = 510\text{ MPa}$ |
| **Surface Finish (`MS-03`)** | `Ground / Precision Machined` ($k_a = 0.92$) | Fatigue surface factor locked at $0.92$ |
| **Service Thermal (`MS-04`)** | $T_{\text{service}} = 120^\circ\text{C}$, $\Delta T_{\text{quench}} = 20^\circ\text{C}$ | Homologous temp $T_h = 0.20 < 0.40$ (Creep gate nominal) |
| **Galvanic Couple (`MS-05`)** | $\Delta E = 0.35\text{ V}$ vs. 7075-T6, **Isolated / Passivated** | Dielectric sleeve prevents galvanic corrosion ($C_{\text{env}} = 1.00$) |
| **Ashby Merit Mode (`MS-16`)** | `Light/Stiff Beam Δ05 (E^0.5 / ρ)` | Specific stiffness index normalized against 4140 baseline |

---

## 2. Exercised Machine Design Modules (`CIF-MD-000`)

### A. `Δ01–Δ03` — Reliability, Marin Endurance & Ashby Merit
* **Inputs:** Reliability Index $\beta = 4.2$, $S_{ut} = 950\text{ MPa}$, Section Diameter $d = 22\text{ mm}$, Density $\rho = 4{,}430\text{ kg/m}^3$, Modulus $E = 114\text{ GPa}$, Surface Factor $k_a = 0.92$.
* **Expected Verdict:** `PASS — RELIABILITY LOCKED`

### B. `Δ05–Δ06` — Principal Stress, Von Mises & Strut Euler Buckling
* **Inputs:** Normal Stress $\sigma_x = 240\text{ MPa}$, $\sigma_y = 0\text{ MPa}$, Shear Stress $\tau_{xy} = 85\text{ MPa}$, Axial Compression $P = 28{,}000\text{ N}$, Second Moment $I = 18{,}500\text{ mm}^4$, Effective Column Length $L_e = 320\text{ mm}$ ($K = 1.0$ pinned-pinned clevis).
* **Governing Equations:**
  $$\sigma' = \sqrt{\sigma_x^2 + 3\tau_{xy}^2}, \quad \text{SF}_{\text{yield}} = \frac{S_y}{\sigma'}, \quad P_{\text{cr}} = \frac{\pi^2 E I}{L_e^2}, \quad \text{SF}_{\text{buckle}} = \frac{P_{\text{cr}}}{P}$$
* **Expected Verdict:** `PASS — BUCKLING & YIELD SAFE` ($\text{SF}_{\text{yield}} \ge 2.0$, $\text{SF}_{\text{buckle}} \ge 3.0$)

### C. `Δ16` — Bolted Actuator Mount & Preload
* **Inputs:** Metric Bolt `M10` ($A_t = 58.0\text{ mm}^2$), ISO Class `10.9` ($S_p = 830\text{ MPa}$), External Load per Bolt $P = 9{,}500\text{ N}$, Preload $= 75\%$ Proof, Bolt Stiffness $k_b = 340\text{ kN/mm}$, Member Stiffness $k_m = 1{,}450\text{ kN/mm}$, Nut Factor $K = 0.18$.
* **Expected Verdict:** `PASS — CLAMP LOCKED` (Zero joint separation; bolt proof margin $\ge 1.15$)

### D. `Δ17` — Structural Fillet Welds (TIG Titanium Bracket)
* **Inputs:** Applied Shear $F = 18{,}000\text{ N}$, Total Weld Length $L = 160\text{ mm}$, Fillet Leg $h = 5\text{ mm}$ ($t_e = 0.707 h = 3.535\text{ mm}$), Filler Ultimate $S_{ut} = 895\text{ MPa}$.
* **Expected Verdict:** `PASS — WELD THROAT SAFE`

### E. `Δ19` — Dual-Actuator Redundant Phase-Lock (`LGC-002`)
* **Inputs:** Coupling $K = 9.50$, Torsional Lag $\alpha = 0.2^\circ$, $Z_6$ Pinning $\nu = 0.40$, Slew Cap $\dot{\theta}_{\max} = 1.50\text{ rad/s}$, Rotors $N = 6$, Detuning $\gamma = 0.35$, PRNG Seed `42`.
* **Expected Verdict:** `LOCKED EIGENMODE` ($r(t) \ge 0.99$, `slew_clamped = 0`)

---

## 3. Repository Artifacts
* `SPEC-SHEET.md` — Controlled input parameters, governing equations, and datum assumptions
* `shop-bom-verification.csv` — Deterministic multi-module Shop BOM CSV (`fource-audit-1.0`)
* `verification-report.pdf` — Rendered audit sheet with SHA-256 hash stamps
* `lumen-audit-disposition.md` — Independent Lumen // Engineer review disposition
