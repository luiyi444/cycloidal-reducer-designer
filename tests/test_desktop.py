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
        # nunca por encima de la pantalla fisica (regresion F1 de revision)
        self.assertLessEqual(width, self.app.winfo_screenwidth())
        self.assertLessEqual(height, self.app.winfo_screenheight())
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

    def test_legend_swatch_colors_match_schematic(self):
        mapping = [
            ("legend_profile", theme.COLORS["primary_strong"]),
            ("legend_rollers", theme.COLORS["border"]),
            ("legend_envelope", theme.COLORS["canvas_ink"]),
            ("legend_output", theme.COLORS["primary"]),
        ]
        self.assertEqual(len(self.app.legend_swatches), len(mapping))
        for sw, (key, color) in zip(self.app.legend_swatches, mapping):
            self.assertEqual(sw._legend_key, key)
            self.assertEqual(sw._legend_color, color)
            items = sw.find_withtag("sample")
            self.assertTrue(items)
            if sw.type(items[0]) == "line":
                self.assertEqual(sw.itemcget(items[0], "fill"), color)
            else:
                self.assertEqual(sw.itemcget(items[0], "outline"), color)

    def test_guidance_wraps_within_column(self):
        # i=4 en 120 mm produce guidance (ratio y output_fit): debe envolverse
        self.app.ratio_entry.delete(0, "end")
        self.app.ratio_entry.insert(0, "4")
        self.app.recalculate()
        labels = list(self.app.guidance_frame.winfo_children())
        self.assertTrue(labels)
        self.assertGreaterEqual(labels[0].cget("wraplength"), 340)

    def test_rv_guide_visible_only_in_rv_mode(self):
        # montada = en la lista de esclavos pack de la ventana
        self.assertNotIn(self.app.rv_guide, self.app.pack_slaves())
        self.app.set_mode("rv")
        self.assertIn(self.app.rv_guide, self.app.pack_slaves())
        # la guia vive en la ventana, a lo ancho, bajo las tres tarjetas
        self.assertEqual(self.app.rv_guide.winfo_parent(), ".")
        self.app.set_mode("cycloid")
        self.assertNotIn(self.app.rv_guide, self.app.pack_slaves())

    def test_rv_guide_survives_repeated_toggles_and_language_switch(self):
        for _ in range(3):
            self.app.set_mode("rv")
            self.app.set_mode("cycloid")
        self.app.set_mode("rv")
        self.app.set_language("en")
        guides = [w for w in self.app.winfo_children()
                  if getattr(w, "_is_rv_guide", False)]
        self.assertEqual(len(guides), 1)
        self.assertIn("How the RV mode works",
                      self.app.card_titles["rvguide"].cget("text"))

    def test_radio_click_shows_and_hides_rv_guide(self):
        # el unico camino real del usuario: invocar los radio buttons
        self.app.mode_rv_rb.invoke()
        self.assertIn(self.app.rv_guide, self.app.pack_slaves())
        self.assertEqual(self.app.current_design().kind, "rv")
        self.app.mode_cycloid_rb.invoke()
        self.assertNotIn(self.app.rv_guide, self.app.pack_slaves())
        self.assertEqual(self.app.current_design().kind, "cycloid")

    def test_rv_mode_grows_window_minsize(self):
        height_before = self.app.minsize()[1]
        self.app.set_mode("rv")
        self.app.update_idletasks()
        self.assertGreater(self.app.minsize()[1], height_before)

    def test_app_resolves_fonts_on_startup(self):
        calls = []
        original = theme.init_fonts
        theme.init_fonts = lambda: calls.append(True)
        try:
            app = desktop.App()
            app.destroy()
        finally:
            theme.init_fonts = original
        self.assertTrue(calls)

    def test_check_numbers_wrap_within_column(self):
        self.assertGreater(len(self.app._wrap_labels), 1)
        for lbl in self.app._wrap_labels:
            self.assertGreaterEqual(lbl.cget("wraplength"), 100)

    def test_status_text_uses_text_color(self):
        self.assertEqual(self.app.status_label.cget("fg"),
                         theme.COLORS["text"])
        self.app.ratio_entry.delete(0, "end")
        self.app.ratio_entry.insert(0, "abc")
        self.app.recalculate()
        self.assertEqual(self.app.status_label.cget("fg"),
                         theme.COLORS["text"])
        self.assertEqual(self.app.status_chip.cget("bg"),
                         theme.COLORS["danger"])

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


