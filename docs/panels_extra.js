document.getElementById("panels-root").insertAdjacentHTML("beforeend", `
  <div id="panel-welds" class="panel">
    <div class="card"><h2>Δ17 — Structural Fillet Welds (AWS D1.1)</h2><div class="sub">Throat Shear Stress &amp; Base-Metal Allowable Margin</div><div class="grid-2">
      ${f("wl_f","Applied Shear Load F (N)",25000,500,"calcWelds")}${f("wl_len","Total Weld Length L (mm)",200,5,"calcWelds")}
      ${f("wl_leg","Fillet Leg Size h (mm)",6.0,0.5,"calcWelds")}${f("wl_sut","Filler Ultimate S_ut (MPa)",480,10,"calcWelds")}
    </div></div>
    ${outCard("wl","Verification Output (CH17-MD-017)","Limit: AWS Throat Shear SF ≥ 1.5 | Zero HAZ Softening",["Effective Throat t_e","te"],["Throat Shear τ","tau"],["AWS Allowable 0.30 S_ut","allow"],["Weld Safety Factor","sf"])}
  </div>

  <div id="panel-foundations" class="panel">
    <div class="card"><h2>Δ01–Δ03 — Reliability, Marin Endurance &amp; Ashby Merit</h2><div class="sub">Gaussian Failure Probability p_f, Size Factor k_b &amp; Specific Indices</div><div class="grid-2">
      ${f("fd_beta","Reliability Index β",3.8,0.1,"calcFoundations")}${f("fd_sut","Ultimate Tensile S_ut (MPa)",850,10,"calcFoundations")}
      ${f("fd_d","Section Diameter d (mm)",35,1,"calcFoundations")}${f("fd_rho","Material Density ρ (kg/m³)",7850,50,"calcFoundations")}
      ${f("fd_e","Elastic Modulus E (GPa)",207,1,"calcFoundations")}${f("fd_ka","Surface Factor k_a",0.82,0.02,"calcFoundations")}
    </div></div>
    ${outCard("fd","Verification Output (CH01–03)","Limit: Reliability Index β ≥ 3.5 (p_f ≤ 2.33e-4)",["Failure Probability p_f","pf"],["Endurance Limit S_e","se"],["Stiffness Merit √E/ρ","m1"],["Strength Merit Sut^(2/3)/ρ","m2"])}
  </div>

  <div id="panel-stress" class="panel">
    <div class="card"><h2>Δ05–Δ06 — Principal Stress, Von Mises &amp; Euler Buckling</h2><div class="sub">2D Mohr's Circle, Distortion-Energy Yield &amp; Column Slenderness</div><div class="grid-2">
      ${f("sr_sx","Normal Stress σ_x (MPa)",120,5,"calcStress")}${f("sr_sy","Normal Stress σ_y (MPa)",-40,5,"calcStress")}
      ${f("sr_txy","Shear Stress τ_xy (MPa)",55,5,"calcStress")}${f("sr_pcomp","Axial Compression P (N)",18000,500,"calcStress")}
      ${f("sr_i","Second Moment I (mm⁴)",45000,1000,"calcStress")}${f("sr_le","Effective Column Length L_e (mm)",500,10,"calcStress")}
    </div></div>
    ${outCard("sr","Verification Output (CH05–06)","Limits: Euler Buckling SF ≥ 2.0 | Von Mises σ_vm ≤ S_y",["Max Principal σ_1","s1"],["Von Mises Stress σ_vm","vm"],["Euler Critical Load P_cr","pcr"],["Buckling Safety Factor","sfb"])}
  </div>
  <div id="panel-bearings" class="panel">
    <div class="card"><h2>Δ08–Δ09 — Journal &amp; Rolling Bearings</h2><div class="sub">Sommerfeld Hydrodynamic Number (S) &amp; ISO 281 L₁₀h Rating Life</div><div class="grid-2">
      ${f("br_c","Dynamic Rating C (kN)",35.0,1.0,"calcBearings")}${f("br_fr","Radial Load F_r (kN)",2.2,0.2,"calcBearings")}
      ${f("br_fa","Axial Thrust F_a (kN)",0.8,0.1,"calcBearings")}${f("br_rpm","Shaft Speed (RPM)",1450,50,"calcBearings")}
      ${f("br_d","Journal Dia D (mm)",50,2,"calcBearings")}${f("br_mu","Oil Viscosity μ (mPa·s)",25,2,"calcBearings")}
    </div></div>
    ${outCard("br","Verification Output (CH08–09)","Limits: L₁₀h ≥ 20,000 hrs | Sommerfeld S ≥ 0.05",["Equivalent Load P","peq"],["Rolling Life L₁₀h","l10h"],["Journal Sommerfeld S","som"],["Projected Pressure","pproj"])}
  </div>

  <div id="panel-gears" class="panel">
    <div class="card"><h2>Δ10–Δ12 — Spur/Helical Gears, Belts &amp; Chains</h2><div class="sub">3D Gear Forces (W_t, W_r, W_a), Pitch Velocity &amp; Chordal Ripple</div><div class="grid-2">
      ${f("gr_kw","Transmitted Power (kW)",15.0,1.0,"calcGears")}${f("gr_rpm","Pinion Speed (RPM)",1450,50,"calcGears")}
      ${f("gr_mn","Normal Module m_n (mm)",3.0,0.25,"calcGears")}${f("gr_zp","Pinion Teeth Z_p (≥ 18)",20,1,"calcGears")}
      ${f("gr_psi","Helix Angle ψ (deg, 0=Spur)",18.0,1.0,"calcGears")}${f("gr_zs","Chain Sprocket Teeth",19,1,"calcGears")}
    </div></div>
    ${outCard("gr","Verification Output (CH10–12)","Limits: Pinion Z_p ≥ 18 | Pitch Velocity ≤ 30 m/s",["Tangential Force W_t","wt"],["Radial / Axial W_r, W_a","wra"],["Pitch Line Speed V","vel"],["Chain Chordal Ripple","rip"])}
  </div>

  <div id="panel-actuators" class="panel">
    <div class="card"><h2>Δ13–Δ15 — Brakes, Springs &amp; Power Screws</h2><div class="sub">Uniform-Wear Disc Torque, Wahl Spring Shear &amp; Acme Self-Locking</div><div class="grid-2">
      ${f("ac_ro","Brake Outer Radius R_o (mm)",140,5,"calcActuators")}${f("ac_ri","Brake Inner Radius R_i (mm)",85,5,"calcActuators")}
      ${f("ac_fa","Brake Clamp Force F_a (N)",3500,100,"calcActuators")}${f("ac_sd","Spring Wire Dia d (mm)",4.0,0.2,"calcActuators")}
      ${f("ac_sD","Spring Mean Dia D (mm)",32.0,1.0,"calcActuators")}${f("ac_sf","Spring Max Load F (N)",350,25,"calcActuators")}
      ${f("ac_scw","Screw Load F (N)",12000,500,"calcActuators")}${f("ac_lead","Acme Screw Lead l (mm)",6.0,0.5,"calcActuators")}
    </div></div>
    ${outCard("ac","Verification Output (CH13–15)","Limits: Spring Index 4 ≤ C ≤ 12 | Acme Self-Locking",["Disc Brake Torque","tbrk"],["Wahl Spring Shear τ","tau"],["Spring Index C (K_w)","idx"],["Acme Raise Torque","tscr"])}
  </div>
`);
