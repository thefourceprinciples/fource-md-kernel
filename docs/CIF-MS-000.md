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

#### Chapter 2: Ordinary Elastic and Inelastic Behavior of Metallic Materials (`MS-02` — Subsections Verified & CUC-Overhauled)

* **2.1 Elastic and Plastic Action and Rupture** — Reversible atomic bond stretching vs. irreversible slip and ultimate separation.
  * *CUC / Fource Reformulation:* Defines the three fundamental topological regimes of the state space $\Omega$:
    1. **Elastic Eigenmode ($\mathcal{C}_{\text{el}}$):** Reversible potential well where unloading restores $\mathbf{x}_t \to \mathbf{x}_0$ with zero residual distortion ($E_{\text{dist}} = 0$).
    2. **Inelastic / Plastic Flow ($\mathcal{C}_{\text{pl}}$):** Controlled manifold excursion past yield ($S_y$) where slip steps accumulate permanent plastic strain ($\varepsilon_p > 0$) without losing global connectivity.
    3. **Rupture Cliff ($\partial\Omega_{\text{rupt}}$):** Hard topological fracture boundary where cohesion collapses ($C_{\text{total}} \to 0$).
* **2.2 Tensile Stress–Strain Curves** — True stress ($\sigma_t = F/A_i$) and true strain ($\varepsilon_t = \ln(L_i/L_0)$) vs. engineering curves; strain-hardening exponent ($n$).
  * *CUC / Fource Reformulation:* Models the constitutive trajectory $\sigma_t = K \varepsilon_t^n$ (Hollomon relation) as a **nonlinear forcing-dissipation curve**, separating apparent geometric necking from true lattice hardening.
* **2.3 Tensile Testing: Apparent Stress–Strain Relationship** — Engineering stress ($\sigma = F/A_0$), engineering strain ($\varepsilon = \Delta L/L_0$), proportional limit, elastic limit, and 0.2% offset yield.
  * *CUC / Fource Reformulation:* Establishes the **0.2% Offset Gate ($\tau_{0.2}$)**—the operational projection threshold $\mathcal{P}_{\mathcal{C}}$ separating reversible design states from permanent geometric drift in `Fource-MD` ($\Delta 01\text{–}06$).
* **2.4 Mechanical Properties from Tension Test** — Modulus of elasticity ($E$), yield strength ($S_y$), ultimate tensile strength ($S_{ut}$), percent elongation ($\%EL$), percent reduction in area ($\%RA$), modulus of resilience ($U_r = \frac{S_y^2}{2E}$), and modulus of toughness ($U_t$).
  * *CUC / Fource Reformulation:*
    - **Resilience ($U_r$):** Maximum elastic energy capacity before leaving the reversible eigenmode.
    - **Toughness ($U_t$):** Total integrated energy absorption capacity before rupture—mapped directly onto the **$C_\infty$ (Real/Continuous)** and **$C_{\text{ctr}}$ (Contradiction/Failure Margin)** lenses of `LGC-002`.
* **2.5 Hardness** — Resistance to localized plastic indentation, scratching, and abrasion.
  * *CUC / Fource Reformulation:* Measures **local surface constraint resistance** ($\mathcal{P}_{\mathcal{C},\text{local}}$) against concentrated contact forcing (directly governing Hertzian contact in `Fource-MD` $\Delta 08\text{–}09$ Bearings and $\Delta 10\text{–}12$ Gears).
* **2.6 Hardness Testing** — Brinell ($HBW$), Rockwell ($HRA/HRB/HRC$), Vickers ($HV$), and Knoop microhardness indentations.
  * *CUC / Fource Reformulation:* Standardizes multi-scale probe operators—mapping macro-indentation ($HBW/HRC$) to bulk grain averages and micro-indentation ($HV/HK$) to individual phase domains.
* **2.7 Precautions for Hardness Testing** — Minimum specimen thickness ($10\times$ indentation depth), edge distance ($3\times$ diameter), surface flatness, and anvil support.
  * *CUC / Fource Reformulation:* Enforces **Apophatic Boundary Isolation**—preventing boundary wall reflections and substrate compliance artifacts from polluting the local measurement (analogous to spike/boundary gating in `Fource-A` Tab 4).
