"""Tests of the DXF R12 export and its minimal reader."""
import math
import os
import tempfile
import unittest

import cycloid
import dxf
import parts


class TestDxf(unittest.TestCase):
    def test_round_trip(self):
        design = cycloid.solve_single(25.0, 120.0)
        path = os.path.join(tempfile.mkdtemp(), "profile.dxf")
        dxf.write_dxf(path, design)
        data = dxf.read_dxf(path)
        self.assertIn("PROFILE", data["layers"])
        poly = data["polylines"]["PROFILE"]
        self.assertEqual(len(poly), len(cycloid.export_profile(design)))
        self.assertAlmostEqual(poly[0][0], design.profile[0][0], places=4)
        self.assertAlmostEqual(poly[0][1], design.profile[0][1], places=4)
        circles = dict((l, r) for l, _x, _y, r in data["circles"])
        self.assertAlmostEqual(circles["BORE"], design.bore_r, places=4)
        # OUTPUT holds the pitch circle plus the Z_out holes
        output = [r for l, _x, _y, r in data["circles"] if l == "OUTPUT"]
        self.assertAlmostEqual(max(output), design.Rd, places=4)
        self.assertAlmostEqual(min(output), design.hole_r, places=4)

    def test_disc_is_its_own_piece(self):
        # the disc file carries no ring-gear construction: the profile,
        # its bore and the output holes only - rollers and pitch belong
        # to the ring part export
        design = cycloid.solve_single(25.0, 120.0)
        path = os.path.join(tempfile.mkdtemp(), "disc.dxf")
        dxf.write_dxf(path, design)
        data = dxf.read_dxf(path)
        self.assertEqual(set(data["polylines"]), {"PROFILE"})
        layers = {l for l, *_ in data["circles"]}
        self.assertEqual(layers, {"BORE", "OUTPUT"})

    def test_profile_resolution_is_cad_smooth(self):
        # 120 points per lobe: the longest chord stays far below what a
        # CAD viewport can resolve as a facet
        design = cycloid.solve_single(25.0, 120.0)
        path = os.path.join(tempfile.mkdtemp(), "smooth.dxf")
        dxf.write_dxf(path, design)
        poly = dxf.read_dxf(path)["polylines"]["PROFILE"]
        chords = [math.hypot(poly[k + 1][0] - poly[k][0],
                             poly[k + 1][1] - poly[k][1])
                  for k in range(len(poly) - 1)]
        self.assertEqual(len(poly), 120 * design.Zp)
        self.assertLess(max(chords), 1.2)   # genuine valley corners only

    def test_header_and_closure(self):
        design = cycloid.solve_single(25.0, 120.0)
        path = os.path.join(tempfile.mkdtemp(), "p2.dxf")
        dxf.write_dxf(path, design)
        text = open(path, encoding="ascii").read()
        self.assertIn("AC1009", text)
        self.assertIn("$INSUNITS", text)

    def test_disc_bore_circle(self):
        design = cycloid.solve_single(25.0, 120.0)
        path = os.path.join(tempfile.mkdtemp(), "bore.dxf")
        dxf.write_dxf(path, design)
        data = dxf.read_dxf(path)
        bores = [r for l, _x, _y, r in data["circles"] if l == "BORE"]
        self.assertEqual(len(bores), 1)
        self.assertAlmostEqual(bores[0], design.bore_r, places=4)


