"""Tests of the Fusion 360 script generator."""
import math
import unittest

import cycloid
import fusion_export
import parts


class TestFusionScript(unittest.TestCase):
    def test_generated_script_is_valid_python_and_complete(self):
        design = cycloid.solve_single(25.0, 120.0)
        text = fusion_export.generate_fusion_script(design)
        compile(text, "generated_fusion.py", "exec")     # sintaxis válida
        self.assertIn("sketchFittedSplines", text)
        self.assertIn("def run(context):", text)
        x0, y0 = design.profile[0]
        self.assertIn(f"{x0:.6f}", text)
        self.assertIn(f"{y0:.6f}", text)

    def test_script_draws_fixed_ring_rollers(self):
        design = cycloid.solve_single(25.0, 120.0)
        text = fusion_export.generate_fusion_script(design)
        compile(text, "generated_fusion.py", "exec")     # sigue siendo valido
        # el disco es su propia pieza: nada del anillo fijo viaja en su
        # script - los rodillos viven en el export de la corona
        self.assertNotIn("ROLLERS", text)
        self.assertNotIn("PITCH_R", text)
        self.assertNotIn("ENVELOPE_R", text)
        ring = fusion_export.generate_fusion_script(design, part="ring")
        self.assertIn("Coupling", ring)   # los rodillos, en la pieza anillo

    def test_part_scripts(self):
        d = cycloid.solve_single(25.0, 120.0)
        ring = fusion_export.generate_fusion_script(d, part="ring")
        compile(ring, "ring.py", "exec")
        self.assertEqual(ring.count("addByCenterRadius"),
                         2 + 2 * d.Zp)   # 2 ring + Zp pins + Zp rollers
        # la tabla de acople viaja como comentarios en cada export de pieza
        self.assertIn("Coupling", ring)
        # disco sin part= == disco con part="disc" (byte-idéntico)
        self.assertEqual(fusion_export.generate_fusion_script(d),
                         fusion_export.generate_fusion_script(d, part="disc"))
        # el eje sin par: ValueError, nunca una pieza falsa
        with self.assertRaises(ValueError):
            fusion_export.generate_fusion_script(d, part="shaft")
        # bore_fit falla -> el eje no se exporta
        d2 = cycloid.solve_single(25.0, 120.0, r_pin=2.0)
        with self.assertRaises(ValueError):
            fusion_export.generate_fusion_script(d2, part="shaft", T_in=400.0)

    def test_disc_script_draws_bearing_bore(self):
        d = cycloid.solve_single(25.0, 120.0)
        text = fusion_export.generate_fusion_script(d)
        compile(text, "disc.py", "exec")
        self.assertIn("BORE_R", text)

    def test_pin_plate_script(self):
        d = cycloid.solve_single(25.0, 120.0)
        text = fusion_export.generate_fusion_script(d, part="pinplate")
        compile(text, "pinplate.py", "exec")
        self.assertEqual(text.count("addByCenterRadius"), 2 + d.Zp)
        self.assertIn("Coupling", text)

    def test_disc_script_converts_mm_to_fusion_cm(self):
        # Fusion's API measures in centimeters: the script must convert
        # the millimeter literals at draw time, or every sketch comes
        # out ten times too big (regression: journal dia 118.1 instead
        # of 11.81).
        d = cycloid.solve_single(25.0, 120.0)
        text = fusion_export.generate_fusion_script(d)
        compile(text, "disc.py", "exec")
        self.assertIn("MM = 0.1", text)
        self.assertIn("x * MM, y * MM", text)          # profile points
        self.assertIn("OUTPUT_R * MM", text)           # construction circles
        self.assertIn("r * MM", text)                  # hole/roller loops
        self.assertNotIn("create(x, y, 0.0)", text)    # old raw-mm call

    def test_part_script_converts_mm_to_fusion_cm(self):
        d = cycloid.solve_single(25.0, 120.0)
        shaft = parts.build_parts(d, 10.0)["shaft"]
        text = fusion_export.generate_fusion_script(
            d, part="shaft", T_in=10.0)
        compile(text, "shaft.py", "exec")
        self.assertIn("MM = 0.1", text)
        # journal circle: center offset and radius in cm at draw time
        self.assertIn("{:.6f} * MM".format(shaft["offset"]), text)
        self.assertIn("{:.6f} * MM".format(shaft["d_ecc"] / 2.0), text)
        self.assertIn("{:.6f} * MM".format(shaft["d_in"] / 2.0), text)

    def test_ring_fusion_includes_rollers(self):
        design = cycloid.solve_single(25.0, 120.0)
        script = fusion_export.generate_fusion_script(design, part="ring")
        compile(script, "ring_rollers.py", "exec")
        # Should have: 2 RING circles + Zp RINGPINS + Zp ROLLERS = 2 + 2*Zp circles
        add_calls = [ln for ln in script.split("\n") if "addByCenterRadius" in ln]
        self.assertEqual(len(add_calls), 2 + 2 * design.Zp)
        # Verify roller radius appears in the CIRCLES array
        self.assertIn("CIRCLES = [", script)
        # Check that all Zp roller circles have radius Rr
        circles_section = script.split("CIRCLES = [")[1].split("]")[0]
        import re
        radii = re.findall(r'\([^,]+,\s*[^,]+,\s*([\d.]+)\)', circles_section)
        radii = [float(r) for r in radii]
        # Radii sequence: 2 ring, then Zp * (pin_r, roller_r)
        # So roller radii are at positions: 2 + 1, 2 + 3, 2 + 5, ... (0-indexed)
        roller_radii = radii[3::2]  # skip 2 ring + first pin, then every other
        self.assertEqual(len(roller_radii), design.Zp)
        for r in roller_radii:
            self.assertAlmostEqual(r, design.Rr, places=4)

    def test_ring_outer_circle_follows_scale(self):
        design = cycloid.solve_single(25.0, 120.0, scale=0.5)
        script = fusion_export.generate_fusion_script(design, part="ring")
        compile(script, "ring_scaled.py", "exec")
        circles_section = script.split("CIRCLES = [")[1].split("]")[0]
        import re
        radii = [float(r) for r in
                 re.findall(r'\([^,]+,\s*[^,]+,\s*([\d.]+)\)',
                            circles_section)]
        self.assertAlmostEqual(radii[0], design.R + design.Rr, places=4)
        self.assertAlmostEqual(radii[1], 30.0, places=4)  # Ø60 ring outside

    def test_disc_2_and_dual_shaft_with_hole_fusion(self):
        design = cycloid.solve_single(25.0, 120.0)
        s1 = fusion_export.generate_fusion_script(design, part="disc_1")
        s2 = fusion_export.generate_fusion_script(design, part="disc_2")
        compile(s1, "d1.py", "exec")
        compile(s2, "d2.py", "exec")
        self.assertNotEqual(s1, s2)
        ang = math.pi / design.Zc
        self.assertIn("({:.6f}, {:.6f}".format(
            design.Rd * math.cos(ang), design.Rd * math.sin(ang)), s2)

        shaft_s = fusion_export.generate_fusion_script(
            design, part="shaft", T_in=10.0, n_discs=2, d_shaft_hole=5.0)
        compile(shaft_s, "shaft2.py", "exec")
        self.assertIn("(-{:.6f}, 0.000000".format(design.e), shaft_s)
        self.assertIn("({:.6f}, 0.000000".format(design.e), shaft_s)
        self.assertIn("(0.000000, 0.000000, 2.500000)", shaft_s)


if __name__ == "__main__":
    unittest.main()