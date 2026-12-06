import unittest

from fource_md.deltas.materials_ms import (
    MS_PRESET_DB,
    evaluate_ms_material,
    import_hte_compound_payload,
    rank_ms_candidates,
)


class TestCIFMaterialsScienceKernel(unittest.TestCase):
    def test_all_20_presets_evaluate_cleanly(self):
        self.assertEqual(len(MS_PRESET_DB), 20)
        for key in MS_PRESET_DB:
            state = evaluate_ms_material(key)
            self.assertGreater(state.E_gpa, 0.0)
            self.assertGreater(state.Sy_mpa, 0.0)
            self.assertEqual(len(state.sha256_digest), 64)

    def test_law1_weakest_lens_veto_on_galvanic_corrosion(self):
        clean = evaluate_ms_material("TI_6AL_4V", delta_e_galv=0.0, ashby_mode="SHAFT")
        corroding = evaluate_ms_material("TI_6AL_4V", delta_e_galv=1.5, ashby_mode="SHAFT")
        self.assertGreater(clean.c_global, 0.70)
        self.assertLess(corroding.c_global, 0.25)
        self.assertIn("Law 1: Weakest-Lens Veto Warning", corroding.active_laws)

    def test_law4_brittle_cliff_and_radiation_dbtt_shift(self):
        # 1045 steel at -50°C drops below DBTT (-15°C)
        cold = evaluate_ms_material("1045_STEEL", temp_c=-50.0)
        self.assertIn("Law 4: Brittle Cliff Violation", cold.active_laws)

        # Radiation dpa shifts DBTT upward (+35*sqrt(4) = +70°C -> +55°C)
        irradiated = evaluate_ms_material("1045_STEEL", temp_c=30.0, dpa=4.0)
        self.assertTrue(any("BRITTLE CLIFF" in a for a in irradiated.alerts))

    def test_law5_apophatic_dielectric_isolation(self):
        isolated = evaluate_ms_material("6061_T6", delta_e_galv=1.2, dielectric_isolated=True)
        self.assertEqual(isolated.c_env, 1.0)
        self.assertIn("Law 5: Apophatic Boundary Isolation", isolated.active_laws)

    def test_law6_non_associative_weld_after_qt_haz_softening(self):
        qt_base = evaluate_ms_material("4140_QT", mult=1.85, fab="MACHINED")
        qt_welded = evaluate_ms_material("4140_QT", mult=1.85, fab="WELDED_HAZ")
        self.assertLess(qt_welded.Sy_mpa, qt_base.Sy_mpa)
        self.assertIn("Law 6: Non-Associative Process Penalty", qt_welded.active_laws)

    def test_law7_superconducting_zero_dissipation(self):
        ybco_cold = evaluate_ms_material("YBCO_SUPER", temp_c=-196.0)
        self.assertTrue(ybco_cold.zero_dissipation)
        self.assertIn("Law 7: Symmetry-Protected Zero Dissipation (ν→0)", ybco_cold.active_laws)

    def test_ms14_orthotropic_wood_hankinson_and_mc_gate(self):
        parallel = evaluate_ms_material("DOUG_FIR", grain_deg=0.0, wood_mc=12.0)
        perpendicular = evaluate_ms_material("DOUG_FIR", grain_deg=90.0, wood_mc=24.0)
        self.assertAlmostEqual(parallel.Sy_mpa, 48.0, places=1)
        self.assertLess(perpendicular.Sy_mpa, 5.5)
        self.assertTrue(any("BIOLOGICAL DECAY" in a for a in perpendicular.alerts))

    def test_ms16_auto_select_and_hte_json_import(self):
        ranked = rank_ms_candidates(ashby_mode="SHAFT", temp_c=25.0)
        self.assertGreaterEqual(ranked[0].c_global, ranked[-1].c_global)

        hte_state = import_hte_compound_payload(
            {"formula": "Ti3AlC2", "overlay_state": "ARMOR_SHIELD", "modal_field": {"c_modal": 0.91}}
        )
        self.assertEqual(hte_state.Sy_mpa, 620.0)
        self.assertEqual(hte_state.E_gpa, 215.0)


if __name__ == "__main__":
    unittest.main()
