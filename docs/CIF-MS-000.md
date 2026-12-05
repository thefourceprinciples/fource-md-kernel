# CIF-MS-000 // Materials Science in Engineering — Fource Kernel Specification

**Baseline Text:** Carl A. Keyser, *Materials Science in Engineering* (Legacy Physical Reference)  
**Architecture Pattern:** Layer 1 (Standard Textbook Mechanics & Metallurgy) + Layer 2 (Fource Coherence & Constraint Extension)  
**Ecosystem Bridges:** `HTE-Resonance-Observatory` (Atomic/Stoichiometric Input) $\rightarrow$ `CIF-MS-000` (Microstructural & Constitutive State) $\rightarrow$ `fource-md-kernel` (`CIF-MD-000` Machine Design Audit) $\rightarrow$ `Lumen` (SHA-256 Provenance Gate)

---

## Architectural Gap Matrix (Current Kernel vs. Full Materials Science)

| Physical Domain | Legacy Textbook Law | Current Kernel Status | Planned Fource Extension (`MS-Δ`) |
| :--- | :--- | :--- | :--- |
| **Stoichiometry & Bonding** | Valence, electronegativity ($\Delta\chi$), metallic/ionic/covalent bonding | **ACTIVE** (`HTE` $C_\theta$, $C_{\text{HTE}}$, `overlay_state`) | Map `block`/`group` directly to BCC/FCC/HCP lattice eigenmodes. |
| **Thermal History (TTT/CCT)** | Quenching, tempering, annealing, precipitation hardening | **GAP** (Static $S_y, E$ import only) | Add heat-treatment state multiplier (`Annealed`, `Q&T`, `Cold-Worked`). |
| **Thermal Derating & Creep** | Strength loss vs. homologous temperature ($T_{\text{op}} / T_m > 0.4$) | **GAP** (Room-temperature assumption) | Add $T_{\text{op}}$ boundary wall clamping $S_y(T)$ and flagging creep. |
| **Fatigue & Galvanic Decay** | S–N endurance curves, galvanic series ($\Delta E^\circ$), SCC | **GAP** (Static safety factors only) | Couple `HTE` $\Delta\chi$ across press-fits/bolts to flag galvanic drift. |

---

## Canonical Table of Contents & Kernel Specifications

### Part I: Metallic Materials & Solid-State Structure

#### Chapter 1: Fundamentals of Metallic Structure (`MS-01` — Subsections Verified)
* **1.1 Submicroscopic Structure of Metallic Substances** — Atomic structure, valence shells, unit cells, BCC/FCC/HCP Bravais lattices.
* **1.2 Metallic Crystal Binding** — Delocalized electron gas, interatomic spacing, potential-energy wells.
* **1.3 Anisotropy** *(Note: labeled 1.4 in raw draft notes)* — Directional dependence of elastic modulus and slip planes.
* **1.4 Microscopic and Macroscopic Structure of Metallic Materials** — Grains, grain boundaries, dendrites, ingot macrostructure.
* **1.5 Imperfections in the Submicroscopic Structure of Metallic Substances** — Point vacancies, interstitials, edge/screw dislocations, stacking faults.
* **1.6 Summary**
* **Fource Kernel Spec (`MS-01`):** Maps alloy stoichiometry onto $\mathbb{S}^1$ / $\mathbb{Z}_{12}$ phase manifolds (`HTE` $C_\theta$, $\Delta\chi$); models ideal lattices as $\mathbb{Z}_6$/$\mathbb{Z}_4$ eigenmodes and dislocations/solutes as phase-lag frustration ($\alpha_{ij}$).

#### Chapter 2: Mechanical Properties & Testing of Metals (`MS-02` — Subsections Pending Audit)
* **Scope:** Elastic vs. plastic deformation, Hooke's Law, engineering vs. true stress–strain, yield ($S_y$), tensile ($S_{ut}$), hardness, impact toughness, creep, and fatigue.
* **Fource Kernel Spec (`MS-02`):** Defines the hard constraint manifold $\mathcal{C}$ clamping candidate states via $\mathcal{P}_{\mathcal{C}}(\tilde{\mathbf{x}})$ and feeding `Fource-MD` Chapters $\Delta 01\text{–}06$.

