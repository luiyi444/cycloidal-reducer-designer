"""Tests of the Inventor iLogic/VBA snippet generator."""
import unittest

import cycloid
import inventor_export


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


if __name__ == "__main__":
    unittest.main()
