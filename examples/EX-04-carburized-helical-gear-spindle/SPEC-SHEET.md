# EX-04 // Benchmark Verification Packet
## Carburized Helical Gear & Spindle (`JOB-2026-EX04`, Rev A)

**Kernel Schema:** `fource-audit-1.0` (`Spec_Sheet.md` `v1.0.0-canonical`)  
**Controlled Print Witness:** `DWG-EX04-REV-A` (Datum `-A-`: Spindle Bearing Journal Axis; Datum `-B-`: Gear Shoulder Thrust Face)  
**Governing Standards:** AGMA 2001-D04 (Helical Gear Mesh), DIN 743 (Spindle Fatigue & Bearing Slope), ISO 281 (Spindle Rolling Bearings), AMS 6382 / Carburized Case Hardening (`MS-07`, 58–62 HRC case / 32–36 HRC core)

---

## 1. Materials State (`CIF-MS-000`)

| Parameter | Input / Setting | Kernel Output / Verification |
| :--- | :--- | :--- |
| **Material Preset (`MS-08`)** | `4140_QT` (`AISI 4140 Cr-Mo Q&T Steel`) | $E = 210\text{ GPa}$, $G = 80\text{ GPa}$, $S_y = 655\text{ MPa}$, $S_{ut} = 850\text{ MPa}$ |
| **Heat-Treat (`MS-02`)** | `Annealed / Baseline (1.00x)` (Pre-hardened Q&T core) | Core Q&T baseline ($S_y = 655\text{ MPa}$, $S_{ut} = 850\text{ MPa}$) |
| **Surface Pre-Stress (`MS-03`)** | `Shot-Peened / Carburized Pre-Stress (1.12)` | Activates **Law 2: Pre-Stress Shielding** ($k_a = 1.12$, $S_e = 476\text{ MPa}$) |
| **Carburizing Kinetics (`MS-07`)** | Temper $= 200^\circ\text{C}$, Case Time $= 6.0\text{ hr}$ | Fickian diffusion case depth $= 1.13\text{ mm}$ |
| **Ashby Mode (`MS-16`)** | `Torsion Shaft Δ07 (G^0.5 / ρ)` | Specific torsional stiffness merit $M = 1.14$ |

---

## 2. Exercised Machine Design Modules (`CIF-MD-000`)

### A. `Δ10–Δ12` — Helical Gear Mesh & Pitch Velocity (`AGMA 2001-D04`)
* **Inputs:** Transmitted Power $= 22\text{ kW}$, Pinion Speed $= 1{,}800\text{ RPM}$, Normal Module $m_n = 3.0\text{ mm}$, Pinion Teeth $Z_p = 24$ ($\ge 18$ no undercut), Helix Angle $\psi = 20^\circ$, Chain Sprocket Teeth $Z_s = 21$.
* **Expected Verdict:** `PASS — MESH COHERENT` (Pitch velocity $V < 30\text{ m/s}$, $Z_p \ge 18$)

### B. `Δ07` — Spindle Fatigue & Bearing Slope (`DIN 743`)
* **Inputs:** Bending Moment $M_a = 160\text{ N}\cdot\text{m}$, Steady Torque $T_m = 117\text{ N}\cdot\text{m}$, Bearing Span $L = 140\text{ mm}$, Radial Load $F_{\text{rad}} = 3{,}400\text{ N}$, Fatigue Safety Factor $N = 2.0$, Max Bearing Slope $= 0.001\text{ rad}$ (auto-synced $S_e = 476\text{ MPa}$ and $S_{ut} = 850\text{ MPa}$).
* **Expected Verdict:** `PASS — WAVEGUIDE RIGID` ($\theta_{\text{slope}} < 0.001\text{ rad}$)

### C. `Δ08–Δ09` — Spindle Rolling & Hydrodynamic Journal Bearings (`ISO 281`)
* **Inputs:** Dynamic Rating $C = 42\text{ kN}$, Radial Load $F_r = 2.6\text{ kN}$, Axial Helical Thrust $F_a = 1.1\text{ kN}$, Shaft Speed $= 1{,}800\text{ RPM}$, Journal Diameter $D = 55\text{ mm}$, Oil Viscosity $\mu = 32\text{ mPa}\cdot\text{s}$.
* **Expected Verdict:** `PASS — FILM & LIFE COHERENT` ($L_{10h} \ge 20{,}000\text{ hrs}$, Sommerfeld $S \ge 0.05$)

---

## 3. Repository Artifacts
* `SPEC-SHEET.md` — Controlled input parameters, governing standards, and datum callouts
* `shop-bom-verification.csv` — Direct export from **4. Export Shop BOM CSV** (`PROVENANCE_SHA256`)
* `verification-report.pdf` — Printable Job Traveler generated from **Print / Save PDF Report**
* `lumen-audit-disposition.md` — Independent Lumen // Engineer review disposition
