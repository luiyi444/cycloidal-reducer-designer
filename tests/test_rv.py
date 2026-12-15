"""Tests of the two-stage RV mode: front planetary stage + cycloidal disc."""
import unittest

import rv


class TestRV(unittest.TestCase):
    def test_reference_split(self):
        d = rv.solve_rv(50.0, 120.0)
        self.assertEqual(d.Zc, 16)
        self.assertEqual((d.front["Zs"], d.front["Zpp"], d.front["Zr"]),
                         (28, 17, 62))
        self.assertAlmostEqual(d.front["m"], 1.5, places=6)
        self.assertAlmostEqual(d.i_real, 720.0 / 14.0, places=3)
        self.assertAlmostEqual(d.dev_pct, 2.857, places=2)
        self.assertTrue(d.feasible)

    def test_high_ratio(self):
        d = rv.solve_rv(500.0, 120.0)
        self.assertEqual((d.Zc, d.front["Zr"]), (87, 85))
        self.assertAlmostEqual(d.i_real, 522.0, places=6)
        self.assertTrue(d.feasible)

    def test_infeasible_gives_guidance(self):
        d = rv.solve_rv(5000.0, 120.0)
        self.assertFalse(d.feasible)
        self.assertTrue(d.guidance)

    def test_front_stage_congruences(self):
        f = rv.front_stage(50.0 / 16, 120.0)
        self.assertEqual((f["Zs"] + f["Zr"]) % 3, 0)
        self.assertEqual((f["Zr"] - f["Zs"]) % 2, 0)
        self.assertGreaterEqual(f["Zpp"], 17)


if __name__ == "__main__":
    unittest.main()
