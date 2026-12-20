"""Tests of the Inventor iLogic/VBA snippet generator."""
import math
import unittest

import cycloid
import inventor_export
import parts


class TestInventorSnippet(unittest.TestCase):
    def test_generated_snippet(self):
        design = cycloid.solve_single(25.0, 120.0)
        text = inventor_export.generate_inventor_snippet(design)
        self.assertIn("CreatePoint2d", text)
        # one Zc-th sector as a fitted spline (with fallback to the old
        # API), never a segment chain and never the whole 3000-point
        # outline: Inventor refuses to extrude that
        self.assertIn("SketchSplines.Add(fitPts)", text)
        self.assertIn("SketchSplinesFitted.Add(fitPts)", text)
        self.assertNotIn("AddByTwoPoints", text)
        self.assertEqual(text.count("fitPts.Add"), 121)
        self.assertIn("circular-pattern", text.lower())
        self.assertIn("Zc = {}".format(design.Zc), text)
        self.assertIn("AddByCenterRadius", text)
        x0, y0 = design.profile[0]
        self.assertIn(f"{x0:.6f}", text)
        self.assertLess(text.count("Sub "), text.count("End Sub"))
        self.assertNotIn("Set ", text)   # iLogic is VB.NET: no Set statements

    def test_snippet_keeps_ring_out_of_the_disc(self):
        design = cycloid.solve_single(25.0, 120.0)
        text = inventor_export.generate_inventor_snippet(design)
        # el disco es su propia pieza: sin rodillos ni circulo de paso -
        # eso vive en el export de la corona (RING / RINGPINS / ROLLERS)
        self.assertNotIn("{:.6f} * MM)".format(design.Rr), text)
        ring = inventor_export.generate_inventor_snippet(design, part="ring")
        self.assertEqual(ring.count("AddByCenterRadius"), 2 + 2 * design.Zp)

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
            d.bore_r)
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
        # the bore circle carries its radius through the MM conversion
        self.assertIn("{:.6f} * MM)".format(d.bore_r), text)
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

    def test_ring_inventor_includes_rollers(self):
        design = cycloid.solve_single(25.0, 120.0)
        snippet = inventor_export.generate_inventor_snippet(design, part="ring")
        # Should have: 2 RING circles + Zp RINGPINS + Zp ROLLERS = 2 + 2*Zp circles
        calls = [ln for ln in snippet.split("\n") if "AddByCenterRadius" in ln]
        self.assertEqual(len(calls), 2 + 2 * design.Zp)
        # Radii sequence: 2 ring, then Zp * (pin_r, roller_r)
        # Roller radii are in calls at positions: 2+1, 2+3, 2+5... (0-indexed)
        roller_calls = calls[3::2]
        self.assertEqual(len(roller_calls), design.Zp)
        for call in roller_calls:
            self.assertIn(f"{design.Rr:.6f}", call)

    def test_ring_outer_circle_follows_scale(self):
        design = cycloid.solve_single(25.0, 120.0, scale=0.5)
        snippet = inventor_export.generate_inventor_snippet(design,
                                                            part="ring")
        calls = [ln for ln in snippet.split("\n") if "AddByCenterRadius" in ln]
        self.assertIn("{:.6f}".format(design.R + design.Rr), calls[0])
        self.assertIn("30.000000", calls[1])   # Ø60 ring outside, en mm

    def test_disc_2_and_dual_shaft_with_hole_inventor(self):
        design = cycloid.solve_single(25.0, 120.0)
        s1 = inventor_export.generate_inventor_snippet(design, part="disc_1")
        s2 = inventor_export.generate_inventor_snippet(design, part="disc_2")
        self.assertNotEqual(s1, s2)
        ang = math.pi / design.Zc
        self.assertIn("CreatePoint2d({:.6f} * MM, {:.6f} * MM)".format(
            design.Rd * math.cos(ang), design.Rd * math.sin(ang)), s2)

        shaft_s = inventor_export.generate_inventor_snippet(
            design, part="shaft", T_in=10.0, n_discs=2, d_shaft_hole=5.0)
        self.assertIn("CreatePoint2d(-{:.6f} * MM, 0.000000 * MM)".format(
            design.e), shaft_s)
        self.assertIn("CreatePoint2d({:.6f} * MM, 0.000000 * MM)".format(
            design.e), shaft_s)
        self.assertIn("CreatePoint2d(0.000000 * MM, 0.000000 * MM), 2.500000 * MM",
                      shaft_s)


if __name__ == "__main__":
    unittest.main()