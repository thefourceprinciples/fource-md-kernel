# Shop-Floor & Aerospace Verification Examples (Rockford Benchmark Suite)

**Benchmark Domain:** Winnebago County / Rockford, IL Precision CNC Turning, Grinding, Aerospace Actuation & Power Transmission  
**Kernel Baseline:** `fource-md-kernel` (`Spec_Sheet.md` `v1.0.0-canonical` | `CIF-MS-000` + `CIF-MD-000`)

Each assembly folder contains a reproducible, audit-ready **4-Artifact Job Traveler Packet**:
1. `SPEC-SHEET.md` — Controlled print dimensions, GD&T limits, material condition, surface finish, and load boundary inputs.
2. `shop-bom-verification.csv` — Direct export from **4. Export Shop BOM CSV** (sealed with `PROVENANCE_SHA256`).
3. `verification-report.pdf` — Printable Job Traveler generated from **Print / Save PDF Report**.
4. `lumen-audit-disposition.md` — Canonical `fource-audit-1.0` JSON/Markdown payload (`Copy Lumen Audit Payload`) paired with Lumen's independent engineering disposition (`PROSPECTIVE // BENCH-PENDING` pending physical MTRs & signed drawing witness).

---

## Master Benchmark Index (6 / 6 Complete)

| ID | Assembly | Primary Material | Target Standards | Chapters Exercised | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `EX-01` | [Precision Drive Shaft & Press-Fit Bearing](EX-01-4140-drive-shaft/SPEC-SHEET.md) | AISI 4140 Q&T | DIN 743, ISO 286, ISO 281, DIN 7190 | `MS-03`, `MS-08`, `Δ04`, `Δ07`, `Δ08–09`, `Δ18`, `Δ19` | [x] Complete (4-Artifact Packet) |
| `EX-02` | [Aerospace Actuator Bellcrank & Clevis](EX-02-ti6al4v-actuator-bellcrank/SPEC-SHEET.md) | Ti-6Al-4V | AMS 4911, VDI 2230, AWS D1.1 | `MS-04`, `MS-05` (Law 5), `MS-08`, `Δ01–03`, `Δ05–06`, `Δ16`, `Δ17`, `Δ19` | [x] Complete (4-Artifact Packet) |
| `EX-03` | [High-Temp Pneumatic Flange & Bolted Joint](EX-03-inconel718-pneumatic-flange/SPEC-SHEET.md) | Inconel 718 | AMS 5662, VDI 2230-1, DIN 7190 | `MS-04` (Creep Gate), `MS-05` (Law 5), `MS-08`, `Δ04`, `Δ16`, `Δ18` | [x] Complete (4-Artifact Packet) |
| `EX-04` | [Carburized Helical Gear & Spindle](EX-04-carburized-helical-gear-spindle/SPEC-SHEET.md) | AISI 4140 Q&T | AGMA 2001-D04, DIN 743, ISO 281 | `MS-03` (Law 2), `MS-07`, `Δ07`, `Δ08–09`, `Δ10–12` | [x] Complete (4-Artifact Packet) |
| `EX-05` | [Welded Machine Tool Fixture Gusset](EX-05-welded-fixture-gusset/SPEC-SHEET.md) | AISI 1045 Steel | AWS D1.1, AISC 360, VDI 2230 | `MS-09` (Law 6 HAZ Gate), `Δ05–06`, `Δ16`, `Δ17` | [x] Complete (4-Artifact Packet) |
| `EX-06` | [SAHR Fail-Safe Brake & Linear Actuator](EX-06-sahr-brake-linear-actuator/SPEC-SHEET.md) | AISI 304 SS | ISO 13849-1, EN 13906, ASME B1.5 | `MS-03` (Law 2), `MS-04`, `MS-08`, `Δ07`, `Δ13–15` | [x] Complete (4-Artifact Packet) |
