"""Tests of the Fusion 360 script generator."""
import unittest

import cycloid
import fusion_export


class TestFusionScript(unittest.TestCase):
    def test_generated_script_is_valid_python_and_complete(self):
        design = cycloid.solve_single(25.0, 120.0)
        text = fusion_export.generate_fusion_script(design)
        compile(text, "generated_fusion.py", "exec")     # sintaxis válida
        self.assertIn("sketchFittedSplines", text)
        self.assertIn("def run(context):", text)
        x0, y0 = design.profile[0]
        self.assertIn(f"{x0:.6f}", text)
        self.assertIn(f"{y0:.6f}", text)


if __name__ == "__main__":
    unittest.main()
