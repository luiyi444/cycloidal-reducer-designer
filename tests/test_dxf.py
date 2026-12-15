"""Tests of the DXF R12 export and its minimal reader."""
import os
import tempfile
import unittest

import cycloid
import dxf


class TestDxf(unittest.TestCase):
    def test_round_trip(self):
        design = cycloid.solve_single(25.0, 120.0)
        path = os.path.join(tempfile.mkdtemp(), "profile.dxf")
        dxf.write_dxf(path, design)
        data = dxf.read_dxf(path)
        self.assertIn("PROFILE", data["layers"])
        poly = data["polylines"]["PROFILE"]
        self.assertEqual(len(poly), len(design.profile))
        self.assertAlmostEqual(poly[0][0], design.profile[0][0], places=4)
        self.assertAlmostEqual(poly[0][1], design.profile[0][1], places=4)
        circles = dict((l, r) for l, _x, _y, r in data["circles"])
        self.assertIn("PITCH", circles)
        self.assertAlmostEqual(circles["PITCH"], design.R, places=4)
        pin_count = sum(1 for l, *_ in data["circles"] if l == "PINS")
        self.assertEqual(pin_count, design.Zp)

    def test_header_and_closure(self):
        design = cycloid.solve_single(25.0, 120.0)
        path = os.path.join(tempfile.mkdtemp(), "p2.dxf")
        dxf.write_dxf(path, design)
        text = open(path, encoding="ascii").read()
        self.assertIn("AC1009", text)
        self.assertIn("$INSUNITS", text)


if __name__ == "__main__":
    unittest.main()