class TestPartDxf(unittest.TestCase):
    def setUp(self):
        self.d = cycloid.solve_single(25.0, 120.0)
        self.tmp = tempfile.mkdtemp()

    def test_part_layers(self):
        d = self.d
        p = parts.build_parts(d, 50.0)
        for part, layer in (("ring", "RING"), ("carrier", "CARRIERPINS")):
            path = os.path.join(self.tmp, "p_%s.dxf" % part)
            dxf.write_dxf(path, d, part=part)
            text = open(path, encoding="ascii").read()
            self.assertIn(layer, text)
        # el eje: circulos de fuste y muñon con sus diametros exactos
        # (T=10 pasa los tres checks de acople con el diseño de referencia)
        path = os.path.join(self.tmp, "p_shaft.dxf")
        dxf.write_dxf(path, d, part="shaft", T_in=10.0)
        text = open(path, encoding="ascii").read()
        s10 = parts.shaft_sizes(d, 10.0)
        self.assertIn("{:.6f}".format(s10["d_in"] / 2.0), text)
        self.assertIn("{:.6f}".format(s10["d_ecc"] / 2.0), text)
        # el eje sin par: ValueError, nunca una pieza falsa
        with self.assertRaises(ValueError):
            dxf.write_dxf(os.path.join(self.tmp, "bad.dxf"), d, part="shaft")
        # disco: byte-idéntico al comportamiento actual (sin part=)
        old = os.path.join(self.tmp, "old.dxf")
        new = os.path.join(self.tmp, "new.dxf")
        dxf.write_dxf(old, d)
        dxf.write_dxf(new, d, part="disc")
        self.assertEqual(open(old, encoding="ascii").read(),
                         open(new, encoding="ascii").read())
        # la tabla de acople viaja como comentarios 999 en cada pieza
        carrier = os.path.join(self.tmp, "p_carrier.dxf")
        dxf.write_dxf(carrier, d, part="carrier")
        self.assertIn("Coupling", open(carrier, encoding="ascii").read())

    def test_shaft_export_refuses_invalid_designs(self):
        import rv
        # RV inviable (front None): sin etapa excentrica, sin eje
        bad = rv.solve_rv(2000.0, 120.0)
        with self.assertRaises(ValueError):
            dxf.write_dxf(os.path.join(self.tmp, "x.dxf"), bad,
                          part="shaft", T_in=50.0)
        # bore_fit falla (r_pin=2 -> taladro 8.8; el eje crece a 37.1):
        # nunca se exporta un eje que no entra
        d2 = cycloid.solve_single(25.0, 120.0, r_pin=2.0)
        with self.assertRaises(ValueError):
            dxf.write_dxf(os.path.join(self.tmp, "y.dxf"), d2,
                          part="shaft", T_in=400.0)

    def test_ring_geometry_round_trip(self):
        p = parts.build_parts(self.d, 50.0)
        path = os.path.join(self.tmp, "ring.dxf")
        dxf.write_dxf(path, self.d, part="ring")
        data = dxf.read_dxf(path)
        ring_circles = [r for l, _x, _y, r in data["circles"] if l == "RING"]
        self.assertAlmostEqual(p["ring"]["inner_r"], min(ring_circles), places=4)
        self.assertAlmostEqual(p["ring"]["outer_r"], max(ring_circles), places=4)
        pins = [c for c in data["circles"] if c[0] == "RINGPINS"]
        self.assertEqual(len(pins), self.d.Zp)

    def test_ring_geometry_follows_scale(self):
        scaled = cycloid.solve_single(25.0, 120.0, scale=0.5)
        path = os.path.join(self.tmp, "ring_scaled.dxf")
        dxf.write_dxf(path, scaled, part="ring")
        data = dxf.read_dxf(path)
        ring_circles = [r for l, _x, _y, r in data["circles"] if l == "RING"]
        self.assertAlmostEqual(min(ring_circles),
                               scaled.R + scaled.Rr, places=4)
        self.assertAlmostEqual(max(ring_circles), 30.0, places=4)

    def test_pin_plate_export(self):
        pp = parts.build_parts(self.d, None)["pin_plate"]
        path = os.path.join(self.tmp, "pinplate.dxf")
        dxf.write_dxf(path, self.d, part="pinplate")
        data = dxf.read_dxf(path)
        self.assertIn("PINPLATE", data["layers"])
        pins = [c for c in data["circles"] if c[0] == "PINPLATEPINS"]
        self.assertEqual(len(pins), self.d.Zp)
        plate = [r for l, _x, _y, r in data["circles"] if l == "PINPLATE"]
        self.assertAlmostEqual(max(plate), pp["plate_r"], places=4)
        self.assertAlmostEqual(min(plate), pp["bore_r"], places=4)

    def test_ring_dxf_includes_rollers_layer(self):
        path = os.path.join(self.tmp, "ring_rollers.dxf")
        dxf.write_dxf(path, self.d, part="ring")
        data = dxf.read_dxf(path)
        self.assertIn("ROLLERS", data["layers"])
        roller_circles = [(x, y, r) for l, x, y, r in data["circles"] if l == "ROLLERS"]
        self.assertEqual(len(roller_circles), self.d.Zp)
        for x, y, r in roller_circles:
            self.assertAlmostEqual(r, self.d.Rr, places=4)
            self.assertAlmostEqual(math.hypot(x, y), self.d.R, places=4)
        self.assertIn("RING", data["layers"])
        self.assertIn("RINGPINS", data["layers"])
        ring_circles = [r for l, _x, _y, r in data["circles"] if l == "RING"]
        self.assertEqual(len(ring_circles), 2)
        pin_circles = [c for c in data["circles"] if c[0] == "RINGPINS"]
        self.assertEqual(len(pin_circles), self.d.Zp)

    def test_disc_2_dxf_rotates_output_holes(self):
        p1 = os.path.join(self.tmp, "disco_1.dxf")
        p2 = os.path.join(self.tmp, "disco_2.dxf")
        dxf.write_dxf(p1, self.d, part="disc_1")
        dxf.write_dxf(p2, self.d, part="disc_2")
        r1 = dxf.read_dxf(p1)
        r2 = dxf.read_dxf(p2)
        h1 = [(x, y) for layer, x, y, r in r1["circles"]
              if layer == "OUTPUT" and abs(r - self.d.hole_r) < 1e-6]
        h2 = [(x, y) for layer, x, y, r in r2["circles"]
              if layer == "OUTPUT" and abs(r - self.d.hole_r) < 1e-6]
        self.assertEqual(len(h1), self.d.Z_out)
        self.assertEqual(len(h2), self.d.Z_out)
        a1 = math.atan2(h1[0][1], h1[0][0])
        a2 = math.atan2(h2[0][1], h2[0][0])
        self.assertAlmostEqual(math.degrees(a2 - a1), 180.0 / self.d.Zc, places=4)

    def test_shaft_dxf_dual_disc_and_input_hole(self):
        p = os.path.join(self.tmp, "shaft.dxf")
        dxf.write_dxf(p, self.d, part="shaft", T_in=10.0, n_discs=2,
                      d_shaft_hole=5.0)
        r = dxf.read_dxf(p)
        journals = [(x, y, rad) for layer, x, y, rad in r["circles"]
                    if layer == "JOURNAL"]
        self.assertEqual(len(journals), 2)
        xs = sorted(x for x, _y, _r in journals)
        self.assertAlmostEqual(xs[0], -self.d.e, places=5)
        self.assertAlmostEqual(xs[1], self.d.e, places=5)
        shaft_circles = [(x, y, rad) for layer, x, y, rad in r["circles"]
                         if layer == "SHAFT"]
        self.assertTrue(any(abs(rad - 2.5) < 1e-5 for _x, _y, rad in shaft_circles))


if __name__ == "__main__":
    unittest.main()