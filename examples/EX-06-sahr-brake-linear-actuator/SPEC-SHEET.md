# EX-06 // Benchmark Verification Packet
## SAHR Fail-Safe Brake & Linear Actuator (`JOB-2026-EX06`, Rev A)

**Kernel Schema:** `fource-audit-1.0` (`Spec_Sheet.md` `v1.0.0-canonical`)  
**Controlled Print Witness:** `DWG-EX06-REV-A` (Datum `-A-`: Actuator Lead-Screw Centerline; Datum `-B-`: Fail-Safe Brake Housing Pilot Face)  
**Governing Standards:** ISO 13849-1 (Spring-Applied Hydraulically-Released Fail-Safe Brake), EN 13906-1 (Helical Compression Springs — Wahl Curvature Factor), ASME B1.5 (Acme Power Screw Threads & Self-Locking Lead Angle), ASTM A276 (`AISI 304` Austenitic Stainless Steel)

---

## 1. Materials State (`CIF-MS-000`)

| Parameter | Input / Setting | Kernel Output / Verification |
| :--- | :--- | :--- |
| **Material Preset (`MS-08`)** | `304_SS` (`AISI 304 Stainless (FCC)`) | $E = 193\text{ GPa}$, $G = 77\text{ GPa}$, $S_y = 215\text{ MPa}$ (annealed) / $311.8\text{ MPa}$ ($1.45\times$ cold-worked), $S_{ut} = 505\text{ MPa}$ |
| **Strengthening (`MS-02`)** | `Cold-Worked / Strain-Hardened (1.45x)` | Spring-temper / cold-drawn stainless actuation hardware ($S_y = 311.8\text{ MPa}$) |
| **Service Thermal (`MS-04`)** | $T_{\text{service}} = -20^\circ\text{C}$, $\Delta T_{\text{quench}} = 25^\circ\text{C}$ | Austenitic FCC lattice ($T_{\text{DBTT}} = -200^\circ\text{C}$); passes cold-weather washdown / outdoor service without Law 4 brittle cliff |
| **Surface Finish (`MS-03`)** | `Shot-Peened / Carburized Pre-Stress (1.12)` | **Law 2: Pre-Stress Shielding** ($k_a = 1.12$) on return spring coils |
| **Ashby Mode (`MS-16`)** | `Tension Tie (Sy / ρ)` | Corrosion-resistant actuation merit |

---

## 2. Exercised Machine Design Modules (`CIF-MD-000`)

### A. `Δ13–Δ15` — Annular Disc Brake, Helical Return Spring & Self-Locking Acme Screw
* **Inputs:**
  * **Brake Outer Radius $R_o$:** `140` mm | **Brake Inner Radius $R_i$:** `85` mm | **Axial Clamp Force $F_a$:** `4,500` N
  * **Spring Wire Diameter $d$:** `4.5` mm | **Spring Mean Coil Diameter $D$:** `32` mm | **Spring Load $F_{\text{spr}}$:** `650` N
  * **Screw Axial Load $F_{\text{scr}}$:** `8,000` N | **Screw Lead $l$:** `6` mm
* **Expected Verdict:** `PASS — ACTUATOR COHERENT` (Spring index $C = 7.1 \in [4, 12]$, self-locking Acme screw `LOCKED`, braking torque $T_{\text{brk}} = 354.4\text{ N}\cdot\text{m}$).

### B. `Δ07` — Actuator Drive Shaft Fatigue & Stiffness (`DIN 743`)
* **Inputs:** Bending Moment $M_a = 95\text{ N}\cdot\text{m}$, Steady Torque $T_m = 140\text{ N}\cdot\text{m}$, Bearing Span $L = 150\text{ mm}$, Radial Load $F_{\text{rad}} = 1{,}800\text{ N}$ (auto-synced $S_e$ and $S_{ut}$ from `CIF-MS-000`).
* **Expected Verdict:** `PASS — WAVEGUIDE RIGID` ($\theta_{\text{slope}} < 0.001\text{ rad}$).

---

## 3. Repository Artifacts
* `SPEC-SHEET.md` — Controlled input parameters, governing standards, and datum callouts
* `shop-bom-verification.csv` — Direct export from **4. Export Shop BOM CSV** (`PROVENANCE_SHA256`)
* `verification-report.pdf` — Printable Job Traveler generated from **Print / Save PDF Report**
* `lumen-audit-disposition.md` — Independent Lumen // Engineer review disposition
