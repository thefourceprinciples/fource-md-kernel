# EX-03 // Benchmark Verification Packet
## High-Temp Pneumatic Flange & Bolted Joint (`JOB-2026-EX03`, Rev A)

**Kernel Schema:** `fource-audit-1.0` (`Spec_Sheet.md` `v1.0.0-canonical`)  
**Controlled Print Witness:** `DWG-EX03-REV-A` (Datum `-A-`: Flange Bore Axis; Datum `-B-`: Gasket Sealing Face)  
**Governing Standards:** AMS 5662 / AMS 5663 (`Inconel 718` Precipitation-Hardened Ni-Superalloy, 36–44 HRC), VDI 2230-1 (High-Temperature Bolted Joint), DIN 7190 (Thermal-Derated Press-Fit Sleeve)

---

## 1. Materials State (`CIF-MS-000`)

| Parameter | Input / Setting | Kernel Output / Verification |
| :--- | :--- | :--- |
| **Material Preset (`MS-08`)** | `INCONEL_718` (`Inconel 718 Ni-Superalloy`) | Base $E = 200\text{ GPa}$, $G = 77\text{ GPa}$, $S_y = 1{,}035\text{ MPa}$, $S_{ut} = 1{,}240\text{ MPa}$ |
| **Condition (`MS-02`)** | `Annealed / Baseline (1.00x)` (AMS 5662) | Precipitation-hardened superalloy baseline ($k_a = 0.92$) |
| **Elevated Service (`MS-04`)** | $T_{\text{service}} = 450^\circ\text{C}$, $\Delta T_{\text{quench}} = 40^\circ\text{C}$ | Homologous $T_h = 0.45 \ge 0.40$ (Creep regime active; $S_y$ automatically derated) |
| **Galvanic Gate (`MS-05`)** | $\Delta E = 0.25\text{ V}$ vs. 316L manifold, **Law 5: Isolated** | Mica/ceramic dielectric gasket isolates dissimilar couple ($C_{\text{env}} = 1.00$) |
| **Ashby Mode (`MS-16`)** | `Tension Tie (Sy / ρ)` | High-temperature specific strength index |

---

## 2. Exercised Machine Design Modules (`CIF-MD-000`)

### A. `Δ16` — High-Temp Pneumatic Flange Bolted Joint (`VDI 2230-1`)
* **Inputs:** Metric Bolt `M12 × 1.75` ($A_t = 84.3\text{ mm}^2$), ISO Class `12.9` ($S_p = 970\text{ MPa}$), External Pneumatic Pressure Load / Bolt $P = 18{,}000\text{ N}$, Preload $= 75\%$ Proof ($F_i = 61.33\text{ kN}$), Bolt Stiffness $k_b = 450\text{ kN/mm}$, Flange Member Stiffness $k_m = 2{,}100\text{ kN/mm}$, High-Temp Anti-Seize Nut Factor $K = 0.16$.
* **Expected Verdict:** `PASS — CLAMP LOCKED` (Separation $\text{SF} \ge 3.5\times$, Peak bolt stress $\le 80\% S_p$)

### B. `Δ18` — Thermal-Derated Pneumatic Sleeve Press Fit (`DIN 7190`)
* **Inputs:** Sleeve Bore $d = 45\text{ mm}$, Flange Hub OD $D_o = 95\text{ mm}$, Diametral Interference $\Delta d = 0.055\text{ mm}$, Engaged Length $L = 40\text{ mm}$, Required Torque $T_{\text{req}} = 250\text{ N}\cdot\text{m}$, Friction $\mu = 0.15$ (auto-synced $E$ and temperature-derated $S_y$ from `CIF-MS-000`).
* **Expected Verdict:** `PASS — COHERENT FIT` (Slip $\text{SF} \ge 2.0\times$, Yield $\text{SF} \ge 1.5\times$)

### C. `Δ04` — Flange Spigot & Metallic C-Ring Stack-Up (`ASME Y14.5`)
* **Inputs:** $\pm t_1 = 0.04\text{ mm}$, $\pm t_2 = 0.03\text{ mm}$, $\pm t_3 = 0.03\text{ mm}$, $\pm t_4 = 0.04\text{ mm}$, Nominal Spigot Clearance $= 0.18\text{ mm}$, Min Required Gap $= 0.02\text{ mm}$.
* **Expected Verdict:** `PASS — STACK FEASIBLE` (Worst-case min gap $= +0.0400\text{ mm}$, RSS $3\sigma$ min gap $= +0.1093\text{ mm}$)

---

## 3. Repository Artifacts
* `SPEC-SHEET.md` — Controlled input parameters, governing standards, and datum callouts
* `shop-bom-verification.csv` — Direct export from **4. Export Shop BOM CSV** (`PROVENANCE_SHA256`)
* `verification-report.pdf` — Printable Job Traveler generated from **Print / Save PDF Report**
* `lumen-audit-disposition.md` — Independent Lumen // Engineer review disposition
