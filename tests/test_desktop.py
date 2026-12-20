"""Tests driving the real Tkinter interface with a withdrawn window."""
import os
import tempfile
import unittest

import desktop
import i18n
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

    def test_scale_field_compacts_design(self):
        full_ext = self.app.current_design().D_ext
        self.app.scale_entry.delete(0, "end")
        self.app.scale_entry.insert(0, "0.5")
        self.app.recalculate()
        d = self.app.current_design()
        self.assertAlmostEqual(d.D_ext, 0.5 * full_ext, places=6)
        self.assertAlmostEqual(d.Rr, 2.0, places=6)
        self.assertTrue(d.feasible)
        self.app.set_language("en")   # the scale value survives relabel
        self.assertEqual(self.app.scale_entry.get(), "0.5")
        self.assertIn("Scale", self.app.scale_label.cget("text"))

    def test_ring_diameter_label_follows_scale(self):
        self.assertIn("120", self.app.ring_label.cget("text"))
        self.app.scale_entry.delete(0, "end")
        self.app.scale_entry.insert(0, "0.5")
        self.app.recalculate()
        text = self.app.ring_label.cget("text")
        self.assertIn("60.0", text)
        self.assertNotIn("120", text)
        # the headline number is the allowed envelope diameter at scale
        self.assertIn("Envolvente", text)

    def test_params_column_scrolls(self):
        self.app.update_idletasks()
        region = self.app.params_canvas.cget("scrollregion")
        _x0, _y0, _x1, y1 = (int(float(v)) for v in region.split())
        self.assertGreater(y1, 0)
        self.assertTrue(self.app.params_scrollbar.winfo_exists())

    def test_info_button_stands_out(self):
        btn = self.app.info_btn
        self.assertEqual(btn.cget("relief"), "raised")
        self.assertEqual(self.app.winfo_rgb(btn.cget("background")),
                         self.app.winfo_rgb(theme.COLORS["primary"]))
        self.assertIn("bold", str(btn.cget("font")).lower())

    def test_bearings_checkbox_enables_fields(self):
        self.assertEqual(self.app.bearing_id_entry.cget("state"), "disabled")
        self.app.bearings_var.set(True)
        self.app._on_bearings_toggle()
        self.assertEqual(self.app.bearing_id_entry.cget("state"), "normal")
        self.assertEqual(self.app.bearing_button.cget("state"), "normal")

    def test_output_bearing_drives_pin_and_hole(self):
        self.app.bearings_var.set(True)
        self.app._on_bearings_toggle()   # enables the bearing fields
        self.app._set_bearing_seat("output_pins")
        self.app.bearing_id_entry.insert(0, "10")
        self.app.bearing_od_entry.insert(0, "16")
        self.app.recalculate()
        d = self.app.current_design()
        self.assertEqual(d.bearing_seat, "output_pins")
        self.assertAlmostEqual(d.r_pin, 5.0, places=9)
        self.assertAlmostEqual(d.hole_r, 8.0, places=9)

    def test_bearing_inputs_survive_language_switch(self):
        self.app.bearings_var.set(True)
        self.app._on_bearings_toggle()
        self.app.bearing_id_entry.insert(0, "12")
        self.app.set_language("en")
        self.assertEqual(self.app.bearing_id_entry.get(), "12")
        self.assertIn("Bearing", self.app.bearing_id_label.cget("text"))

    def test_param_info_opens_window(self):
        # the info button sits at the top of the parameters column
        self.assertLess(int(self.app.info_btn.grid_info()["row"]), 2)
        self.app._show_param_info()
        wins = [w for w in self.app.winfo_children()
                if isinstance(w, tk.Toplevel)]
        self.assertTrue(wins)
        try:
            texts = [c for w in wins for c in w.winfo_children()
                     if isinstance(c, tk.Text)]
            self.assertTrue(texts)
            self.assertIn("Escala", texts[0].get("1.0", "end"))
            self.assertIn("rodamiento", texts[0].get("1.0", "end").lower())
        finally:
            for w in wins:
                w.destroy()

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

    def test_single_stage_cycloid_only(self):
        self.assertFalse(hasattr(self.app, "mode_rv_rb"))
        self.assertFalse(hasattr(self.app, "rv_guide"))
        self.assertEqual(self.app.current_design().kind, "cycloid")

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

    def test_dual_disc_toggle_and_torque_hint(self):
        self.assertFalse(self.app.dual_disc_var.get())
        self.assertIn("torque", self.app.torque_hint_label.cget("text").lower())
        self.app.dual_disc_cb.invoke()
        self.assertTrue(self.app.dual_disc_var.get())
        self.assertIn("disc_1", self.app._PART_VALUES)
        self.assertIn("disc_2", self.app._PART_VALUES)
        self.assertEqual(self.app.part_var.get(), "disc_1")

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

    def test_dual_disc_all_export_writes_disco_1_and_disco_2(self):
        tmp = tempfile.mkdtemp()
        self.app.dual_disc_cb.invoke()
        self.app.part_var.set("all")
        self.app.torque_entry.insert(0, "10")
        self.app.shaft_hole_entry.insert(0, "5")
        self.app.recalculate()
        self.app.export_dxf(os.path.join(tmp, "kit.dxf"))
        written = sorted(os.listdir(tmp))
        self.assertEqual(written, ["kit_carrier.dxf", "kit_disco_1.dxf",
                                   "kit_disco_2.dxf", "kit_pinplate.dxf",
                                   "kit_ring.dxf", "kit_shaft.dxf"])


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
        self.assertIn("7.21", text)     # taladro del disco en la tabla de acople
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

    def test_diagram_selector_draws_named_disc(self):
        self.app._set_diagram("disc")
        self.assertIn("PROFILE", self._canvas_text())
        self.assertIn("BORE", self._canvas_text())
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
        self.assertIn("RING", self._canvas_text())
        self.assertIn("Side view", i18n.STRINGS["en"]["diagram_shaft_side"])


if __name__ == "__main__":
    unittest.main()
