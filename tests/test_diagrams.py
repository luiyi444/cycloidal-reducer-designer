"""Tests of the annotated per-part diagrams (real Tk canvas)."""
import unittest

import tkinter as tk

import cycloid
import diagrams
import i18n
import parts


def canvas_text(canvas):
    """Every text item on the canvas, joined for substring assertions."""
    out = []
    for item in canvas.find_withtag("all"):
        if canvas.type(item) == "text":
            out.append(canvas.itemcget(item, "text"))
    return " ".join(out)


class TestDiagrams(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.design = cycloid.solve_single(25.0, 120.0)
        self.parts = parts.build_parts(self.design, 10.0)
        self.canvas = tk.Canvas(self.root, width=460, height=460)

    def tearDown(self):
        self.root.destroy()

    def draw(self, view, lang="en", design=None, parts_dict=None):
        diagrams.draw_part(self.canvas,
                           design or self.design,
                           parts_dict or self.parts,
                           view, lang)
        return canvas_text(self.canvas)

    def test_disc_view_names_layers_with_live_values(self):
        text = self.draw("disc")
        self.assertIn("PROFILE", text)
        self.assertIn("{:.2f}".format(2.0 * self.design.hole_r), text)
        self.assertIn("{:.2f}".format(self.design.Rd), text)
        self.assertIn(str(self.design.Z_out), text)

    def test_ring_view_names_live_diameters(self):
        text = self.draw("ring")
        self.assertIn("RING", text)
        self.assertIn("{:.2f}".format(2.0 * (self.design.R
                                             + self.design.Rr)), text)
        self.assertIn("{:.2f}".format(self.design.D_max), text)
        self.assertIn(str(self.design.Zp), text)

    def test_carrier_view_names_pins_not_holes(self):
        text = self.draw("carrier")
        self.assertIn("CARRIER", text)
        self.assertIn("pins, not holes", text)
        self.assertIn("{:.2f}".format(self.design.r_pin), text)
        self.assertIn("{:.2f}".format(self.design.Rd / 3.0), text)

    def test_pinplate_view_names_live_plate_and_bore(self):
        text = self.draw("pinplate")
        self.assertIn("PINPLATE", text)
        self.assertIn("{:.2f}".format(
            2.0 * self.parts["pin_plate"]["plate_r"]), text)
        self.assertIn("{:.2f}".format(
            2.0 * self.parts["pin_plate"]["bore_r"]), text)

    def test_shaft_view_names_journal_stub_and_lengths(self):
        s = self.parts["shaft"]
        text = self.draw("shaft")
        self.assertIn("JOURNAL", text)
        self.assertIn("SHAFT", text)
        self.assertIn("BEARING", text)
        self.assertIn("{:.2f}".format(s["d_ecc"]), text)
        self.assertIn("{:.2f}".format(s["d_in"]), text)
        self.assertIn("{:.2f}".format(s["l_couple"]), text)

    def test_shaft_view_without_torque_answers_with_guidance(self):
        no_torque = parts.build_parts(self.design, None)
        text = self.draw("shaft", parts_dict=no_torque)
        self.assertIn(i18n.t("parts_no_torque", "en"), text)

    def test_assembly_view_draws_section_with_live_values(self):
        s = self.parts["shaft"]
        text = self.draw("assembly")
        self.assertIn("JOURNAL", text)
        self.assertIn("{:.2f}".format(s["d_ecc"]), text)
        self.assertIn("e = {:.2f}".format(s["offset"]), text)

    def test_assembly_view_without_torque_answers_with_guidance(self):
        no_torque = parts.build_parts(self.design, None)
        text = self.draw("assembly", parts_dict=no_torque)
        self.assertIn(i18n.t("parts_no_torque", "en"), text)

    def test_views_translate_to_spanish(self):
        expected = {"disc": "solo referencia", "ring": "anillo",
                    "carrier": "pines, no agujeros", "pinplate": "holgura e",
                    "shaft": "tu acople", "assembly": "los decides tú"}
        for view, phrase in expected.items():
            self.assertIn(phrase, self.draw(view, lang="es"))

    def test_every_view_on_a_second_design_without_crash(self):
        design = cycloid.solve_single(10.0, 120.0)
        parts_dict = parts.build_parts(design, 25.0)
        for view in ("disc", "ring", "carrier", "pinplate", "shaft",
                     "assembly"):
            diagrams.draw_part(self.canvas, design, parts_dict, view, "en")


if __name__ == "__main__":
    unittest.main()