#### Chapter 3: Plastic Deformation, Strain Hardening & Annealing (`MS-03` — Subsections Pending Audit)
* **Scope:** Slip systems, Schmid's Law, twinning, cold working, recovery, recrystallization temperature, and grain growth.
* **Fource Kernel Spec (`MS-03`):** Models cold-work dislocation pile-up as stored strain energy and annealing as thermal dissipation ($-\nu \mathcal{L}(\mathbf{x}_t)$) resetting the lattice to a low-entropy eigenmode.

#### Chapter 4: Phase Diagrams & Alloy Systems (`MS-04` — Subsections Pending Audit)
* **Scope:** Solid solutions (Hume-Rothery rules), Gibbs Phase Rule ($F = C - P + 2$), binary isomorphous/eutectic/eutectoid phase diagrams, and the Lever Rule.
* **Fource Kernel Spec (`MS-04`):** Formulates temperature–composition phase maps as attractor basins governed by mass conservation ($\sum w_i = 1$).

#### Chapter 5: Heat Treatment of Steel & Nonferrous Alloys (`MS-05` — Subsections Pending Audit)
* **Scope:** $\text{Fe–Fe}_3\text{C}$ diagram, austenite, ferrite, pearlite, bainite, martensite, TTT/CCT curves, hardenability, quenching, tempering, and age hardening.
* **Fource Kernel Spec (`MS-05`):** Models cooling rate $\nu = |dT/dt|$ as the bifurcation parameter separating equilibrium pearlite eigenmodes from metastable martensite.

#### Chapter 6: Engineering Ferrous & Nonferrous Alloys (`MS-06` — Subsections Pending Audit)
* **Scope:** Carbon/alloy steels, stainless steels, cast irons, and Al, Cu, Ti, Ni, Mg alloys.
* **Fource Kernel Spec (`MS-06`):** Canonical Material Property Lookup Table (`MAT-DB`) with SHA-256 provenance digests and LGC-002 coherence scores.

#### Chapter 7: Corrosion, Oxidation & Surface Degradation (`MS-07` — Subsections Pending Audit)
* **Scope:** Galvanic series, electrochemical cells, localized corrosion, stress-corrosion cracking (SCC), passivation, and cathodic protection.
* **Fource Kernel Spec (`MS-07`):** Models electrochemical potential gradients ($\Delta E^\circ$) as boundary drift and passivation as active boundary stabilization.

---

### Part II: Inorganic Nonmetallic Materials

#### Chapter 8: Ceramics, Glass & Refractories (`MS-08` — Subsections Pending Audit)
* **Scope:** Ionic/covalent networks, silicates, crystalline ceramics vs. glasses, glass transition ($T_g$), Griffith brittle fracture, thermal shock, and refractories.
* **Fource Kernel Spec (`MS-08`):** Rigid directional networks with zero plastic slew-rate margin (brittle fracture cutoff).

#### Chapter 9: Portland Cement, Concrete & Composite Aggregates (`MS-09` — Subsections Pending Audit)
* **Scope:** Hydration chemistry, water–cement ratio, curing kinetics, aggregate grading, and reinforced concrete.
* **Fource Kernel Spec (`MS-09`):** Time-dependent hydration convergence under water–cement conservation bounds.

---

### Part III: Organic Materials & Engineered Composites

#### Chapter 10: Polymers & Plastics (`MS-10` — Subsections Pending Audit)
* **Scope:** Addition/condensation polymerization, thermoplastics, thermosets, elastomers, crystallinity, viscoelasticity, $T_g$, and creep relaxation.
* **Fource Kernel Spec (`MS-10`):** Viscoelastic relaxation modeled via coupled spring-dashpot dissipation kernels.

#### Chapter 11: Composite Materials & Wood / Natural Fibers (`MS-11` — Subsections Pending Audit)
* **Scope:** Fiber-reinforced polymers, matrix–fiber load transfer, Rule of Mixtures, laminates, and anisotropic wood structure.
* **Fource Kernel Spec (`MS-11`):** Anisotropic tensor coupling ($x \otimes y$) bounded by Voigt/Reuss stiffness limits.

#### Chapter 12: Materials Selection & Failure Analysis (`MS-12` — Subsections Pending Audit)
* **Scope:** Performance merit indices, environment matching, fractography, and nondestructive testing (NDT).
* **Fource Kernel Spec (`MS-12`):** Multi-lens LGC-002 Survival Product ($C_F = \prod C_k$) ranking materials across mechanical, thermal, environmental, and provenance gates.
