import unittest

from fource_md.cad_bridge import (
    evaluate_cad_part,
    infer_metric_fastener,
    verify_cad_plate,
)
from fource_md.deltas.materials_ms import resolve_ms_preset_key


PART_P13_SPEC = {
    "part_id": "P13",
    "part_file": "13_pinhole_caustic_target.stl",
    "shape": "plate",
    "width_mm": 96,
    "depth_mm": 96,
    "height_mm": 4,
    "center_bore_mm": 1.85,
    "pocket_square_mm": 0,
    "holes": [
        {"x": -36, "y": -36, "dia_mm": 6.6},
        {"x": 36, "y": -36, "dia_mm": 6.6},
        {"x": 36, "y": 36, "dia_mm": 6.6},
        {"x": -36, "y": 36, "dia_mm": 6.6},
    ],
    "material": "6061-T6 Aluminum",
}


class TestCADBridgeAppendix(unittest.TestCase):
    def test_material_alias_resolution(self):
        self.assertEqual(resolve_ms_preset_key("6061-T6 Aluminum"), "6061_T6")
        self.assertEqual(resolve_ms_preset_key("AISI 1045 Carbon Steel"), "1045_STEEL")

    def test_metric_fastener_inference(self):
        self.assertEqual(infer_metric_fastener(6.6), "M6")
        self.assertEqual(infer_metric_fastener(4.5), "M4")

    def test_part_p13_6061_t6_plate_verification(self):
        frag = evaluate_cad_part(PART_P13_SPEC, delta_T_K=15.0)
        self.assertEqual(frag.delta_id, "CAD-PLATE")
        self.assertEqual(frag.violations, [])
        self.assertAlmostEqual(frag.outputs["E_GPa"], 68.9, places=1)
        self.assertAlmostEqual(frag.outputs["Sy_MPa"], 276.0, places=1)
        self.assertAlmostEqual(frag.outputs["min_wall_mm"], 8.70, places=2)
        self.assertAlmostEqual(frag.outputs["center_wall_mm"], 47.08, places=2)
        self.assertAlmostEqual(frag.outputs["mass_g"], 98.03, places=1)
        self.assertEqual(frag.outputs["fasteners"], ["M6"])
        self.assertGreater(frag.outputs["SF_yield"], 3.5)

    def test_thin_wall_violation_flagged(self):
        bad_plate = {
            **PART_P13_SPEC,
            "part_id": "P13-BAD",
            "holes": [{"x": -44.0, "y": -44.0, "dia_mm": 6.6}],
        }
        frag = verify_cad_plate(bad_plate)
        self.assertTrue(len(frag.violations) > 0)
        self.assertLess(frag.C_K, 0.5)


if __name__ == "__main__":
    unittest.main()
