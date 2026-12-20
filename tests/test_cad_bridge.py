import unittest

from fource_md.cad_bridge import (
    evaluate_cad_batch,
    evaluate_cad_part,
    infer_metric_fastener,
    verify_cad_plate,
)
from fource_md.deltas.materials_ms import resolve_ms_preset_key

PART_P13_PLATE = {
    "part_id": "P13",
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

PART_P03_CYLINDER = {
    "part_id": "P03",
    "shape": "cylinder",
    "width_mm": 104,
    "depth_mm": 104,
    "height_mm": 72,
    "center_bore_mm": 47,
    "pocket_square_mm": 0,
    "holes": [
        {"x": 43, "y": 0, "dia_mm": 6.6},
        {"x": 21.5, "y": 37.24, "dia_mm": 6.6},
        {"x": -21.5, "y": 37.24, "dia_mm": 6.6},
        {"x": -43, "y": 0, "dia_mm": 6.6},
        {"x": -21.5, "y": -37.24, "dia_mm": 6.6},
        {"x": 21.5, "y": -37.24, "dia_mm": 6.6},
    ],
    "material": "6061-T6 Aluminum",
}

PART_P09_CRADLE = {
    "part_id": "P09",
    "shape": "cradle",
    "width_mm": 160,
    "depth_mm": 65,
    "height_mm": 48,
    "center_bore_mm": 0,
    "pocket_square_mm": 40,
    "holes": [
        {"x": -68, "y": -20.5, "dia_mm": 6.6},
        {"x": 68, "y": -20.5, "dia_mm": 6.6},
        {"x": 68, "y": 20.5, "dia_mm": 6.6},
        {"x": -68, "y": 20.5, "dia_mm": 6.6},
    ],
    "material": "6061-T6 Aluminum",
}

PART_P06_THIN_RING = {
    "part_id": "P06",
    "shape": "cylinder",
    "width_mm": 136,
    "depth_mm": 136,
    "height_mm": 40,
    "center_bore_mm": 112,
    "pocket_square_mm": 0,
    "holes": [{"x": 64.0, "y": 0.0, "dia_mm": 6.6}],
    "material": "6061-T6 Aluminum",
}

PART_P10_BREACH_CRADLE = {
    "part_id": "P10",
    "shape": "cradle",
    "width_mm": 320,
    "depth_mm": 260,
    "height_mm": 180,
    "center_bore_mm": 0,
    "pocket_square_mm": 250,
    "holes": [{"x": 0.0, "y": -126.0, "dia_mm": 6.6}],
    "material": "6061-T6 Aluminum",
}


class TestCADBridgeAppendix(unittest.TestCase):
    def test_material_and_fastener_inference(self):
        self.assertEqual(resolve_ms_preset_key("6061-T6 Aluminum"), "6061_T6")
        self.assertEqual(resolve_ms_preset_key("AISI 1045 Carbon Steel"), "1045_STEEL")
        self.assertEqual(infer_metric_fastener(6.6), "M6")
        self.assertEqual(infer_metric_fastener(4.5), "M4")
        self.assertEqual(infer_metric_fastener(4.2), "M5-TAP")

    def test_plate_cylinder_and_cradle_passing_parts(self):
        p13 = evaluate_cad_part(PART_P13_PLATE)
        self.assertEqual(p13.delta_id, "CAD-PLATE")
        self.assertEqual(p13.violations, [])
        self.assertAlmostEqual(p13.outputs["min_wall_mm"], 8.70, places=2)
        self.assertAlmostEqual(p13.outputs["mass_g"], 98.03, places=1)
        self.assertEqual(p13.outputs["fasteners"], ["M6"])

        p13_compat = verify_cad_plate(PART_P13_PLATE)
        self.assertEqual(p13_compat.violations, [])

        p03 = evaluate_cad_part(PART_P03_CYLINDER)
        self.assertEqual(p03.delta_id, "CAD-CYLINDER")
        self.assertEqual(p03.violations, [])
        self.assertAlmostEqual(p03.outputs["min_wall_mm"], 5.70, places=2)

        p09 = evaluate_cad_part(PART_P09_CRADLE)
        self.assertEqual(p09.delta_id, "CAD-CRADLE")
        self.assertEqual(p09.violations, [])
        self.assertAlmostEqual(p09.outputs["min_wall_mm"], 8.70, places=2)

    def test_thin_wall_and_pocket_breach_detection(self):
        batch = evaluate_cad_batch([PART_P06_THIN_RING, PART_P10_BREACH_CRADLE])
        flagged_ids = [item["part_id"] for item in batch["flagged_parts"]]
        self.assertEqual(batch["part_count"], 2)
        self.assertEqual(
            batch["passed_count"],
            0,
            f"Expected 0 passing parts, got flagged={batch['flagged_parts']}",
        )
        self.assertEqual(flagged_ids, ["P06", "P10"])


if __name__ == "__main__":
    unittest.main()
