"""Tests of the Fusion 360 script generator."""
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
        # lista ROLLERS con Zp rodillos de radio Rr, dibujada como la capa
        # PINS del DXF y como el esquema de la interfaz
        self.assertIn("ROLLERS = [", text)
        self.assertEqual(
            text.count(", {:.6f})".format(design.Rr)), design.Zp)
        self.assertIn("for x, y, r in ROLLERS", text)

    def test_part_scripts(self):
        d = cycloid.solve_single(25.0, 120.0)
        ring = fusion_export.generate_fusion_script(d, part="ring")
        compile(ring, "ring.py", "exec")
        self.assertEqual(ring.count("addByCenterRadius"),
                         2 + d.Zp)   # 2 circulos + Zp pines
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


if __name__ == "__main__":
    unittest.main()
