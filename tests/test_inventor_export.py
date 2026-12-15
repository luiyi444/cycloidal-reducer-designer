"""Tests of the Inventor iLogic/VBA snippet generator."""
import unittest

import cycloid
import inventor_export
import parts


class TestInventorSnippet(unittest.TestCase):
    def test_generated_snippet(self):
        design = cycloid.solve_single(25.0, 120.0)
        text = inventor_export.generate_inventor_snippet(design)
        self.assertIn("CreatePoint2d", text)
        self.assertIn("AddByTwoPoints", text)
        self.assertIn("AddByCenterRadius", text)
        x0, y0 = design.profile[0]
        self.assertIn(f"{x0:.6f}", text)
        self.assertLess(text.count("Sub "), text.count("End Sub"))
        self.assertNotIn("Set ", text)   # iLogic is VB.NET: no Set statements

    def test_snippet_draws_fixed_ring_rollers(self):
        design = cycloid.solve_single(25.0, 120.0)
        text = inventor_export.generate_inventor_snippet(design)
        # Zp rodillos de radio Rr sobre el circulo de paso, como la capa
        # PINS del DXF y como el esquema de la interfaz
        self.assertEqual(
            text.count("), {:.6f})".format(design.Rr)), design.Zp)
        first = "tg.CreatePoint2d({:.6f}, 0.000000), {:.6f})".format(
            design.R, design.Rr)
        self.assertIn(first, text)   # primer rodillo en (R, 0)

    def test_part_snippets(self):
        d = cycloid.solve_single(25.0, 120.0)
        ring = inventor_export.generate_inventor_snippet(d, part="ring")
        self.assertIn("CreatePoint2d", ring)
        self.assertNotIn("AddByTwoPoints", ring)   # piezas: solo circulos
        shaft = inventor_export.generate_inventor_snippet(d, part="shaft",
                                                          T_in=10.0)
        self.assertIn("CreatePoint2d", shaft)
        self.assertIn("AddByCenterRadius", shaft)
        self.assertNotIn("AddByTwoPoints", shaft)
        self.assertIn("Coupling", shaft)   # tabla de acople como comentarios
        # disco sin part= == disco con part="disc" (byte-idéntico)
        self.assertEqual(inventor_export.generate_inventor_snippet(d),
                         inventor_export.generate_inventor_snippet(d, part="disc"))
        # el eje sin par: ValueError, nunca una pieza falsa
        with self.assertRaises(ValueError):
            inventor_export.generate_inventor_snippet(d, part="shaft")
        # RV inviable (front None): sin etapa excentrica, sin eje
        import rv
        bad = rv.solve_rv(2000.0, 120.0)
        with self.assertRaises(ValueError):
            inventor_export.generate_inventor_snippet(bad, part="shaft",
                                                      T_in=50.0)

    def test_disc_snippet_draws_bearing_bore(self):
        d = cycloid.solve_single(25.0, 120.0)
        text = inventor_export.generate_inventor_snippet(d)
        bore = "tg.CreatePoint2d(0.000000, 0.000000), {:.6f})".format(d.hole_r)
        self.assertIn(bore, text)

    def test_pin_plate_snippet(self):
        d = cycloid.solve_single(25.0, 120.0)
        text = inventor_export.generate_inventor_snippet(d, part="pinplate")
        self.assertNotIn("AddByTwoPoints", text)
        self.assertIn("Coupling", text)
        self.assertEqual(text.count("AddByCenterRadius"), 2 + d.Zp)


if __name__ == "__main__":
    unittest.main()
