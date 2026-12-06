# CIF-MD-000 // Mechanical Engineering Design — Fource Kernel Specification

**Specification Version:** `1.0.0-canonical` (Aligned with `Spec_Sheet.md` & `fource-audit-1.0`)  
**Baseline Text:** J. Edward Shigley / Budynas & Nisbett, *Mechanical Engineering Design* & Norton, *Machine Design*  
**Architecture Pattern:** Layer 1 (Classical Continuum, Tribological & Kinematics Equations) + Layer 2 (Fource Coherence Under Constraint & Deterministic Ledger Provenance)  
**Ecosystem Pipeline:** `HTE-Resonance-Observatory` $\rightarrow$ `CIF-MS-000` (`MS-01`–`MS-20`) $\rightarrow$ `CIF-MD-000` (`Δ01`–`Δ19`) $\rightarrow$ `Lumen` / `Hoshi` Canonical Vault

---

## 1. Canonical SI Engine & Dual-Unit Interface Contract

All internal kernel solvers in `fource_md/` (Python) and `docs/` (JavaScript) execute exclusively in **canonical SI units**. Imperial (`INCH`) inputs are converted at ingestion and reconverted solely at presentation:

| Physical Quantity | Canonical SI Unit | Imperial Input Unit | Exact Conversion Factor (`Imperial -> SI`) |
| :--- | :--- | :--- | :--- |
| **Length / Diameter / Gap** | $\text{mm}$ (or $\text{m}$) | $\text{in}$ | $\times 25.4\text{ mm/in}$ ($\times 0.0254\text{ m/in}$) |
| **Force / Load** | $\text{N}$ (or $\text{kN}$) | $\text{lbf}$ (or $\text{klbf}$) | $\times 4.44822\text{ N/lbf}$ |
| **Torque / Bending Moment** | $\text{N}\cdot\text{m}$ | $\text{lb}\cdot\text{ft}$ | $\times 1.35582\text{ N}\cdot\text{m}/(\text{lb}\cdot\text{ft})$ |
| **Stress / Strength** | $\text{MPa}$ ($\text{N/mm}^2$) | $\text{ksi}$ | $\times 6.89476\text{ MPa/ksi}$ |
| **Elastic / Shear Modulus** | $\text{GPa}$ | $\text{Mpsi}$ | $\times 6.89476\text{ GPa/Mpsi}$ |
| **Spring / Joint Stiffness** | $\text{kN/mm}$ | $\text{klbf/in}$ | $\times 0.175127\text{ (kN/mm)}/(\text{klbf/in})$ |

---

## 2. Canonical Machine Design Modules (`Δ01` – `Δ19`)

### Part I: Foundations, Tolerances & Structural Mechanics

