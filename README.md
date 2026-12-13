# fource-md-kernel

[![DOI](https://zenodo.org/badge/github/1472253735.svg)](https://doi.org/10.5281/zenodo.25140622)

## Live Demo & What This Does

* **Live Browser Workbench (No Install Required):** [https://thefourceprinciples.github.io/fource-md-kernel/]
* **What It Does:** A zero-dependency mechanical design and materials verification calculator built for real shop-floor and engineering workflows. Select an alloy or composite preset (20 material families), apply heat-treat or surface-finish derating, check shaft fatigue, bearing slope, press fits, bolted joints, welds, and tolerance stack-ups across 19 mechanical chapters, and export a **Shop-Floor BOM CSV**, **PDF Verification Report**, or **64-Char SHA-256 Audit Payload (`fource-audit-1.0`)** ready for [https://thefourceprinciples.github.io/Lumen/].
* **Canonical Specification:** [Spec_Sheet.md](Spec_Sheet.md) | **Shop-Floor & Aerospace Examples:** [examples/](examples/)

**Deterministic Verification DAG, Materials Science Kernel (`CIF-MS-000`), and Coherence-Under-Constraint (`CUC`) Suite for Modern Machine Design (`CIF-MD-000`)**

`fource-md-kernel` unifies two foundational engineering disciplines into a single deterministic, zero-regression verification suite powered by **Fource Algebra (PFA, CS, and COA)** and **LGC-002 Multiplicative Survival**:
1. **`CIF-MS-000` (20-Chapter Materials Science & Solid-State Kernel, `MS-01`–`MS-20`):** Reconstructs Carl A. Keyser's *Materials Science in Engineering* alongside modern multi-objective Ashby/LGC ranking, radiation `dpa` displacement damage, engineered composites/metamaterials, additive manufacturing (`LPBF/HIP`), and smart/quantum-resonant actuators, governed by the **7 Derived Fource / CUC Engineering Principles**.
2. **`CIF-MD-000` (19-Chapter Machine Design & Coupled Rotor Kernel, `Δ01`–`Δ19`):** Reconstructs Deutschman, Michels, and Wilson's *Machine Design: Theory and Practice* under modern ASME, ISO, AGMA, VDI, and AWS codes, extended with a real-time **Sakaguchi–Kuramoto Coupled Rotor Phase-Lock & LGC-002 Telemetry Engine (`Δ19`)**.

Instead of evaluating materials or mechanical components in isolation, every module acts as a deterministic **Delta Node** inside a **Directed Acyclic Graph (DAG)**. Modifying any upstream composition, heat treatment, temperature, radiation dose, or geometric tolerance automatically hashes and invalidates coupled downstream subsystems so no design ships without full boundary re-verification.

---

## Core Governing Laws: Fource Algebra Stack

1. **PFA (Phase / Fource Algebra — Order-Invariant Group Lock):**
   \[R_{\text{complex}} = \frac{1}{n} \sum_{k=1}^n e^{i\phi_k}, \qquad r = \vert{}R_{\text{complex}}\vert{} \in [0, 1]\]
   Multi-stage shafts, gear meshes, and rotary carriers fuse via the Kuramoto order parameter r, ensuring phase-alignment coherence is independent of evaluation order.
2. **CS (Coherence Semiring — Min-Plus Distortion Energy):**
   \[C_{\text{total}} = \operatorname{clamp}\!\left(C_K \cdot C_T \cdot C_\phi \cdot C_{\text{ctr}},\; 0,\; 1\right), \qquad C_{\text{ctr}} = \exp(-\gamma_{\text{ctr}} \cdot \rho_{\text{ctr}}), \qquad E_{\text{total}} = -\ln(C_{\text{total}} + 10^{-6})\]
   Coherence multiplies across coupled components while distortion energy \(E_{\text{total}}\) adds along dependency chains—allowing incompatible design requirements to branch into separate hypothesis basins (`branch_contradictions`) and select the minimum-distortion architecture (\(k^* = \arg\min_k E_{\text{total},k}\)).
3. **COA (CUC Operator Algebra — Compose → Constrain → Stabilize):**
   \[x \star_K y = R\bigl(\Pi_K(x \otimes y)\bigr)\]
   Every operation couples states, projects violations onto feasible physical constraints (\(\Pi_K\)), and settles into a verified equilibrium basin (R).

---

## The 7 Derived Fource / CUC Engineering Principles (`CIF-MS-000`)

1. **Weakest-Lens Veto Law (\(C_F = M_{\text{norm}} \cdot C_{\text{thermal}} \cdot C_{\text{env}} \cdot C_{\text{fatigue}}\)):** High yield strength (\(S_y\)) cannot mask fatal galvanic corrosion, radiation embrittlement, or creep (\(T_h \ge 0.40\)); any single lens approaching 0 vetoes global viability (`MS-16`).
2. **Intentional Pre-Stress Shielding (\(\mathcal{C}_{\text{shifted}} = \mathcal{C}_0 - \sigma_{\text{pre}}\)):** Unifies shot-peened steel (`MS-03`), tempered glass (`MS-10`), and prestressed concrete (`MS-12`) by shifting service tensile cycles deeper into the safe elastic basin.
3. **Dissipation-Rate Bifurcation Control (\(\nu = \vert{}dT/dt\vert{} \gtrless \nu_{\text{crit}}\)):** Steers alloys and polymers between equilibrium relaxation (pearlite/annealed) and metastable high-strain trapping (martensite, vitreous glass, LPBF cells) (`MS-07`, `MS-19`).
4. **Slew-Rate Gate & Brittle Cliff Protection (\(\mathcal{P}_{\mathcal{C}}(\dot{\varepsilon}) \le \dot{\varepsilon}_{\max}\)):** Flags ceramics, irradiated lattices, and BCC steels below \(T_{\text{DBTT}}\) under thermal or mechanical shock (`MS-02`, `MS-04`, `MS-17`).
5. **Apophatic Boundary Isolation (\(R(t) = O(t) - N_o(t)\)):** Enforces dielectric isolation (`x ⊗ y = 0`) across dissimilar metal joints (`MS-05`) and substrate/anvil isolation in hardness testing (`MS-02`).
6. **Non-Associative Process Ordering (\((A \star_K B) \star_K C \neq A \star_K (B \star_K C)\)):** Penalizes fusion welding *after* quenching/cold-working due to Heat-Affected Zone (HAZ) softening (`MS-09`).
7. **Symmetry-Protected Lossless Channels (\(\nu \to 0 \mid T < T_c \lor \text{Topo-Protected}\)):** Integrates high-\(T_c\) superconductors (`YBCO`), topological edge states, and altermagnets into zero-dissipation phase-lock mode (`MS-15`, `MS-20`, `Δ19`).

---

## Ecosystem Pipeline & Repository Structure

```text
HTE-Resonance-Observatory (Atomic/Stoichiometric JSON)
       │
       ▼
CIF-MS-000 (20-Chapter Materials & 7-Law Constitutive Kernel: MS-01 – MS-20)
       │
       ▼
CIF-MD-000 (19-Chapter Machine Design & Coupled Rotor DAG: Δ01 – Δ19)
       │
       ▼
Lumen / Hoshi Vault (64-Char SHA-256 Provenance Ledger: fource-audit-1.0)
```

```text
fource-md-kernel/
├── pyproject.toml                   # Zero-dependency standard-library Python package config
├── Spec_Sheet.md                    # Canonical v1.0.0 cross-language physics, unit & SHA-256 spec
├── README.md                        # Unified architecture overview, Fource Algebra & registries
├── LICENSE                          # Apache License 2.0
├── .gitignore                       # Python & local audit exclusions
├── .github/workflows/ci.yml         # Automated Python 3.10–3.12 verification workflow
├── docs/
│   ├── index.html                   # Interactive 20-Chapter MS + 19-Chapter MD Browser Workbench
│   ├── app.js                       # Core Δ04, Δ07, Δ16, Δ18 solvers & Web Crypto SHA-256 renderer
│   ├── app_extra.js                 # Extended Δ01–03, Δ05–06, Δ08–15, Δ17 solvers
│   ├── panels.js                    # Primary DOM panel templates (Δ18, Δ16, Δ04, Δ07)
│   ├── panels_extra.js              # Extended DOM panel templates (Δ17, Δ01–03, Δ05–06, Δ08–15)
│   ├── style.css                    # Workbench layout & print report styling
│   ├── CIF-MS-000.md                # Full 20-Chapter Materials Science & 7-Law Specification
│   └── CIF-MD-000.md                # Full 19-Chapter Machine Design Canonical Specification
├── fource_md/
│   ├── __init__.py                  # Top-level exports (Phasor, DeltaFragment, CUCVerificationGraph)
│   ├── algebra.py                   # PFA Kuramoto fusion, CS distortion E_total, COA & branching
│   ├── ledger.py                    # Unified DeltaFragment with UnifiedCoherenceScore & SHA-256 hash
│   ├── graph.py                     # CIF-MD-000 DAG solver, invalidation & multi-branch evaluator
│   └── deltas/                      # Python verification nodes (MS-01–20 & Δ01–19)
│       ├── __init__.py
│       ├── materials_ms.py          # CIF-MS-000 20-preset constitutive & 7-law evaluator
│       ├── part1_foundations.py     # Δ01–Δ06: Reliability, Materials, Marin Se, Tolerances, Buckling, Fatigue
│       ├── part2_rotary.py          # Δ07–Δ12: Shafts, Journal/Rolling Bearings, Spur/Helical/Worm Gears, Belts
│       └── part3_joints_axisym.py   # Δ13–Δ19: Brakes/Clutches, Springs, Screws, Bolts, Welds, Axisym, Phase-Lock
├── examples/                        # Sample HTE compound JSON & Python DAG audit scripts
└── tests/
    ├── test_fource_algebra.py       # Unit & DAG cascade verification tests (Δ01–Δ18)
    ├── test_materials_ms.py         # CIF-MS-000 20-preset & 7-law regression tests
    └── test_provenance.py           # Python <-> JS SHA-256, CUC & Δ19 Mulberry32 parity tests
```
---

## Quickstart

### 1. Interactive Browser Workbench (`docs/index.html`)
Open `docs/index.html` locally or via GitHub Pages to run the full **Master Orchestrator**:
1. **Import `HTE` JSON $\rightarrow$ `Δ01`** (or choose from 20 canonical `MS-08`–`MS-20` presets)
2. **Chain `MS` $\rightarrow$ `Δ01` $\rightarrow$ `Δ07` $\rightarrow$ `Δ19`** (propagates derated $S_y, E, S_e, G$ across all mechanical tabs and syncs torsional phase lag $\alpha$ into `Δ19`)
3. **Worst-Case Envelope** (`+15%` loads / `-10%` margins across all active chapters)
4. **Export Shop BOM CSV** & **Copy Lumen Audit Payload** (emits a canonical `fource-audit-1.0` JSON + Markdown envelope sealed with a 64-character Web Crypto `SHA-256` `audit_root_hash`)
5. **`MS-16` Auto-Select Best Material** (ranks all 20 material presets via Ashby merit $M$ and LGC-002 survival $C_F$)

### 2. Python 3 Verification Suite
```bash
git clone https://github.com
cd fource-md-kernel
pip install -e .
python -m unittest discover -s tests -v
```

---

## Canonical Registry I: Materials Science (`CIF-MS-000` — `MS-01` to `MS-20`)

| Node | Domain | Primary Physics & Fource Extension |
| :--- | :--- | :--- |
| `MS-01` | Metallic Structure & Bonding | Bravais lattices (BCC/FCC/HCP), anisotropy, dislocations as phase defects ($\alpha_{ij}$) |
| `MS-02` | Elastic / Inelastic Behavior | 0.2% offset gate, resilience $U_r$, toughness $U_t$, Brinell $HBW$ proxy, Hall–Petch |
| `MS-03` | Metallic Fatigue Failure | S–N endurance knee $S_e' = \min(0.50\, S_{ut}, 1400\text{ MPa})$, Marin $k_a$, Goodman line |
| `MS-04` | Elevated Temp & Creep | Homologous creep wall ($T_h \ge 0.40$), Larson–Miller $LMP$, thermal shock $\sigma_{\text{th}}$ |
| `MS-05` | Metallic Corrosion | EMF galvanic potential gap $\Delta E_{\text{galv}}$, passivation, Law 5 dielectric isolation |
| `MS-06` | Alloying & Equilibrium | Hume-Rothery compatibility, Gibbs phase rule, Lever Rule mass partitioning |
| `MS-07` | Diffusion & Heat Treatment | Fick's laws, carburizing case depth, TTT/CCT quench bifurcation, Law 3 tempering |
| `MS-08` | Engineering Metals & Alloys | Ferrous, cast irons, Al, Mg, Ti, Cu, Babbitt bearings, Ni-superalloys |
| `MS-09` | Metal Fabrication Effects | Forging grain flow, casting, Law 6 weld HAZ softening, electroplating H-bake |
| `MS-10` | Inorganic Clay & Glass | Silicate tetrahedra, Griffith flaw fracture, thermally tempered compression shield |
| `MS-11` | Inorganic Cements | Hydration kinetics, Abrams' water–cement ratio law ($w/c$), maturity curves |
| `MS-12` | Concrete & Prestressed | Secant modulus $E_c = 4.7\sqrt{f'_c}\text{ GPa}$, ACI cone breakout, tendon pre-compression |
| `MS-13` | Polymers, Coatings & Adhesives | Glass transition $T_g$ gate, viscoelasticity, elastomers, lap-shear joints |
| `MS-14` | Wood & Orthotropic Composites | $L/R/T$ orthotropy, Hankinson grain-angle projection, MC decay & ACQ galvanic gate |
| `MS-15` | Electric, Magnetic & Piezo | Bandgaps, Seebeck $ZT$, Curie $T_C$, altermagnetism, dielectric breakdown, PZT |
| `MS-16` | Multi-Objective Selection | Ashby merit indices ($M_1$–$M_4$), Apophatic screening, LGC-002 survival $C_F$ |
| `MS-17` | Radiation & Space Effects | Displacement dose ($\text{dpa}$), $\Delta T_{\text{DBTT}}$ brittle shift, void swelling, PTFE ban |
| `MS-18` | Composites & Metamaterials | Voigt/Reuss bounds, symmetric $[ABD]$ laminates, Tsai–Wu, gyroid lattices |
| `MS-19` | Additive Manufacturing | $G\text{–}R$ solidification, $VED$ energy corridor, $XY/Z$ anisotropy, HIP densification |
| `MS-20` | Smart & Quantum Materials | Nitinol SMA recovery, Terfenol-D, tunable MR fluid $\tau(B)$, YBCO superconductivity |

---

## Canonical Registry II: Machine Design (`CIF-MD-000` — `Δ01` to `Δ19`)

| Delta | Document ID | Module Domain | Primary Standards |
| :--- | :--- | :--- | :--- |
| `Δ01` | `CH01-MD-001` | Design Methodology & Reliability | ASME Y14.5, Hasofer–Lind $\beta$ |
| `Δ02` | `CH02-MD-002` | Materials & Process Anisotropy | Ashby Indices, ASTM / SAE, `CIF-MS-000` |
| `Δ03` | `CH03-MD-003` | Mechanical Properties & Fatigue | ASTM E8 / E23 / E466, Marin $S_e$ |
| `Δ04` | `CH04-MD-004` | Manufacturing & Tolerance Stack-Ups | ASME Y14.5, ISO 286, RSS / $C_{pk}$ |
| `Δ05` | `CH05-MD-005` | Stress, Strain & Buckling Analysis | Castigliano, Pilkey $K_t$, Hertz |
| `Δ06` | `CH06-MD-006` | Failure Theories & Fracture Mechanics | von Mises, Goodman, Miner, ASTM E399 |
| `Δ07` | `CH07-MD-007` | Shafts, Keys, Couplings & U-Joints | DIN 743, Rayleigh–Ritz, ISO 1940-1 |
| `Δ08` | `CH08-MD-008` | Journal Bearings & Lubrication | Reynolds Wedge, Sommerfeld, ISO 7902 |
| `Δ09` | `CH09-MD-009` | Rolling Contact Bearings | ISO 281 ($L_{nm}$), ISO 4406 EHL |
| `Δ10` | `CH10-MD-010` | Spur Gears & Involute Kinematics | ANSI/AGMA 2001-D04, ISO 6336 |
| `Δ11` | `CH11-MD-011` | Helical, Bevel & Worm Gears | AGMA 2001 / 2003 / 6034 |
| `Δ12` | `CH12-MD-012` | Belt & Chain Drives | RMA IP-20, ISO 5296, ASME B29.1 |
| `Δ13` | `CH13-MD-013` | Brakes, Clutches & Friction | SAE J661, ISO 13849-1 (SAHR) |
| `Δ14` | `CH14-MD-014` | Mechanical Springs | EN 13906, Wahl $K_w$, Zimmerli |
| `Δ15` | `CH15-MD-015` | Power Screws & Linear Actuation | ASME B1.5, ISO 2901 / 3408 |
| `Δ16` | `CH16-MD-016` | Threaded Fasteners & Preload | VDI 2230-1, ISO 898-1, DIN 25201 |
| `Δ17` | `CH17-MD-017` | Welded & Adhesive Joints | AWS D1.1, IIW FAT, ASTM D1002 |
| `Δ18` | `CH18-MD-018` | Axisymmetric Cylinders & Rotors | ASME BPVC VIII Div 3, DIN 7190 |
| `Δ19` | `CH19-MD-019` | Coupled Rotor Phase-Lock & LGC-002 | Sakaguchi–Kuramoto, $\mathbb{Z}_6$ Pinning, ESP32 LUT |

---

## License & Commercial Custom Builds
`fource-md-kernel` is licensed under the **GNU Affero General Public License v3.0 (`AGPL-3.0`)**.  
Copyright © 2026 Gage Michael Fry (`The Fource Principles`). All rights reserved.

* **Free & Open Core:** Anyone may inspect, run, or fork this public repository under `AGPL-3.0` terms, provided original copyright notices remain intact and any modified or hosted derivatives remain open-source under `AGPL-3.0`.
* **Private Shop-Floor Builds & Print Verification:** Need a private, offline, shop-branded version with your internal material inventory, quoting formulas, or done-for-you `EX-01` Job Traveler verification packets? Contact **Gage Fry** directly for commercial licensing and flat-rate verification services.
