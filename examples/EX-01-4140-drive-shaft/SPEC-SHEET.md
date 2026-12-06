# EX-01 // Controlled Print & Boundary Specification
## 4140 Q&T Precision Drive Shaft & Press-Fit Bearing Sub-Assembly

**Job Number:** `JOB-2026-EX01`  
**Part Name / Print Rev:** `4140 Q&T Precision Drive Shaft & Bearing Hub Rev A`  
**Sector Fit:** Rockford, IL Precision CNC Turning, Cylindrical Grinding & Power Transmission  
**Applicable Codes:** AMS 6382 / ASTM A193 B7, DIN 743, ISO 286, ISO 281, DIN 7190, ASME Y14.5  
**Unit Mode:** `METRIC (mm / N)`

---

## 1. `CIF-MS-000` Materials & Process Boundary Inputs

| Control Parameter | Controlled Input Value | Engineering Basis |
| :--- | :--- | :--- |
| **Canonical Material Preset** | `MS-08: AISI 4140 Cr-Mo Q&T Steel` | Base $E = 210\text{ GPa}$, $G = 80\text{ GPa}$, $S_y = 655\text{ MPa}$, $S_{ut} = 850\text{ MPa}$ |
| **MS-02 Heat-Treat Multiplier** | `Annealed / Baseline (1.00x)` | Factory Q&T 30–34 HRC condition ($S_y = 655\text{ MPa}$) |
| **MS-02 HBW Override** | *(Leave blank)* | Uses verified AMS 6382 Q&T baseline |
| **MS-06 Lever $W_\alpha$ (%)** | `100` | Homogeneous tempered martensite |
| **MS-04 Service Temp (°C)** | `25` | Ambient gearbox envelope ($T_h = 0.17 < 0.40$) |
| **MS-04 Quench $\Delta T$ (°C)** | `20` | Normal thermal gradient |
| **MS-03 Surface Finish ($k_a$)** | `Ground / Precision Machined (0.92)` | Precision cylindrical OD grinding ($S_e = 391.0\text{ MPa}$) |
| **MS-09 Fabrication Route** | `Machined from Bar (Baseline 1.00x)` | CNC turned and ground after Q&T ($k_{\text{fab}} = 1.00$) |
| **MS-05 Galvanic $\Delta E$ (V)** | `0.05` (`Uninsulated Couple`) | Steel-on-steel bearing inner ring / housing ($C_{\text{env}} = 0.932$) |
| **MS-16 Ashby Merit Mode** | `Torsion Shaft Δ07 (G^0.5 / ρ)` | $M = 1.14$, Global Survival $C_F = 0.9234$ (`ALL 20 CHAPTER BOUNDARY GATES NOMINAL`) |

---

## 2. Mechanical Sub-Assembly Inputs (`Δ04`, `Δ07`, `Δ08–09`, `Δ18`, `Δ19`)

### A. `Δ18` — Press & Shrink-Fit Bearing Hub Interface (DIN 7190)
* **Shaft Diameter $d$:** `35` mm | **Hub Outer Diameter $D_o$:** `75` mm | **Diametral Interference $\Delta d$:** `0.044` mm
* **Engaged Length $L$:** `35` mm | **Required Torque $T_{\text{req}}$:** `120` N·m | **Friction $\mu$:** `0.15`
* **Hub Yield $S_y$:** `655` MPa | **Modulus $E$:** `210` GPa
* **Expected Verdict:** `PASS — COHERENT FIT` ($p = 101.8\text{ MPa}$, $T_{\text{slip}} = 1028.2\text{ N}\cdot\text{m}$, $\text{SF}_{\text{slip}} = 8.57\times \ge 2.0$, $\sigma_{\text{hoop}} = 158.5\text{ MPa}$, $\text{SF}_{\text{yield}} = 4.13\times \ge 1.5$)

### B. `Δ04` — Bearing Shoulder & Housing Tolerance Stack-Up (ASME Y14.5)
* **Feature 1 $\pm t_1$:** `0.05` mm | **Feature 2 $\pm t_2$:** `0.03` mm | **Feature 3 $\pm t_3$:** `0.04` mm | **Feature 4 $\pm t_4$:** `0.05` mm
* **Nominal Axial Gap:** `0.20` mm | **Min Required Gap:** `0.02` mm
* **Expected Verdict:** `PASS — STACK FEASIBLE` ($\text{Worst-Case Stack} = \pm 0.1700\text{ mm}$, $\text{RSS Stack} = \pm 0.0866\text{ mm}$, $\text{Worst-Case Min Gap} = 0.0300\text{ mm} \ge 0.02\text{ mm}$, $\text{RSS } 3\sigma\text{ Min Gap} = 0.1134\text{ mm} \ge 0.02\text{ mm}$)

### C. `Δ07` — Rotating Drive Shaft Fatigue & Bearing Slope (DIN 743)
* **Bending Moment $M_a$:** `140` N·m | **Steady Torque $T_m$:** `180` N·m | **Bearing Span $L$:** `180` mm | **Radial Load $F_{\text{rad}}$:** `3100` N
* **Endurance Limit $S_e$:** `391` MPa | **Ultimate $S_{ut}$:** `850` MPa | **Fatigue Safety Factor $N$:** `2.0` | **Max Bearing Slope:** `0.001` rad
* **Expected Verdict:** `PASS — WAVEGUIDE RIGID` ($d_{\min} = 29.76\text{ mm}$, $\theta_{\text{slope}} = 0.00079\text{ rad} < 0.001\text{ rad}$, $\delta = 0.0473\text{ mm}$)

### D. `Δ08–Δ09` — Support Bearing Life & Film Check (ISO 281)
* **Dynamic Rating $C$:** `35.0` kN | **Radial Load $F_r$:** `2.2` kN | **Axial Thrust $F_a$:** `0.8` kN | **Shaft Speed:** `1450` RPM | **Journal Dia $D$:** `50` mm | **Oil Viscosity $\mu$:** `25` mPa·s
* **Expected Verdict:** `PASS — FILM & LIFE COHERENT` ($P_{\text{eq}} = 2.39\text{ kN}$, $L_{10h} = 36{,}008\text{ hrs} \ge 20{,}000\text{ hrs}$, Sommerfeld $S = 0.2682 \ge 0.05$)

### E. `Δ19` — Coupled Rotor Phase-Lock & `LGC-002` Synchronization
* **Coupled Rotors ($N$):** `6` | **$\mathbb{Z}_6$ Pinning ($\nu$):** `0.35` | **PRNG Seed:** `42` | **Sync Action:** `Sync From Δ07 Shafts` ($G = 80\text{ GPa}$, $D = 29.8\text{ mm} \rightarrow \alpha = 0.3^\circ$, $K = 8.00$)
* **Expected Verdict:** `LOCKED EIGENMODE` ($r(t) > 0.99$, $r_\alpha > 0.99$, `Slew Clamped: 0/6`)
