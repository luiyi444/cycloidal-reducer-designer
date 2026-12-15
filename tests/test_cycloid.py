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


if __name__ == "__main__":
    unittest.main()
