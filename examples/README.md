# Shop-Floor & Aerospace Verification Examples (Rockford Benchmark Suite)

**Benchmark Domain:** Winnebago County / Rockford, IL Precision CNC Turning, Grinding, Aerospace Actuation & Power Transmission  
**Kernel Baseline:** `fource-md-kernel` (`Spec_Sheet.md` `v1.0.0-canonical` | `CIF-MS-000` + `CIF-MD-000`)

Each assembly folder contains a reproducible, audit-ready **4-Artifact Job Traveler Packet**:
1. `SPEC-SHEET.md` — Controlled print dimensions, GD&T limits, material condition, surface finish, and load boundary inputs.
2. `shop-bom-verification.csv` — Direct export from **4. Export Shop BOM CSV** (sealed with `PROVENANCE_SHA256`).
3. `verification-report.pdf` — Printable Job Traveler generated from **Print / Save PDF Report**.
4. `lumen-audit-disposition.md` — Canonical `fource-audit-1.0` JSON/Markdown payload (`Copy Lumen Audit Payload`) paired with Lumen's independent engineering disposition (`HOLD — BENCH-PENDING` pending physical MTRs & signed drawing witness).

---

## Master Benchmark Index

| ID | Assembly | Primary Material | Target Standards | Chapters Exercised | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `EX-01` | [Precision Drive Shaft & Press-Fit Bearing](EX-01-4140-drive-shaft/SPEC-SHEET.md) | AISI 4140 Q&T | DIN 743, ISO 286, ISO 281, DIN 7190 | `MS-03`, `MS-08`, `Δ04`, `Δ07`, `Δ08–09`, `Δ18`, `Δ19` | [x] Complete (4-Artifact Packet) |
| `EX-02` | [Aerospace Actuator Bellcrank & Clevis](EX-02-ti6al4v-actuator-bellcrank/SPEC-SHEET.md) | Ti-6Al-4V | AMS 4911, VDI 2230, AWS D1.1 | `MS-04`, `MS-05` (Law 5), `MS-08`, `Δ01–03`, `Δ05–06`, `Δ16`, `Δ17`, `Δ19` | [x] Complete (4-Artifact Packet) |
| `EX-03` | High-Temp Pneumatic Flange & Bolted Joint | Inconel 718 | VDI 2230-1, ISO 898-1 | `MS-04`, `MS-05`, `MS-08`, `Δ16`, `Δ18` | [ ] Planned |
| `EX-04` | Carburized Helical Gear & Spindle | AISI 8620 / 4140 | AGMA 2001-D04, DIN 743 | `MS-03`, `MS-07`, `Δ07`, `Δ10–12` | [ ] Planned |
| `EX-05` | Welded Machine Tool Fixture Gusset | A36 / 1018 Steel | AWS D1.1, AISC | `MS-09` (Law 6), `Δ05–06`, `Δ16`, `Δ17` | [ ] Planned |
| `EX-06` | SAHR Fail-Safe Brake & Linear Actuator | 304 SS / Alloy | ISO 13849-1, EN 13906, ASME B1.5 | `MS-08`, `Δ13–15` | [ ] Planned |
