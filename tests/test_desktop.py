"""Tests driving the real Tkinter interface with a withdrawn window."""
import os
import tempfile
import unittest

import desktop
import theme


class TestDesktop(unittest.TestCase):
    def setUp(self):
        self.app = desktop.App()
        self.app.withdraw()

    def tearDown(self):
        self.app.destroy()

    def test_default_state_spanish(self):
        self.assertEqual(self.app.ratio_entry.get(), "25")
        self.assertEqual(self.app.dmax_entry.get(), "120")
        self.assertIn("Relaci", self.app.ratio_label.cget("text"))
        self.assertTrue(self.app.current_design().feasible)

    def test_garbage_input_shows_error_not_crash(self):
        self.app.ratio_entry.delete(0, "end")
        self.app.ratio_entry.insert(0, "abc")
        self.app.recalculate()
        self.assertIn("datos", self.app.status_label.cget("text").lower())

    def test_overflow_input_shows_error_not_crash(self):
        self.app.ratio_entry.delete(0, "end")
        self.app.ratio_entry.insert(0, "1e999")
        self.app.recalculate()
        self.assertIn("datos", self.app.status_label.cget("text").lower())

    def test_decimal_comma_input(self):
        self.app.set_advanced_roller("4,5")   # helper del propio App
        self.app.recalculate()
        self.assertAlmostEqual(self.app.current_design().Rr, 4.5, places=6)

    def test_language_switch_preserves_inputs(self):
        self.app.ratio_entry.delete(0, "end")
        self.app.ratio_entry.insert(0, "30")
        self.app.set_language("en")
        self.assertEqual(self.app.ratio_entry.get(), "30")
        self.assertIn("Ratio", self.app.ratio_label.cget("text"))

    def test_schematic_draws_profile(self):
        self.assertGreater(len(self.app.schematic.find_withtag("profile")), 50)

    def test_export_dxf_writes_file(self):
        path = os.path.join(tempfile.mkdtemp(), "out.dxf")
        self.app.export_dxf(path)
        self.assertTrue(os.path.exists(path))

    def test_mode_switch_to_rv(self):
        self.app.set_mode("rv")
        self.app.recalculate()
        self.assertEqual(self.app.current_design().kind, "rv")

    def test_header_pills_are_packed_not_pinned(self):
        self.assertEqual(self.app.lang_en.winfo_manager(), "pack")

    def test_header_is_solid_title_bar(self):
        self.assertEqual(self.app.header.cget("bg"),
                         theme.COLORS["primary_strong"])
        self.app.set_language("en")
        self.assertIn("Cycloidal", self.app.title_label.cget("text"))


if __name__ == "__main__":
    unittest.main()
