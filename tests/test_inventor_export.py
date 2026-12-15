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
            text.count("), {:.6f} * MM)".format(design.Rr)), design.Zp)
        first = "tg.CreatePoint2d({:.6f} * MM, 0.000000 * MM), {:.6f} * MM)".format(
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
        bore = "tg.CreatePoint2d(0.000000 * MM, 0.000000 * MM), {:.6f} * MM)".format(
            d.hole_r)
        self.assertIn(bore, text)

    def test_pin_plate_snippet(self):
        d = cycloid.solve_single(25.0, 120.0)
        text = inventor_export.generate_inventor_snippet(d, part="pinplate")
        self.assertNotIn("AddByTwoPoints", text)
        self.assertIn("Coupling", text)
        self.assertEqual(text.count("AddByCenterRadius"), 2 + d.Zp)

    def test_disc_snippet_converts_mm_to_inventor_cm(self):
        # Inventor's internal length unit is the centimeter: the snippet
        # must convert the millimeter literals at draw time, or every
        # sketch comes out ten times too big (regression: journal dia
        # 118.1 instead of 11.81).
        d = cycloid.solve_single(25.0, 120.0)
        text = inventor_export.generate_inventor_snippet(d)
        self.assertIn("Dim MM As Double = 0.1", text)
        x0, y0 = d.profile[0]
        self.assertIn(
            "CreatePoint2d({:.6f} * MM, {:.6f} * MM)".format(x0, y0), text)
        self.assertIn("{:.6f} * MM)".format(d.R), text)   # pitch radius
        # no raw-mm draw call survives
        self.assertNotIn(
            "CreatePoint2d({:.6f}, {:.6f})".format(x0, y0), text)

    def test_part_snippet_converts_mm_to_inventor_cm(self):
        d = cycloid.solve_single(25.0, 120.0)
        shaft = parts.build_parts(d, 10.0)["shaft"]
        text = inventor_export.generate_inventor_snippet(
            d, part="shaft", T_in=10.0)
        self.assertIn("Dim MM As Double = 0.1", text)
        self.assertIn("{:.6f} * MM".format(shaft["offset"]), text)
        self.assertIn("{:.6f} * MM".format(shaft["d_ecc"] / 2.0), text)


if __name__ == "__main__":
    unittest.main()