* **2.8 Application of Hardness Tests** — Empirical conversion to tensile strength ($S_{ut} \approx 3.45 \times HBW$ in MPa for steels), heat-treatment verification, and nondestructive shop-floor QC.
  * *CUC / Fource Reformulation:* Provides a fast, nondestructive **Proxy Estimator** that maps shop-floor hardness readings directly into `Fource-MD` yield/tensile inputs with a known confidence penalty in lens $C_T$ (Provenance/Trust).
* **2.9 Notched-Bar Impact Testing** — Charpy V-notch and Izod pendulum tests measuring dynamic fracture energy (Joules / ft-lbf).
  * *CUC / Fource Reformulation:* High-slew-rate **Shock Pulse Audit** ($\dot{\varepsilon} \gg 1$) testing whether the lattice can dissipate sudden kinetic impulses without brittle cleavage.
* **2.10 Application of Notched-Bar Impact Tests** — Ductile-to-Brittle Transition Temperature (DBTT) curves and notch sensitivity ($K_f$).
  * *CUC / Fource Reformulation:* Defines the **Thermal-Impact Bifurcation Wall ($T_{\text{DBTT}}$)**—for BCC metals, dropping below $T_{\text{DBTT}}$ collapses plastic slew-rate capacity, snapping the material from ductile absorption to brittle cleavage.
* **2.11 Theory of Elastic Action** — Interatomic force-distance curves ($F(r) = -\frac{dU}{dr}$), equilibrium bond spacing ($r_0$), and thermal expansion asymmetry.
  * *CUC / Fource Reformulation:* Links continuum Hooke's Law ($E \propto \left.\frac{d^2U}{dr^2}\right|_{r_0}$) directly back to **`HTE-Resonance-Observatory`** electronic bond stiffness and harmonic potential wells.
* **2.12 Theory of Inelastic Action** — Critical resolved shear stress (Schmid's Law: $\tau_R = \sigma \cos\phi \cos\lambda$), edge/screw dislocation glide, cross-slip, and twinning.
  * *CUC / Fource Reformulation:* Models plastic yield as **localized phase-slip propagation** along close-packed crystal planes—where dislocations act as mobile topological phase defects ($\Delta\theta = 2\pi/b$) that relieve shear stress without breaking global lattice order.
* **2.13 Theoretical Strength** — Frenkel's theoretical shear strength ($\tau_{\text{th}} \approx \frac{G}{2\pi}$) vs. actual observed yield strength ($100\times$ to $1000\times$ lower due to dislocations).
  * *CUC / Fource Reformulation:* Quantifies the **Ideal-vs-Real Defect Gap**—showing why an unfrustrated crystal eigenmode ($\tau_{\text{th}}$) is orders of magnitude stronger than a defect-populated engineering lattice, and setting the absolute physical upper bound for `Fource-MD`.
* **2.14 Modifying Effects of Service Conditions** — Temperature ($T_{\text{op}}$), strain rate ($\dot{\varepsilon}$), triaxial stress states, and cyclic loading effects on $S_y$ and ductility.
  * *CUC / Fource Reformulation:* Implements **Environmental Derating Operators** $\mathcal{D}(T_{\text{op}}, \dot{\varepsilon})$ that dynamically shrink the safe constraint manifold $\mathcal{C}$ at elevated homologous temperatures ($T_{\text{op}}/T_m > 0.4$) or high triaxial constraint.
* **2.15 Methods of Improving Strength** — Solid-solution strengthening, grain-size refinement (Hall–Petch: $\sigma_y = \sigma_0 + k_y d^{-1/2}$), strain hardening (cold work), and precipitation/martensitic phase transformations.
  * *CUC / Fource Reformulation:* Formalizes **Intentional Phase-Lag Frustration ($\alpha_{ij}$)**—deliberately introducing controlled solute atoms, grain boundaries, or precipitates as **pinning barriers** that block dislocation glide and expand the elastic yield basin $\mathcal{C}_{\text{el}}$.
* **2.16 Summary** — Synthesis of elastic stiffness, plastic flow mechanisms, and empirical testing gates.
  * *CUC / Fource Reformulation:* Consolidates Chapter 2 into the **Canonical Constitutive State Packet (`MS-02-JSON`)** ready for ingestion by `fource-md-kernel` and `Lumen`.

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
