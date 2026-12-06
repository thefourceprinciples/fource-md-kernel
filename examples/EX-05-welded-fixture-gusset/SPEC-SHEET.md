# EX-05 // Benchmark Verification Packet
## Welded Machine Tool Fixture Gusset (`JOB-2026-EX05`, Rev A)

**Kernel Schema:** `fource-audit-1.0` (`Spec_Sheet.md` `v1.0.0-canonical`)  
**Controlled Print Witness:** `DWG-EX05-REV-A` (Datum `-A-`: Fixture Base Sub-Plate Face; Datum `-B-`: Precision Locating Keyway)  
**Governing Standards:** AWS D1.1 / D1.1M (Structural Steel Welding — E70XX Low-Hydrogen Electrode), AISC 360 (Gusset Plate Compression & Buckling), VDI 2230 (T-Slot Hold-Down Bolting), ASTM A108 (`AISI 1045` Cold-Drawn / Normalized Bar & Plate)

---

## 1. Materials State (`CIF-MS-000`)

| Parameter | Input / Setting | Kernel Output / Verification |
| :--- | :--- | :--- |
| **Material Preset (`MS-08`)** | `1045_STEEL` (`AISI 1045 Carbon Steel`) | Base $E = 205\text{ GPa}$, $G = 80\text{ GPa}$, base $S_y = 310\text{ MPa}$, $S_{ut} = 565\text{ MPa}$ |
| **Pre-Weld Condition (`MS-02`)** | `Cold-Worked / Strain-Hardened (1.45x)` | Pre-weld cold-drawn strength boosted ($1.45\times$) prior to fabrication |
| **Fabrication Route (`MS-09`)** | `Fusion Welded After Q&T (HAZ Softening)` | **Law 6 Non-Associative Penalty**: welding erases prior $1.45\times$ strain-hardening in the Heat-Affected Zone (HAZ), reverting $S_y \to 310\text{ MPa}$ and alerting `Δ17` |
| **Surface Finish (`MS-03`)** | `Hot-Rolled / Cold-Drawn (0.78)` | As-welded / mill-scale fixture surface factor ($k_a = 0.78$) |
| **Ashby Mode (`MS-16`)** | `Bending Beam (E^0.5 / ρ)` | High-rigidity CNC workholding fixture stiffness merit $M = 1.82$ |

---

## 2. Exercised Machine Design Modules (`CIF-MD-000`)

### A. `Δ17` — Structural Fillet Welds (`AWS D1.1`)
* **Inputs:** Applied Shear Load $F = 32{,}000\text{ N}$, Total Fillet Weld Length $L = 240\text{ mm}$ (dual-sided $120\text{ mm}$ gusset toes), Fillet Leg Size $h = 6\text{ mm}$ ($t_e = 0.707 h = 4.24\text{ mm}$), Filler / Base Ultimate $S_{ut}$ (auto-synced from `CIF-MS-000`).
* **Expected Verdict:** `FAIL / LAW 6 HAZ GATE` — Throat stress $\tau = 31.4\text{ MPa}$ is well below AWS allowable, while **Law 6 / MS-09 HAZ Softening** flags post-cold-work welding for engineering review / PWHT sign-off.

### B. `Δ05–Δ06` — Gusset Plate Combined Stress & Euler Buckling (`AISC 360`)
* **Inputs:** Normal Stress $\sigma_x = 110\text{ MPa}$, Transverse $\sigma_y = 0\text{ MPa}$, Shear Stress $\tau_{xy} = 45\text{ MPa}$, Axial Clamping Compression $P = 35{,}000\text{ N}$, Second Moment $I = 32{,}000\text{ mm}^4$, Effective Column Length $L_e = 380\text{ mm}$ ($K = 1.0$).
* **Expected Verdict:** `PASS — BUCKLING & YIELD SAFE` ($\sigma_{\text{vm}} = 134.8\text{ MPa} \le 310\text{ MPa}$ HAZ-reverted $S_y$, $P_{\text{cr}} = 448.6\text{ kN}$, Buckling $\text{SF} = 12.82\times$).

### C. `Δ16` — Fixture Base T-Slot Hold-Down Bolts (`VDI 2230`)
* **Inputs:** Metric Bolt `M12 × 1.75` ($A_t = 84.3\text{ mm}^2$), ISO Class `10.9` ($S_p = 830\text{ MPa}$), External Cutting Uplift / Bolt $P = 14{,}000\text{ N}$, Preload $= 75\%$ Proof ($F_i = 52.48\text{ kN}$), Bolt Stiffness $k_b = 420\text{ kN/mm}$, Fixture Base Stiffness $k_m = 1{,}900\text{ kN/mm}$, Nut Factor $K = 0.18$.
* **Expected Verdict:** `PASS — CLAMP LOCKED` (Zero fixture lift-off; separation $\text{SF} = 4.58\times$).

---

## 3. Repository Artifacts
* `SPEC-SHEET.md` — Controlled input parameters, governing standards, and datum callouts
* `shop-bom-verification.csv` — Direct export from **4. Export Shop BOM CSV** (`PROVENANCE_SHA256`)
* `verification-report.pdf` — Printable Job Traveler generated from **Print / Save PDF Report**
* `lumen-audit-disposition.md` — Independent Lumen // Engineer review disposition