#### `Δ01–Δ03`: Foundations, Reliability & Fatigue Endurance (`fd_*`)
* **Legacy Engineering Basis:** Gaussian reliability index ($\beta$), probability of failure ($p_f$), Marin endurance limit modification ($S_e = k_a k_b k_c S_e'$), and Ashby specific performance indices ($M_1 = \sqrt{E}/\rho$, $M_2 = S_{ut}^{2/3}/\rho$).
* **CUC / Fource Reformulation:** Bridges upstream `CIF-MS-000` constitutive properties ($E, S_{ut}, \rho$) into structural reliability basins, enforcing a minimum target reliability index $\beta \ge 3.5$ ($p_f \le 2.33 \times 10^{-4}$).
* **Kernel Equations & Gates:**
  - $z = \beta / \sqrt{2}$, $\quad p_f = \frac{1}{2}\left(1 - \operatorname{erf}(z)\right)$
  - $S_e' = \min(0.50\, S_{ut},\; 1400\text{ MPa})$, $\quad k_b = \begin{cases} 1.24\, d^{-0.107} & d \le 51\text{ mm} \\ 1.51\, d^{-0.157} & d > 51\text{ mm} \end{cases}$, $\quad S_e = k_a k_b (0.897) S_e'$
  - **Hard Gate (`PASS`):** $\beta \ge 3.5$.

#### `Δ04`: Tolerance Stack-Up & Dimensional Closure (`st_*`)
* **Legacy Engineering Basis:** 1D linear Worst-Case ($\text{WC} = \sum |t_i|$) and statistical Root-Sum-Square ($\text{RSS} = \sqrt{\sum t_i^2}$) tolerance accumulation against nominal assembly clearance ($g_{\text{nom}}$).
* **CUC / Fource Reformulation:** Enforces **Geometric Closure Conservation** across mating sub-assemblies so thermal expansion (`MS-04`), radiation swelling (`MS-17`), and additive distortion (`MS-19`) do not collapse required clearance ($g_{\min}$).
* **Kernel Equations & Gates:**
  - $g_{\text{WC}} = g_{\text{nom}} - \sum_{i=1}^4 |t_i|$, $\quad g_{\text{RSS}} = g_{\text{nom}} - \sqrt{\sum_{i=1}^4 t_i^2}$
  - **Hard Gate (`PASS`):** $g_{\text{RSS}} \ge g_{\min}$ (with secondary advisory flag if $g_{\text{WC}} < 0$).

#### `Δ05–Δ06`: Principal Stress, Von Mises Yield & Euler Buckling (`sr_*`)
* **Legacy Engineering Basis:** 2D Mohr's circle principal stresses ($\sigma_1, \sigma_2$), distortion-energy von Mises equivalent stress ($\sigma_{\text{vm}}$), and Euler column buckling critical load ($P_{\text{cr}}$).
* **CUC / Fource Reformulation:** Couples live elastic modulus $E$ and yield strength $S_y$ directly from `CIF-MS-000` (`msComputedState`) to guard simultaneously against ductile yielding and slender compressive bifurcation.
* **Kernel Equations & Gates:**
  - $\sigma_{1,2} = \frac{\sigma_x + \sigma_y}{2} \pm \sqrt{\left(\frac{\sigma_x - \sigma_y}{2}\right)^2 + \tau_{xy}^2}$, $\quad \sigma_{\text{vm}} = \sqrt{\sigma_1^2 - \sigma_1\sigma_2 + \sigma_2^2}$
  - $P_{\text{cr}} = \frac{\pi^2 E I}{L_e^2}$, $\quad \text{SF}_b = \frac{P_{\text{cr}}}{\max(P, 0.01)}$
  - **Hard Gate (`PASS`):** $\text{SF}_b \ge 2.0$ and $\sigma_{\text{vm}} \le S_y$.
### Part II: Rotating Machinery, Tribology & Power Transmission

#### `Δ07`: Rotating Shafts, Fatigue Sizing & Bearing Slope (`sh_*`)
* **Legacy Engineering Basis:** ASME / Modified Goodman shaft fatigue sizing under alternating bending moment ($M_a$) and steady torsion ($T_m$), paired with mid-span radial deflection ($\delta$) and bearing angular slope ($\theta_{\text{slope}}$).
* **CUC / Fource Reformulation:** Treats rotating shafts as **torsional-bending waveguides**—pulling live elastic modulus $E$ and endurance limit $S_e$ from `CIF-MS-000` (`MS-03` / `MS-08`) and exporting shaft diameter $d$, span $L$, torque $T_m$, and speed directly into the **`Δ19` Phase-Lock Bridge**.
* **Kernel Equations & Gates:**
  - $d_{\min} = \left[\frac{16 N}{\pi} \left(\frac{4.0 M_a}{S_e} + \frac{\sqrt{3} \cdot 1.6 T_m}{S_{ut}}\right)\right]^{1/3}$, $\quad I = \frac{\pi d_{\min}^4}{64}$
  - $\theta_{\text{slope}} = \frac{F_{\text{rad}} L^2}{16 E I}$, $\quad \delta = \frac{F_{\text{rad}} L^3}{48 E I}$, $\quad d_{\text{stiff}} = \left(\frac{64 F_{\text{rad}} L^2}{16 \pi E \theta_{\lim}}\right)^{1/4}$
  - **Hard Gate (`PASS`):** $\theta_{\text{slope}} < \theta_{\lim}$ (default $0.001\text{ rad}$).

#### `Δ08–Δ09`: Rolling-Element & Hydrodynamic Journal Bearings (`br_*`)
* **Legacy Engineering Basis:** ISO 281 dynamic equivalent load ($P_{\text{eq}}$) and $L_{10h}$ fatigue life rating for rolling bearings, coupled with Raimondi–Boyd hydrodynamic journal Sommerfeld number ($S$) and projected bearing pressure ($P_{\text{proj}}$).
* **CUC / Fource Reformulation:** Enforces dual **Subsurface Fatigue Horizon + Fluid-Film Separation** bounds so bearing interfaces neither spall prematurely nor collapse into boundary metal-to-metal wear (`MS-08` Babbitt/Bronze).
* **Kernel Equations & Gates:**
  - $P_{\text{eq}} = 0.56 F_r + 1.45 F_a$, $\quad L_{10h} = \frac{10^6}{60\, n_{\text{rpm}}} \left(\frac{C}{P_{\text{eq}}}\right)^3$
  - $P_{\text{proj}} = \frac{W}{2 R L}$, $\quad S = \left(\frac{R}{c}\right)^2 \frac{\mu_{\text{dyn}} (n_{\text{rpm}}/60)}{P_{\text{proj}}}$
  - **Hard Gate (`PASS`):** $L_{10h} \ge 20{,}000\text{ hrs}$ and $S \ge 0.05$.

#### `Δ10–Δ12`: Helical/Spur Gears & Chain Drives (`gr_*`)
* **Legacy Engineering Basis:** Transverse pressure angle ($\phi_t$), pitch-line velocity ($V$), transmitted tangential ($W_t$), radial ($W_r$), and axial ($W_a$) gear tooth force components, plus roller-chain polygonal chordal speed ripple.
* **CUC / Fource Reformulation:** Guards mesh kinematics against **involute base-circle undercutting** ($Z_p < 18$) and **high-velocity dynamic shock** ($V > 30\text{ m/s}$), while quantifying chordal ripple forcing into `Δ19`.
* **Kernel Equations & Gates:**
  - $\phi_t = \arctan\left(\frac{\tan 20^\circ}{\cos\psi}\right)$, $\quad d_p = \frac{m_n Z_p}{\cos\psi}$, $\quad V = \pi d_p \frac{n_{\text{rpm}}}{60}$
  - $W_t = \frac{1000\, P_{\text{kW}}}{V}$, $\quad W_r = W_t \tan\phi_t$, $\quad W_a = W_t \tan\psi$, $\quad \text{Ripple}\% = \left(1 - \cos\frac{\pi}{Z_s}\right) \times 100$
  - **Hard Gate (`PASS`):** $Z_p \ge 18$ and $V \le 30\text{ m/s}$.

---

### Part III: Actuators & Fastening Joints

#### `Δ13–Δ15`: Disc Brakes, Helical Springs & Power Screws (`ac_*`)
* **Legacy Engineering Basis:** Uniform-wear annular disc brake torque ($T_{\text{brk}}$), helical compression spring index ($C = D/d$) and Wahl curvature shear stress ($\tau_{\text{spr}}$), and Acme power-screw raising torque ($T_{\text{scr}}$) and self-locking condition.
* **CUC / Fource Reformulation:** Enforces **Passive Self-Locking Containment** on vertical lift screws and **Coil Buckling/Curvature Bounds** ($4 \le C \le 12$) on energy-storing springs.
* **Kernel Equations & Gates:**
  - $T_{\text{brk}} = \frac{1}{2} N_{\text{faces}} \mu F_a (R_o + R_i)$
  - $C = \frac{D}{d}$, $\quad K_w = \frac{4C - 1}{4C - 4} + \frac{0.615}{C}$, $\quad \tau_{\text{spr}} = K_w \frac{8 F_{\text{spr}} D}{\pi d^3}$
  - Self-Lock Gate: $\pi \mu d_m \sec(14.5^\circ) > \text{lead}$
  - **Hard Gate (`PASS`):** $4 \le C \le 12$ and Acme screw self-locking satisfied.

#### `Δ16`: Preloaded Bolted Flange Joints (`bt_*`)
* **Legacy Engineering Basis:** Proof preload ($F_i$), joint stiffness ratio ($C = k_b / (k_b + k_m)$), peak bolt proof-load utilization, flange separation safety factor ($N_{\text{sep}}$), and nut-factor tightening torque ($T = K F_i d$).
* **CUC / Fource Reformulation:** Locks bolted interfaces inside a **pre-compressed clamping basin** (`Law 2`) while auditing galvanic/hydrogen-embrittlement flags from `MS-05` and `MS-09`.
* **Kernel Equations & Gates:**
  - $F_i = \eta_{\text{ratio}} A_t S_p$, $\quad C = \frac{k_b}{k_b + k_m}$, $\quad N_{\text{sep}} = \frac{F_i}{(1 - C) P_{\text{ext}}}$, $\quad \sigma_{\text{pct}} = \frac{F_i + C P_{\text{ext}}}{A_t S_p} \times 100$
  - **Hard Gate (`PASS`):** $N_{\text{sep}} \ge 1.5$ and $\sigma_{\text{pct}} \le 92\%$.

#### `Δ17`: AWS Structural Fillet Welds (`wl_*`)
* **Legacy Engineering Basis:** Effective throat thickness ($t_e = 0.707\, h$), primary throat shear stress ($\tau = F / (t_e L)$), and AWS allowable weld metal shear ($0.30\, S_{ut}$).
* **CUC / Fource Reformulation:** Couples throat shear margin directly with **`MS-09` Law 6 Non-Associative HAZ Softening**, flagging if post-Q&T welding erases base alloy strength.
* **Kernel Equations & Gates:**
  - $t_e = 0.707\, h$, $\quad \tau = \frac{F}{t_e L}$, $\quad \tau_{\text{allow}} = 0.30\, S_{ut}$, $\quad \text{SF} = \frac{\tau_{\text{allow}}}{\tau}$
  - **Hard Gate (`PASS`):** $\text{SF} \ge 1.5$ and zero `HAZ` soft-zone alerts.

#### `Δ18`: Thick-Walled Cylinder Interference Press Fits (`pf_*`)
* **Legacy Engineering Basis:** Lamé thick-walled cylinder radial interface pressure ($p$), frictional slip torque capacity ($T_{\text{slip}}$), and maximum bore tangential hoop stress ($\sigma_{\text{hoop}}$).
* **CUC / Fource Reformulation:** Audits interference fits against dual slip and bore-yielding cliffs while checking mixed-metal galvanic potential (`MS-05`) and brittle ceramic hoop limits (`MS-10`).
* **Kernel Equations & Gates:**
  - $p = \frac{E\, \delta_r}{2 R}\left(1 - \frac{R^2}{R_o^2}\right)$, $\quad T_{\text{slip}} = 2\pi R^2 L \mu p$, $\quad \sigma_{\text{hoop}} = p \left(\frac{R_o^2 + R^2}{R_o^2 - R^2}\right)$
  - **Hard Gate (`PASS`):** $\text{SF}_{\text{slip}} = T_{\text{slip}} / T_{\text{req}} \ge 2.0$ and $\text{SF}_{\text{yield}} = S_y / \sigma_{\text{hoop}} \ge 1.5$.
### Part IV: Coupled Rotor Dynamics & Phase-Lock (`Δ19`)

#### `Δ19`: Sakaguchi–Kuramoto Phase-Lock & `LGC-002` Sub-Lattice Telemetry (`pl_*`)
* **Physical & Dynamical Basis:** Models $N$ coupled rotating shafts, planetary gear carriers, or electromechanical oscillators on $\mathbb{S}^1$ subject to torsional phase lag ($\alpha$), six-fold $\mathbb{Z}_6$ lattice pinning ($\nu$), natural speed detuning ($\gamma$), and actuator slew-rate clamping ($\dot{\theta}_{\max}$).
* **Governing ODE & Slew-Rate Projection:**
  $$\dot{\theta}_i = \mathcal{P}_{\text{slew}}\!\left(\omega_i + \frac{K}{N}\sum_{j \neq i} \sin(\theta_j - \theta_i - \alpha) - \nu \sin(6\theta_i),\; \dot{\theta}_{\max}\right)$$
* **`Δ07` Shaft Bridge Coupling (Canonical SI):**
  - Pulls active shear modulus $G$ (`CIF-MS-000`), shaft diameter $d$, span $L$, steady torque $T_m$, and speed $n_{\text{rpm}}$ from `Δ07 Shafts`.
  - Computes polar moment $J = \frac{\pi d^4}{32}$, torsional twist lag $\alpha = \min\!\left(85^\circ,\; \frac{180}{\pi}\frac{T_m L}{J G}\right)$, and normalized coupling stiffness $K = \operatorname{clamp}\!\left(\frac{J G}{L \cdot 10^5},\; 1.2,\; 8.0\right)$.
  - When `Law 7: Symmetry-Protected Zero Dissipation` (`YBCO_SUPER` at $T \le T_c$) is active in `CIF-MS-000`, pinning damping automatically drops to $\nu = 0.00$.
* **Order Parameters & `LGC-002` Sub-Lattice Bridges:**
  - **Raw Order Parameter:** $r(t) = \left|\frac{1}{N}\sum_{k=1}^N e^{i\theta_k}\right|$
  - **Frustration-Adjusted Coherence ($C_\infty$):** $r_\alpha = \max\!\left(0,\; \frac{2}{N(N-1)}\sum_{i < j} \cos(\theta_j - \theta_i - \alpha)\right)$
  - **$\mathbb{Z}_6$ Modular Symmetry ($C_{\text{mod}}$):** $C_{\text{mod}} = \frac{1}{N}\sum_{i=1}^N \cos^2(3\theta_i)$
  - **Reciprocal Velocity Coherence ($C_R$):** $C_R = \exp(-2.0 \cdot \operatorname{Var}(\dot{\theta}))$
  - **Sub-Lattice Product:** $C_{\text{sub}} = C_\infty \cdot C_{\text{mod}} \cdot C_R$
* **Regime Classification:**
  - `LOCKED EIGENMODE`: $K > K_{\text{crit,eff}}$ and $r_\alpha > 0.75$
  - `PARTIAL / CHIMERA`: $0.45 < r_\alpha \le 0.75$
  - `DRIFTING`: $r_\alpha \le 0.45$ (triggers CUC violation flag)

---

## 3. Four-Factor CUC Coherence & Distortion Scoring

Every evaluated `Δ`-module produces a standardized **Coherence Under Constraint (CUC)** vector:
$$C_{\text{total}} = \operatorname{clamp}\!\left(C_K \cdot C_T \cdot C_\phi \cdot C_{\text{ctr}},\; 0,\; 1\right), \qquad C_{\text{ctr}} = \exp(-\gamma_{\text{ctr}} \cdot \rho_{\text{ctr}})$$
$$E_{\text{distortion}} = -\ln(C_{\text{total}} + 10^{-6})$$

* **$C_K \in [0, 1]$:** Kinematic / structural safety factor coherence.
* **$C_T \in [0, 1]$:** Constitutive materials & provenance trust coherence (coupled to `CIF-MS-000` global survival $C_F$).
* **$C_\phi \in [0, 1]$:** Phase-lock coherence ($r_\alpha$ in `Δ19`, $1.0$ for static/quasi-static nodes).
* **$C_{\text{ctr}} \in [0, 1]$:** Contradiction / constraint-violation density attenuation ($\gamma_{\text{ctr}} = 2.0$).

---

## 4. Deterministic Provenance & Cross-Platform Audit Contract (`fource-audit-1.0`)

1. **Canonical Normalization:** All numeric floats are rounded to **6 decimal places** (`round(x, 6)`), dictionary keys are sorted lexicographically, and JSON is serialized without whitespace before hashing.
2. **64-Character SHA-256 Digests:** Both Python (`hashlib.sha256`) and Browser JS (`crypto.subtle.digest('SHA-256', ...)`) emit full **64-character lowercase hexadecimal SHA-256** hashes (`ms_hash`, per-node `state_hash`, and top-level `audit_root_hash`).
3. **Upstream Hash Chaining:** Every `Δ`-node records `upstream_hashes: [ms_hash]` so any modification to material state, temperature, or manufacturing route cryptographically invalidates downstream mechanical verdicts.
4. **Master Orchestrator Protocols (`docs/index.html`):**
   - **Chain (`MS -> Δ01 -> Δ07 -> Δ19`):** Propagates unit-converted `Sy`, `Sut`, `E`, `G`, and `Se` across all active panels and synchronizes the `Δ19` rotor bridge.
   - **Worst-Case Envelope (`+15% Load / -10% Margin`):** Perturbs load/torque/pressure inputs by $+15\%$ and yield/diameter margins by $-10\%$, re-solves every module, flags vulnerable chapters, and restores nominal values.
   - **Shop-Floor BOM CSV & Lumen Audit Payload:** Exports SHA-256-sealed CSV tables and `fource-audit-1.0` JSON/Markdown envelopes ready for `Lumen` and `Hoshi` canonical vault ingestion.