class TestPartsUI(unittest.TestCase):
    def setUp(self):
        self.app = desktop.App()
        self.app.withdraw()

    def tearDown(self):
        self.app.destroy()

    def _parts_text(self):
        return "\n".join(
            w.cget("text") for w in self.app.parts_frame.winfo_children()
            if isinstance(w, tk.Label))

    def test_parts_section_with_torque(self):
        self.app.torque_entry.insert(0, "50")
        self.app.recalculate()
        text = self._parts_text()
        self.assertIn("7.4", text)      # taladro del disco en la tabla de acople
        self.assertIn("Eje", text)      # pieza eje listada
        labels = [w for w in self.app.guidance_frame.winfo_children()]
        self.assertTrue(labels)         # guidance de parts si algo falla

    def test_no_torque_shows_note_and_no_shaft(self):
        self.app.recalculate()
        text = self._parts_text()
        self.assertNotIn("Eje", text.split("Corona")[0])  # portasalidas si, eje no
        self.assertIn("Portasalidas", text)
        self.assertIn("Corona", text)

    def test_part_selector_changes_export_target(self):
        self.assertEqual(self.app.part_var.get(), "disc")
        self.app.part_var.set("shaft")
        self.app.torque_entry.insert(0, "10")   # pasa los tres checks
        self.app.recalculate()
        path = os.path.join(tempfile.mkdtemp(), "s.txt")
        self.app.export_inventor(path)
        text = open(path, encoding="ascii").read()
        self.assertIn("AddByCenterRadius", text)
        self.assertNotIn("AddByTwoPoints", text)  # eje: sin spline del perfil

    def test_all_export_writes_five_files(self):
        tmp = tempfile.mkdtemp()
        self.app.part_var.set("all")
        self.assertIn("pinplate", self.app._PART_VALUES)
        self.app.torque_entry.insert(0, "10")
        self.app.recalculate()
        self.app.export_dxf(os.path.join(tmp, "kit.dxf"))
        written = sorted(os.listdir(tmp))
        self.assertEqual(written, ["kit_carrier.dxf", "kit_disc.dxf",
                                   "kit_pinplate.dxf", "kit_ring.dxf",
                                   "kit_shaft.dxf"])
        self.assertIn("PROFILE", open(os.path.join(tmp, "kit_disc.dxf"),
                                      encoding="ascii").read())
        self.assertIn("JOURNAL", open(os.path.join(tmp, "kit_shaft.dxf"),
                                      encoding="ascii").read())

    def test_parts_section_survives_language_switch(self):
        self.app.torque_entry.insert(0, "50")
        self.app.recalculate()
        self.app.set_language("en")
        rows = [w.cget("text") for w in self.app.parts_frame.winfo_children()]
        self.assertEqual(len(rows), len(set(rows)))   # sin duplicados
        self.assertTrue(any("Fixed ring" in r for r in rows))


    def _canvas_text(self):
        chunks = []
        for item in self.app.schematic.find_withtag("all"):
            if self.app.schematic.type(item) == "text":
                chunks.append(self.app.schematic.itemcget(item, "text"))
        return " ".join(chunks)

    def test_diagram_selector_draws_disc_with_live_values(self):
        self.app._set_diagram("disc")
        bore = 2 * self.app.current_design().hole_r
        self.assertIn("{:.2f}".format(bore), self._canvas_text())
        # the top-view legend only belongs to the top view
        self.assertEqual(self.app.legend_frame.winfo_manager(), "")
        self.app._set_diagram("top")
        self.assertEqual(self.app.legend_frame.winfo_manager(), "pack")

    def test_diagram_shaft_without_torque_shows_guidance(self):
        self.app._set_diagram("shaft")
        self.assertIn("par de entrada", self._canvas_text())

    def test_diagram_view_survives_language_switch(self):
        self.app._set_diagram("ring")
        self.app.set_language("en")
        self.assertIn("Fixed ring",
                      self.app.diagram_display_var.get())
        self.assertIn("{:.2f}".format(
            2 * self.app.current_design().R
            + 2 * self.app.current_design().Rr), self._canvas_text())


if __name__ == "__main__":
    unittest.main()
