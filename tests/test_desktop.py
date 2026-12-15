"""Tests driving the real Tkinter interface with a withdrawn window."""
import os
import tempfile
import unittest

import desktop
import theme
import tkinter as tk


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

    def test_minsize_measured_not_clipped(self):
        width, height = self.app.minsize()
        self.assertGreaterEqual(width, 1100)
        self.assertGreaterEqual(height, 720)
        self.assertTrue(self.app.geometry().startswith("1280x800"),
                        self.app.geometry())

    def test_header_pills_are_packed_not_pinned(self):
        self.assertEqual(self.app.lang_en.winfo_manager(), "pack")

    def test_header_is_solid_title_bar(self):
        self.assertEqual(self.app.header.cget("bg"),
                         theme.COLORS["primary_strong"])
        self.app.set_language("en")
        self.assertIn("Cycloidal", self.app.title_label.cget("text"))

    def test_body_has_three_window_cards(self):
        self.assertEqual(self.app.cards["params"].cget("bg"),
                         theme.COLORS["surface"])
        self.assertIn("Parámetros", self.app.card_titles["params"].cget("text"))
        self.assertEqual(self.app.status_bar.cget("bg"),
                         theme.COLORS["surface_muted"])

    def test_schematic_draws_grid_paper(self):
        self.assertGreater(len(self.app.schematic.find_withtag("gridpaper")), 100)

    def test_guidance_wraps_within_column(self):
        # i=4 en 120 mm produce guidance (ratio y output_fit): debe envolverse
        self.app.ratio_entry.delete(0, "end")
        self.app.ratio_entry.insert(0, "4")
        self.app.recalculate()
        labels = list(self.app.guidance_frame.winfo_children())
        self.assertTrue(labels)
        self.assertGreaterEqual(labels[0].cget("wraplength"), 340)

    def test_rv_guide_visible_only_in_rv_mode(self):
        # grid_info() es {} tras grid_remove y truthy cuando esta en la malla
        self.assertFalse(self.app.rv_guide.grid_info())
        self.app.set_mode("rv")
        self.assertTrue(self.app.rv_guide.grid_info())
        self.app.set_mode("cycloid")
        self.assertFalse(self.app.rv_guide.grid_info())

    def test_rv_guide_survives_repeated_toggles_and_language_switch(self):
        for _ in range(3):
            self.app.set_mode("rv")
            self.app.set_mode("cycloid")
        self.app.set_mode("rv")
        self.app.set_language("en")
        guides = [w for w in self.app.params_inner.winfo_children()
                  if getattr(w, "_is_rv_guide", False)]
        self.assertEqual(len(guides), 1)
        self.assertIn("How the RV mode works",
                      guides[0].winfo_children()[0].cget("text"))

    def test_front_table_shows_reference_stage(self):
        self.app.set_mode("rv")
        self.app.ratio_entry.delete(0, "end")
        self.app.ratio_entry.insert(0, "50")
        self.app.recalculate()
        text = "\n".join(w.cget("text")
                         for w in self.app.front_table.winfo_children()
                         if isinstance(w, tk.Label))
        self.assertIn("28", text)   # Zs de la referencia i=50
        self.assertIn("62", text)   # Zr


if __name__ == "__main__":
    unittest.main()
