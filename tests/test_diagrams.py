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

    def test_disc_view_names_layers(self):
        text = self.draw("disc")
        self.assertIn("PROFILE", text)
        self.assertIn("OUTPUT", text)
        self.assertIn("BORE", text)
        self.assertIn("PITCH / ENVELOPE / ROLLERS", text)

    def test_ring_view_names_layers(self):
        text = self.draw("ring")
        self.assertIn("RING", text)
        self.assertIn("RINGPINS", text)

    def test_carrier_view_names_pins_not_holes(self):
        text = self.draw("carrier")
        self.assertIn("CARRIER", text)
        self.assertIn("CARRIERPINS", text)
        self.assertIn("HUB", text)

    def test_pinplate_view_names_plate_and_bore(self):
        text = self.draw("pinplate")
        self.assertIn("PINPLATE", text)
        self.assertIn("PINPLATEPINS", text)
        self.assertIn("PINPLATE BORE", text)

    def test_shaft_view_names_journal_stub_and_bearing(self):
        text = self.draw("shaft")
        self.assertIn("JOURNAL", text)
        self.assertIn("SHAFT", text)
        self.assertIn("BEARING", text)

    def test_shaft_view_without_torque_answers_with_guidance(self):
        no_torque = parts.build_parts(self.design, None)
        text = self.draw("shaft", parts_dict=no_torque)
        self.assertIn(i18n.t("parts_no_torque", "en"), text)

    def test_assembly_view_names_parts_and_keeps_e_dim(self):
        s = self.parts["shaft"]
        text = self.draw("assembly")
        self.assertIn("JOURNAL", text)
        self.assertIn("BEARING", text)
        self.assertIn("e = {:.2f}".format(s["offset"]), text)

    def test_assembly_view_without_torque_answers_with_guidance(self):
        no_torque = parts.build_parts(self.design, None)
        text = self.draw("assembly", parts_dict=no_torque)
        self.assertIn(i18n.t("parts_no_torque", "en"), text)

    def test_views_translate_to_spanish(self):
        expected = {"ring": "cámara de rodillos",
                    "shaft": "Vista lateral",
                    "assembly": "Corte esquemático"}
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
