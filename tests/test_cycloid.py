"""Tests of the cycloidal core: profile geometry, checks and the solver."""
import math
import unittest

import cycloid

R, E, ZP, ZC = 50.0, 2.4038461538461537, 26, 25   # caso de referencia


class TestTheoreticalProfile(unittest.TestCase):
    def pts(self):
        return cycloid.profile_theoretical(R, E, ZP)

    def test_closure(self):
        p = self.pts()
        self.assertAlmostEqual(p[0][0], R - E, places=9)   # Q(0) = (R - e, 0)
        self.assertAlmostEqual(p[0][1], 0.0, places=9)
        gap = math.hypot(p[0][0] - p[-1][0], p[0][1] - p[-1][1])
        self.assertLess(gap, 2 * math.pi * (R + E) / 720)  # un paso de muestreo

    def test_lobe_count(self):
        p = self.pts()
        r = [math.hypot(x, y) for x, y in p]
        turns = sum(1 for k in range(1, len(r))
                    if r[k - 1] < r[k] >= r[(k + 1) % len(r)] and r[k] > (R + E) * 0.999)
        self.assertEqual(turns, ZC)

    def test_radius_bounds(self):
        r = [math.hypot(x, y) for x, y in self.pts()]
        self.assertAlmostEqual(max(r), R + E, places=3)
        self.assertAlmostEqual(min(r), R - E, places=3)


class TestWorkingProfile(unittest.TestCase):
    RR = 4.0

    def test_offset_side_at_tip(self):
        tau = math.pi / ZC                                  # punta del lóbulo
        q = (R * math.cos(tau) - E * math.cos(ZP * tau),
             R * math.sin(tau) - E * math.sin(ZP * tau))
        c = cycloid.profile_working(R, E, ZP, self.RR, n=2 * ZC)[1]
        self.assertLess(math.hypot(*c), math.hypot(*q))

    def test_envelope_property(self):
        prof = cycloid.profile_working(R, E, ZP, self.RR)
        troc = cycloid.profile_theoretical(R, E, ZP)
        best = min(math.hypot(px - qx, py - qy) for px, py in prof for qx, qy in troc)
        self.assertGreaterEqual(best, self.RR - 0.3)   # nunca penetra
        self.assertLessEqual(best, self.RR + 0.05)     # contacto existe

    def test_radii_bounds(self):
        r = [math.hypot(x, y) for x, y in cycloid.profile_working(R, E, ZP, self.RR)]
        self.assertAlmostEqual(max(r), R + E - self.RR, places=1)
        self.assertAlmostEqual(min(r), R - E - self.RR, places=1)

    def test_reference_has_no_undercut(self):
        prof = cycloid.profile_working(R, E, ZP, self.RR)
        self.assertFalse(cycloid.polygon_self_intersects(prof))

    def test_curvature_gate_reference(self):
        rho = cycloid.min_curvature_radius_body_side(R, E, ZP)
        self.assertGreater(rho, 7.3)   # analítico: 7.556
        self.assertLess(rho, 7.8)


def make_checks(**kw):
    args = dict(Zc=25, Zp=26, R=50.0, e=2.4038461538461537, Rr=4.0,
                t_rim=6.0, D_max=120.0, i=25.0, tolerance_pct=5.0,
                Z_out=12, Rd=29.51, r_pin=5.0)
    args.update(kw)
    return {c.key: c for c in cycloid.check_design(**args)}


class TestChecks(unittest.TestCase):
    def test_reference_all_pass(self):
        checks = make_checks()
        for key in cycloid.CHECK_KEYS:
            self.assertTrue(checks[key].passed, key)

    def test_cusp_strict(self):
        self.assertFalse(make_checks(e=1.9)["cusp"].passed)   # e·Zp = 49.4 < 50

    def test_undercut_with_huge_roller(self):
        self.assertFalse(make_checks(Rr=12.0, D_max=140.0)["undercut"].passed)

    def test_overlap_isolated(self):
        c = make_checks(R=50.0, Rr=6.5, D_max=126.0)
        self.assertFalse(c["roller_overlap"].passed)   # 6.5 > 6.027
        self.assertTrue(c["undercut"].passed)          # 6.5 < 7.556
        self.assertTrue(c["envelope"].passed)          # 125.0 ≤ 126

    def test_envelope_isolated(self):
        self.assertFalse(make_checks(R=55.0)["envelope"].passed)  # 130.0 > 120

    def test_ratio_tolerance(self):
        self.assertFalse(make_checks(i=25.5, tolerance_pct=0.5)["ratio"].passed)


