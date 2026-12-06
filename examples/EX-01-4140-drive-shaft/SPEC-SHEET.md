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
| **MS-02 Heat-Treat Multiplier** | `Annealed / Baseline (1.00x)` | Preset already represents factory Q&T 30–34 HRC condition ($S_y = 655\text{ MPa}$) |
| **MS-02 HBW Override** | *(Leave blank)* | Uses verified AMS 6382 Q&T baseline |
| **MS-06 Lever $W_\alpha$ (%)** | `100` | Homogeneous tempered martensite |
| **MS-04 Service Temp (°C)** | `25` | Ambient shop/gearbox operating envelope ($T_h = 0.170 < 0.40$) |
| **MS-04 Quench $\Delta T$ (°C)** | `20` | Normal thermal gradient |
| **MS-03 Surface Finish ($k_a$)** | `Ground / Precision Machined (0.92)` | Precision cylindrical OD grinding ($R_a \le 0.4\;\mu\text{m}$ on bearing journals) |
| **MS-09 Fabrication Route** | `Machined from Bar (Baseline 1.00x)` | CNC turned and ground after Q&T ($k_{\text{fab}} = 1.00$, zero HAZ softening) |
| **MS-05 Galvanic $\Delta E$ (V)** | `0.05` (`Uninsulated Couple`) | Steel-on-steel bearing inner ring / housing ($C_{\text{env}} = 0.932$) |
| **MS-16 Ashby Merit Mode** | `Torsion Shaft Δ07 (G^0.5 / ρ)` | $M = 1.14$, Global Survival $C_F = 0.924$ (`ALL 20 CHAPTER BOUNDARY GATES NOMINAL`) |

---

## 2. Mechanical Sub-Assembly Inputs (`Δ04`, `Δ07`, `Δ08–09`, `Δ18`, `Δ19`)

### A. `Δ18` — Press & Shrink-Fit Bearing Hub Interface (DIN 7190)
* **Shaft Diameter $d$:** `35` mm
* **Hub Outer Diameter $D_o$:** `75` mm
* **Diametral Interference $\Delta d$:** `0.044` mm (ISO H7/s6 heavy press fit)
* **Engaged Length $L$:** `35` mm
* **Required Torque $T_{\text{req}}$:** `120` N·m
* **Hub Yield $S_y$:** `655` MPa *(auto-populated by `2. Chain MS -> Δ01 -> Δ07 -> Δ19`)*
* **Friction $\mu$:** `0.15`
* **Modulus $E$:** `210` GPa *(auto-populated by Master Chain)*
* **Expected Verdict:** `PASS — COHERENT FIT` ($p \approx 103.3\text{ MPa}$, $T_{\text{slip}} \approx 1043.1\text{ N}\cdot\text{m}$, $\text{SF}_{\text{slip}} = 8.69\times \ge 2.0$, $\sigma_{\text{hoop}} \approx 160.8\text{ MPa}$, $\text{SF}_{\text{yield}} = 4.07\times \ge 1.5$)

### B. `Δ04` — Bearing Shoulder & Housing Tolerance Stack-Up (ASME Y14.5)
* **Feature 1 $\pm t_1$ (Shaft Shoulder Length):** `0.05` mm
* **Feature 2 $\pm t_2$ (Bearing Inner Ring Width):** `0.08` mm
* **Feature 3 $\pm t_3$ (Spacer Sleeve Length):** `0.04` mm
* **Feature 4 $\pm t_4$ (Housing Retaining Groove):** `0.05` mm
* **Nominal Axial Gap:** `0.18` mm
* **Min Required Gap:** `0.02` mm
* **Expected Verdict:** `PASS — STACK FEASIBLE` ($\text{RSS} = \pm 0.1068\text{ mm}$, $\text{RSS } 3\sigma\text{ Min Gap} = 0.0732\text{ mm} \ge 0.02\text{ mm}$)

### C. `Δ07` — Rotating Drive Shaft Fatigue & Bearing Slope (DIN 743)
* **Bending Moment $M_a$:** `140` N·m
* **Steady Torque $T_m$:** `180` N·m
* **Bearing Span $L$:** `180` mm
* **Radial Load $F_{\text{rad}}$:** `3100` N
* **Endurance Limit $S_e$:** `391` MPa *(auto-populated by Master Chain: $0.92 \times 0.50 \times 850$)*
* **Ultimate $S_{ut}$:** `850` MPa *(auto-populated by Master Chain)*
* **Fatigue Safety Factor $N$:** `2.0`
* **Max Bearing Slope:** `0.001` rad
* **Expected Verdict:** `PASS — WAVEGUIDE RIGID` ($d_{\min} \approx 27.6\text{ mm}$, $\theta_{\text{slope}} \approx 0.00081\text{ rad} < 0.001\text{ rad}$)

### D. `Δ08–Δ09` — Support Bearing Life & Film Check (ISO 281)
* **Dynamic Rating $C$:** `35.0` kN
* **Radial Load $F_r$:** `2.2` kN
* **Axial Thrust $F_a$:** `0.8` kN
* **Shaft Speed:** `1450` RPM
* **Journal Dia $D$:** `50` mm
* **Oil Viscosity $\mu$:** `25` mPa·s
* **Expected Verdict:** `PASS — FILM & LIFE COHERENT` ($P_{\text{eq}} = 2.39\text{ kN}$, $L_{10h} \approx 36{,}065\text{ hrs} \ge 20{,}000\text{ hrs}$, Sommerfeld $S \approx 0.214 \ge 0.05$)

### E. `Δ19` — Coupled Rotor Phase-Lock & `LGC-002` Synchronization
* **Coupled Rotors ($N$):** `6` | **$\mathbb{Z}_6$ Pinning ($\nu$):** `0.35` | **PRNG Seed:** `42`
* **Sync Action:** Click **`Sync From Δ07 Shafts`** (pulls $G = 80\text{ GPa}$, $T_m = 180\text{ N}\cdot\text{m}$, $L = 180\text{ mm}$)
* **Expected Verdict:** `LOCKED EIGENMODE` ($r(t) > 0.99$, $r_\alpha > 0.99$, `Slew Clamped: 0/6`)

---

## 3. Verification Execution Sequence (4-Artifact Packet)

1. Set **Project / Job Number** = `JOB-2026-EX01` and **Part Name / Print Rev** = `4140 Q&T Precision Drive Shaft & Bearing Hub Rev A`.
2. Select `MS-08: AISI 4140 Cr-Mo Q&T Steel` in `CIF-MS-000` and click **`2. Chain MS -> Δ01 -> Δ07 -> Δ19`**.
3. Click **`3. Worst-Case Envelope`** to confirm `+15% Load / -10% Margin` stability across all active chapters.
4. Click **`4. Export Shop BOM CSV`** $\rightarrow$ save as `examples/EX-01-4140-drive-shaft/shop-bom-verification.csv`.
5. Click **`Print / Save PDF Report`** $\rightarrow$ save as `examples/EX-01-4140-drive-shaft/verification-report.pdf`.
6. Click **`Copy Lumen Audit Payload`** $\rightarrow$ paste into Lumen and record the signed disposition in `examples/EX-01-4140-drive-shaft/lumen-audit-disposition.md`.
