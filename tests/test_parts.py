"""Tests for parts.py: eccentric input shaft, output carrier, fixed ring."""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cycloid
import parts
import rv


class TestParts(unittest.TestCase):
    def setUp(self):
        self.d = cycloid.solve_single(25.0, 120.0)   # R=50, e=2.4, bore_r=7.21

    def test_shaft_sizing_formulas(self):
        s = parts.shaft_sizes(self.d, 100.0)
        # T en N*m -> N*mm para la formula del eje solido en torsion
        self.assertAlmostEqual(s["d_in"],
                               (16 * 100.0 * 1000.0 / (math.pi * 40.0)) ** (1 / 3),
                               places=6)
        c_bear = max(0.2 * self.d.bore_r, 1.5)
        # con par pequeno el muñon manda el ajuste al taladro del disco
        small = parts.shaft_sizes(self.d, 1.0)
        # direct seat by default (no bearing assumed): journal grows to
        # the bore minus the small running clearance
        self.assertAlmostEqual(small["d_ecc"],
                               2 * self.d.bore_r - parts._DIRECT_FIT_DIAMETRAL,
                               places=6)
        self.assertEqual(small["offset"], self.d.e)
        self.assertAlmostEqual(small["l_ecc"], small["d_ecc"], places=6)
        # con par grande el muñon crece al minimo de torsion (d_in)
        self.assertAlmostEqual(s["d_ecc"], s["d_in"], places=6)
        self.assertAlmostEqual(s["l_ecc"], s["d_ecc"], places=6)
        self.assertAlmostEqual(s["l_couple"], max(10.0, 1.5 * s["d_in"]), places=6)

    def test_torque_scales_with_front_stage(self):
        rv_d = rv.solve_rv(50.0, 120.0)
        s = parts.shaft_sizes(rv_d, 10.0)
        self.assertAlmostEqual(s["T_ecc"], 10.0 * rv_d.front["i1_real"], places=3)

    def test_build_parts_without_torque_has_no_shaft(self):
        p = parts.build_parts(self.d, None)
        self.assertIsNone(p["shaft"])
        self.assertEqual(p["checks"], [])
        self.assertAlmostEqual(p["carrier"]["plate_r"],
                               self.d.Rd + self.d.r_pin + self.d.t_rim, places=6)
        self.assertEqual(len(p["carrier"]["pins"]), self.d.Z_out)
        self.assertEqual(p["ring"]["inner_r"], self.d.R + self.d.Rr)
        self.assertEqual(p["ring"]["outer_r"], self.d.D_max / 2.0)
        self.assertEqual(len(p["ring"]["pins"]), self.d.Zp)

    def test_ring_outer_diameter_follows_scale(self):
        # scale=1 (setUp design): the ring fills the D_max envelope
        self.assertAlmostEqual(self.d.scale, 1.0, places=9)
        half = cycloid.solve_single(25.0, 120.0, scale=0.5)
        p = parts.build_parts(half, None)
        self.assertAlmostEqual(half.scale, 0.5, places=9)
        self.assertAlmostEqual(p["ring"]["outer_r"],
                               half.D_max * 0.5 / 2.0, places=9)
        self.assertAlmostEqual(p["ring"]["inner_r"], half.R + half.Rr,
                               places=9)

    def test_build_parts_with_torque_adds_shaft_and_checks(self):
        p = parts.build_parts(self.d, 50.0)
        self.assertIsNotNone(p["shaft"])
        keys = [c.key for c in p["checks"]]
        self.assertIn("bore_fit", keys)
        self.assertIn("journal_covers", keys)
        self.assertIn("journal_torsion", keys)

    def test_bore_fit_fails_with_tiny_manual_bore(self):
        # override bore_r=3.0: con par grande el muñon no cabe en el taladro
        d2 = cycloid.solve_single(25.0, 120.0, bore_r=3.0)
        p = parts.build_parts(d2, 400.0)
        failed = [c.key for c in p["checks"] if not c.passed]
        self.assertIn("bore_fit", failed)
        self.assertIn("guidance_bore_fit", [k for k, _ in p["guidance"]])

    def test_direct_seat_needs_no_bearing_wall(self):
        # regression: the old bearing-wall rule failed this case with
        # "the bearing does not fit"; a direct journal just needs clearance
        d = cycloid.solve_single(25.0, 120.0, bore_r=6.0)
        p = parts.build_parts(d, 10.0)
        self.assertAlmostEqual(p["shaft"]["d_ecc"], 11.8, places=6)
        self.assertNotIn("coupling_bearing",
                         [k for k, _v in p["coupling"]])
        failed = [c.key for c in p["checks"] if not c.passed]
        self.assertEqual(failed, [])

    def test_eccentric_bearing_sizes_journal_to_id(self):
        d = cycloid.solve_single(25.0, 120.0, bore_r=13.0,
                                 bearing_seat="eccentric",
                                 bearing_id=12.0, bearing_od=24.0)
        p = parts.build_parts(d, 10.0)
        self.assertAlmostEqual(p["shaft"]["d_ecc"], 12.0, places=9)
        row = dict(p["coupling"])["coupling_bearing"]
        self.assertEqual((row["idd"], row["od"]), (12.0, 24.0))
        keys = [c.key for c in p["checks"]]
        self.assertIn("bearing_fit", keys)
        self.assertNotIn("bore_fit", keys)

    def test_eccentric_bearing_too_big_for_bore(self):
        d = cycloid.solve_single(25.0, 120.0, bearing_seat="eccentric",
                                 bearing_id=12.0, bearing_od=24.0)
        p = parts.build_parts(d, 10.0)
        failed = [c.key for c in p["checks"] if not c.passed]
        self.assertIn("bearing_fit", failed)
        self.assertIn("guidance_bearing_fit",
                      [k for k, _v in p["guidance"]])

    def test_output_bushing_clearance_covers_eccentricity(self):
        ok = cycloid.solve_single(25.0, 120.0, bearing_seat="output_pins",
                                  bearing_id=10.0, bearing_od=16.0)
        keys = [c.key for c in parts.build_parts(ok, None)["checks"]]
        self.assertIn("bushing_clear", keys)
        tight = cycloid.solve_single(25.0, 120.0, bearing_seat="output_pins",
                                     bearing_id=10.0, bearing_od=14.0)
        p = parts.build_parts(tight, None)
        failed = [c.key for c in p["checks"] if not c.passed]
        self.assertIn("bushing_clear", failed)   # play 2.0 < e 2.404

    def test_output_pins_do_not_move_the_bearing_bore(self):
        # literatura RV: el radio del agujero de salida es r_pin + e, y el
        # asiento del rodamiento excéntrico escala con e, no con los pines:
        # cambiar r_pin solo cambia los agujeros OUTPUT, nada más
        base = cycloid.solve_single(25.0, 120.0)
        small = cycloid.solve_single(25.0, 120.0, r_pin=2.0)
        big = cycloid.solve_single(25.0, 120.0, r_pin=8.0)
        for other in (small, big):
            self.assertAlmostEqual(other.bore_r, base.bore_r, places=9)
            self.assertAlmostEqual(other.R, base.R, places=9)
            self.assertAlmostEqual(other.e, base.e, places=9)
            self.assertAlmostEqual(other.Rd, base.Rd, places=9)
            self.assertEqual(other.profile, base.profile)
        self.assertAlmostEqual(small.hole_r, 2.0 + base.e, places=9)
        self.assertAlmostEqual(big.hole_r, 8.0 + base.e, places=9)

    def test_infeasible_rv_has_no_shaft_but_geometry_parts(self):
        bad = rv.solve_rv(2000.0, 120.0)     # front None
        self.assertIsNone(bad.front)
        p = parts.build_parts(bad, 50.0)
        self.assertIsNone(p["shaft"])
        self.assertEqual(p["checks"], [])
        self.assertEqual(len(p["ring"]["pins"]), bad.Zp)

    def test_nonpositive_torque_raises(self):
        with self.assertRaises(ValueError):
            parts.shaft_sizes(self.d, 0.0)
        with self.assertRaises(ValueError):
            parts.build_parts(self.d, -50.0)

    def test_oversized_torque_raises(self):
        with self.assertRaises(ValueError):
            parts.shaft_sizes(self.d, 1e305)

    def test_nan_torque_yields_no_shaft(self):
        p = parts.build_parts(self.d, float("nan"))
        self.assertIsNone(p["shaft"])
        self.assertEqual(p["checks"], [])

    def test_pin_plate_geometry(self):
        p = parts.build_parts(self.d, None)   # no depende del par
        pp = p["pin_plate"]
        self.assertAlmostEqual(pp["plate_r"],
                               self.d.R + 0.6 * self.d.Rr + self.d.t_rim,
                               places=6)
        # el taladro central despeja el barrido del disco orbitante
        self.assertAlmostEqual(pp["bore_r"], self.d.bore_r + self.d.e,
                               places=6)
        self.assertEqual(len(pp["pins"]), self.d.Zp)
        self.assertAlmostEqual(pp["pins"][0][2], 0.6 * self.d.Rr, places=6)

    def test_ring_includes_roller_geometry(self):
        ring = parts._ring(self.d)
        self.assertIn("roller_r", ring)
        self.assertIn("roller_pos", ring)
        self.assertIn("rollers", ring)
        self.assertAlmostEqual(ring["roller_r"], self.d.Rr, places=9)
        self.assertAlmostEqual(ring["roller_pos"], self.d.R, places=9)
        self.assertEqual(len(ring["rollers"]), self.d.Zp)
        for x, y, r in ring["rollers"]:
            self.assertAlmostEqual(r, self.d.Rr, places=9)
            self.assertAlmostEqual(math.hypot(x, y), self.d.R, places=9)

    def test_ring_coupling_includes_roller_rows(self):
        p = parts.build_parts(self.d, None)
        # coupling table is shared across parts; ring part uses ring-specific rows
        # verify roller entries exist in coupling when shaft is present
        p_with_shaft = parts.build_parts(self.d, 10.0)
        coupling_keys = [k for k, _ in p_with_shaft["coupling"]]
        self.assertIn("coupling_roller", coupling_keys)
        self.assertIn("coupling_roller_pin", coupling_keys)

    def test_shaft_sizes_dual_disc_has_two_180_deg_journals(self):
        s = parts.shaft_sizes(self.d, 10.0, n_discs=2)
        self.assertEqual(s["n_discs"], 2)
        self.assertEqual(len(s["journals"]), 2)
        (x1, y1, r1), (x2, y2, r2) = s["journals"]
        self.assertAlmostEqual(x1, self.d.e)
        self.assertAlmostEqual(y1, 0.0)
        self.assertAlmostEqual(x2, -self.d.e)
        self.assertAlmostEqual(y2, 0.0)
        self.assertAlmostEqual(r1, r2)

    def test_shaft_sizes_rejects_invalid_n_discs(self):
        with self.assertRaises(ValueError):
            parts.shaft_sizes(self.d, 10.0, n_discs=3)

    def test_shaft_sizes_input_hole(self):
        s = parts.shaft_sizes(self.d, 10.0, d_shaft_hole=5.0)
        self.assertAlmostEqual(s["d_hole"], 5.0)
        p = parts.build_parts(self.d, 10.0, d_shaft_hole=5.0)
        keys = [k for k, _ in p["coupling"]]
        self.assertIn("coupling_shaft_hole", keys)
        p_bad = parts.build_parts(self.d, 10.0, d_shaft_hole=50.0)
        failed = {c.key for c in p_bad["checks"] if not c.passed}
        self.assertIn("shaft_hole_fit", failed)


if __name__ == "__main__":
    unittest.main()