class TestSolveSingle(unittest.TestCase):
    def test_reference_case(self):
        d = cycloid.solve_single(25.0, 120.0)
        self.assertEqual((d.Zc, d.Zp), (25, 26))
        self.assertAlmostEqual(d.R, 50.0, places=6)
        self.assertAlmostEqual(d.Rr, 4.0, places=6)
        self.assertAlmostEqual(d.e, 2.4038, places=3)
        self.assertAlmostEqual(d.t_rim, 6.0, places=6)
        self.assertAlmostEqual(d.D_ext, 120.0, places=6)
        self.assertAlmostEqual(d.i_real, 25.0, places=9)
        self.assertTrue(d.feasible)
        self.assertEqual(len(d.profile), 720)

    def test_zout_override_is_coerced_to_int(self):
        # a decimal keystroke in the output-pin field must round, never
        # crash the parts stage with a float in range() (UI freeze bug)
        d = cycloid.solve_single(25.0, 120.0, Z_out=7.6)
        self.assertIsInstance(d.Z_out, int)
        self.assertEqual(d.Z_out, 8)
        with self.assertRaises(ValueError):
            cycloid.solve_single(25.0, 120.0, Z_out=0.4)

    def test_bearing_bore_rule_and_override(self):
        d = cycloid.solve_single(25.0, 120.0)
        # the eccentric bearing seat scales with the crank offset e
        self.assertAlmostEqual(d.bore_r, max(3.0 * d.e, 2.0), places=9)
        self.assertAlmostEqual(cycloid.solve_single(25.0, 120.0,
                                                    bore_r=6.0).bore_r,
                               6.0, places=9)
        # the output hole radius stays the RV rule: r_pin + e
        self.assertAlmostEqual(d.hole_r, d.r_pin + d.e, places=9)

    def test_export_profile_resolution_and_accuracy(self):
        d = cycloid.solve_single(25.0, 120.0)
        p = cycloid.export_profile(d)
        # 120 points per lobe for the CAD exports, never below the
        # on-screen density
        self.assertEqual(len(p), 120 * d.Zp)
        self.assertEqual(p[0], d.profile[0])   # same tau = 0 anchor
        # and it stays faithful to the working profile: interpolation
        # against the dense polyline deviates well under a tenth of a
        # millimeter everywhere (the residual sits at the genuine valley
        # corners, where r falls steeply between two samples)
        import math
        rr = [math.hypot(x, y) for x, y in p]
        worst = 0.0
        for x, y in d.profile:
            r = math.hypot(x, y)
            th = math.atan2(y, x) % (2.0 * math.pi)
            k = th / (2.0 * math.pi) * len(rr)
            k0, k1 = int(k) % len(rr), (int(k) + 1) % len(rr)
            frac = k - int(k)
            worst = max(worst, abs(r - (rr[k0] * (1 - frac)
                                        + rr[k1] * frac)))
        self.assertLess(worst, 0.05)

    def test_export_profile_sector_closes_by_pattern(self):
        import math
        d = cycloid.solve_single(25.0, 120.0)
        sec = cycloid.export_profile_sector(d)
        # per_sector interior samples plus the closing point
        self.assertEqual(len(sec), 121)
        # the last point is the exact rotation of the first: patterned
        # copies share endpoints to the last digit, no seam gap
        c = math.cos(2.0 * math.pi / d.Zc)
        s = math.sin(2.0 * math.pi / d.Zc)
        x0, y0 = sec[0]
        self.assertAlmostEqual(sec[-1][0], x0 * c - y0 * s, places=12)
        self.assertAlmostEqual(sec[-1][1], x0 * s + y0 * c, places=12)
        # and the sector stays faithful to the dense export profile
        full = cycloid.export_profile(d)
        rr = [math.hypot(x, y) for x, y in full]
        n = len(rr)
        worst = 0.0
        for x, y in sec:
            r = math.hypot(x, y)
            th = math.atan2(y, x) % (2.0 * math.pi)
            k = th / (2.0 * math.pi) * n
            k0, k1 = int(k) % n, (int(k) + 1) % n
            frac = k - int(k)
            worst = max(worst, abs(r - (rr[k0] * (1 - frac)
                                        + rr[k1] * frac)))
        self.assertLess(worst, 0.05)

    def test_alternatives_order(self):
        alts = cycloid.solve_single(25.0, 120.0).alternatives
        self.assertEqual([a["Zc"] for a in alts], [24, 26, 23])
        self.assertAlmostEqual(alts[0]["dev_pct"], 4.0, places=6)
        self.assertIsNone(alts[0]["failed"])
        self.assertEqual(alts[2]["failed"], "ratio")

    def test_infeasible_gives_guidance_not_crash(self):
        d = cycloid.solve_single(25.0, 140.0, R=50.0, Rr=12.0)
        self.assertFalse(d.feasible)
        self.assertTrue(d.guidance)

    def test_ratio_clamp_suggests_rv(self):
        d = cycloid.solve_single(150.0, 120.0)
        self.assertEqual(d.Zc, 87)
        self.assertFalse(d.feasible)
        self.assertTrue(any("rv" in g["key"] for g in d.guidance))

    def test_decimal_comma(self):
        self.assertEqual(cycloid.parse_number("2,5"), 2.5)
        with self.assertRaises(ValueError):
            cycloid.parse_number("abc")

    def test_parse_number_rejects_non_finite(self):
        # "1e999" overflows to inf: it must be input garbage, not a number
        # that later blows up int() conversions or loops forever
        for text in ("1e999", "-1e999", "inf", "nan"):
            with self.assertRaises(ValueError):
                cycloid.parse_number(text)

    def test_input_validation(self):
        with self.assertRaises(ValueError):
            cycloid.solve_single(0.0, 120.0)
        with self.assertRaises(ValueError):
            cycloid.solve_single(25.0, -5.0)

    def test_scale_halves_every_linear_dimension(self):
        full = cycloid.solve_single(25.0, 120.0)
        half = cycloid.solve_single(25.0, 120.0, scale=0.5)
        for key in ("R", "e", "Rr", "t_rim", "Rd", "r_pin", "hole_r",
                    "bore_r", "D_ext"):
            self.assertAlmostEqual(getattr(half, key),
                                   0.5 * getattr(full, key), places=9,
                                   msg=key)
        self.assertEqual((half.Zc, half.Zp, half.Z_out),
                         (full.Zc, full.Zp, full.Z_out))
        self.assertTrue(half.feasible)
        # theory: the ratio depends only on the roller count, so a pure
        # geometric scale cannot change the reduction
        self.assertAlmostEqual(half.i_real, full.i_real, places=9)
        self.assertAlmostEqual(half.dev_pct, full.dev_pct, places=9)
        # the profile (what every CAD export reads) scales along
        r_full = max(math.hypot(x, y) for x, y in full.profile)
        r_half = max(math.hypot(x, y) for x, y in half.profile)
        self.assertAlmostEqual(r_half, 0.5 * r_full, places=6)

    def test_scale_validation_and_tiny_scale_guidance(self):
        for bad in (0.0, -1.0, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                cycloid.solve_single(25.0, 120.0, scale=bad)
        # tiny scales keep every ratio, but the fixed 2 mm fit margin
        # does not scale: output_fit must flag it, with guidance
        tiny = cycloid.solve_single(25.0, 120.0, scale=0.25)
        self.assertFalse(tiny.feasible)
        failed = {c.key for c in tiny.checks if not c.passed}
        self.assertIn("output_fit", failed)
        self.assertTrue(any(g["key"] == "guidance_output_fit"
                            for g in tiny.guidance))

    def test_bearing_spec_validation(self):
        for kwargs in ({"bearing_seat": "input"},
                       {"bearing_seat": "eccentric"},
                       {"bearing_seat": "eccentric", "bearing_id": 20.0,
                        "bearing_od": 20.0},
                       {"bearing_seat": "eccentric", "bearing_id": -1.0,
                        "bearing_od": 20.0},
                       {"bearing_id": 10.0, "bearing_od": 16.0}):
            with self.assertRaises(ValueError):
                cycloid.solve_single(25.0, 120.0, **kwargs)

    def test_output_pin_bearing_sizes_pins_and_holes(self):
        d = cycloid.solve_single(25.0, 120.0, bearing_seat="output_pins",
                                 bearing_id=10.0, bearing_od=16.0)
        self.assertAlmostEqual(d.r_pin, 5.0, places=9)
        self.assertAlmostEqual(d.hole_r, 8.0, places=9)
        self.assertEqual(d.bearing_seat, "output_pins")
        # real bearing sizes are never scaled; explicit r_pin still wins
        small = cycloid.solve_single(25.0, 120.0, scale=0.5,
                                     bearing_seat="output_pins",
                                     bearing_id=10.0, bearing_od=16.0)
        self.assertAlmostEqual(small.r_pin, 5.0, places=9)
        self.assertAlmostEqual(small.hole_r, 8.0, places=9)
        over = cycloid.solve_single(25.0, 120.0, r_pin=3.0,
                                    bearing_seat="output_pins",
                                    bearing_id=10.0, bearing_od=16.0)
        self.assertAlmostEqual(over.r_pin, 3.0, places=9)

    def test_eccentric_bearing_keeps_cycloid_dims(self):
        plain = cycloid.solve_single(25.0, 120.0)
        d = cycloid.solve_single(25.0, 120.0, bearing_seat="eccentric",
                                 bearing_id=12.0, bearing_od=24.0)
        self.assertAlmostEqual(d.bore_r, plain.bore_r, places=9)
        self.assertEqual((d.bearing_id, d.bearing_od), (12.0, 24.0))

    def test_kinematics_line_states_roles(self):
        d = cycloid.solve_single(25.0, 120.0)
        line = cycloid.kinematics_line(d, "es")
        self.assertIn("25", line)
        self.assertIn("contrario", line)

    def test_output_hole_angles_dual_disc_rotation(self):
        d = cycloid.solve_single(25.0, 120.0)
        a1 = cycloid.output_hole_angles(d, disc=1)
        a2 = cycloid.output_hole_angles(d, disc=2)
        self.assertEqual(len(a1), d.Z_out)
        self.assertEqual(len(a2), d.Z_out)
        expected_deg = 180.0 / (d.Zp - 1)
        for ang1, ang2 in zip(a1, a2):
            self.assertAlmostEqual(math.degrees(ang2 - ang1), expected_deg, places=9)
        with self.assertRaises(ValueError):
            cycloid.output_hole_angles(d, disc=3)


class TestRobustGeometry(unittest.TestCase):
    def test_small_roller_profile_not_collapsed(self):
        d = cycloid.solve_single(25.0, 120.0, Rr=0.2)
        radii = [math.hypot(x, y) for x, y in d.profile]
        self.assertGreater(min(radii), 40.0)
        self.assertLessEqual(max(radii), 52.4 + 1e-6)

    def test_swallowing_roller_flags_infeasible(self):
        d = cycloid.solve_single(25.0, 120.0, Rr=50.0)
        self.assertFalse(d.feasible)
        self.assertTrue(any(g["key"] == "guidance_profile"
                            for g in d.guidance))

    def test_polygon_self_intersects_positive(self):
        bowtie = [(0.0, 0.0), (1.0, 1.0), (1.0, 0.0), (0.0, 1.0)]
        self.assertTrue(cycloid.polygon_self_intersects(bowtie))


if __name__ == "__main__":
    unittest.main()
