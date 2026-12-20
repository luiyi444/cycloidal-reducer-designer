"""Tests of the translation table and its mechanism."""
import unittest

import i18n


class TestI18n(unittest.TestCase):
    def test_parity_en_es(self):
        self.assertEqual(set(i18n.STRINGS["en"]), set(i18n.STRINGS["es"]))

    def test_no_empty_values(self):
        for lang, table in i18n.STRINGS.items():
            for key, value in table.items():
                self.assertTrue(value.strip(), f"{lang}:{key}")

    def test_placeholders_match_and_format(self):
        import re
        for key, en in i18n.STRINGS["en"].items():
            ph_en = set(re.findall(r"{(\w+)(?::[^}]*)?}", en))
            ph_es = set(re.findall(r"{(\w+)(?::[^}]*)?}", i18n.STRINGS["es"][key]))
            self.assertEqual(ph_en, ph_es, key)
            for ph in ph_en:
                i18n.t(key, "es", **{p: 1 for p in ph_en})  # no KeyError

    def test_fallback_to_english(self):
        self.assertEqual(i18n.t("app_title", "fr"), i18n.STRINGS["en"]["app_title"])

    def test_base_keys_present(self):
        for key in ("app_title", "field_ratio", "legend_fixed", "error_input"):
            self.assertIn(key, i18n.STRINGS["en"])

    def test_scale_and_param_info_keys(self):
        for key in ("field_scale", "param_info_title", "param_info_body",
                    "ring_diameter_line"):
            self.assertIn(key, i18n.STRINGS["en"], key)
            self.assertIn(key, i18n.STRINGS["es"], key)
        for lang in ("en", "es"):
            self.assertIn("0.5", i18n.t("param_info_body", lang))
        line = i18n.t("ring_diameter_line", "en", env_d=60.0, bore_d=54.0)
        self.assertIn("60", line)

    def test_bearing_keys_exist_and_format(self):
        keys = ("field_bearings", "bearing_seat_eccentric",
                "bearing_seat_output", "field_bearing_id",
                "field_bearing_od", "check_bearing_fit",
                "guidance_bearing_fit", "check_bushing_clear",
                "guidance_bushing_clear", "check_bushing_fit",
                "guidance_bushing_fit")
        for key in keys:
            self.assertIn(key, i18n.STRINGS["en"], key)
            self.assertIn(key, i18n.STRINGS["es"], key)
        for lang in ("en", "es"):
            self.assertIn("24", i18n.t("guidance_bearing_fit", lang,
                                       d_od=24.0, d_bore=14.42))
        self.assertIn("rodamiento",
                      i18n.t("param_info_body", "es").lower())
        self.assertIn("bearing", i18n.t("param_info_body", "en").lower())

    def test_rv_guide_keys_exist_and_format(self):
        for lang in ("en", "es"):
            title = i18n.t("rv_guide_title", lang)
            body = i18n.t("rv_guide_body", lang)
            self.assertTrue(title)
            self.assertIn("i1", body)
            row = i18n.t("front_table_row", lang, zs=28, zpp=17, zr=62,
                         m="1.50", i1="3.214", dext="96.8")
            self.assertIn("28", row)
        for key in ("section_schematic", "front_table_title"):
            self.assertIn(key, i18n.STRINGS["en"])
            self.assertIn(key, i18n.STRINGS["es"])

    def test_parts_keys_exist_and_format(self):
        keys = ("section_parts", "part_disc", "part_ring", "part_carrier",
                "part_shaft", "part_all", "parts_no_torque",
                "parts_shaft_line", "parts_carrier_line", "parts_ring_line",
                "parts_coupling_title", "coupling_bore", "coupling_bearing",
                "coupling_journal", "coupling_stub", "field_torque",
                "field_reserve", "check_bore_fit", "check_journal_covers",
                "check_journal_torsion", "guidance_bore_fit",
                "guidance_journal_small", "guidance_journal_torsion",
                "part_pinplate", "parts_pinplate_line")
        for key in keys:
            self.assertIn(key, i18n.STRINGS["en"], key)
            self.assertIn(key, i18n.STRINGS["es"], key)
        shaft_line = i18n.t("parts_shaft_line", "es", d_in=18.53, d_ecc=11.81,
                            e=2.40, t=11.8)
        self.assertIn("18.53", shaft_line)
        bearing = i18n.t("coupling_bearing", "en", idd=11.81, od=14.81, w=11.81)
        self.assertIn("11.81", bearing)
        stub = i18n.t("coupling_stub", "es", d=18.53, l=27.79)
        self.assertIn("27.79", stub)
        bore = i18n.t("coupling_bore", "en", d=14.81, r=7.40)
        self.assertIn("7.4", bore)
        guidance = i18n.t("guidance_bore_fit", "es", d_bore=14.81, d_ecc=18.53)
        self.assertTrue(guidance.strip())
        line = i18n.t("parts_pinplate_line", "en", plate_r=58.4, bore_r=19.62,
                      z=26, pin_r=2.4, pcd=50.0)
        self.assertIn("58.40", line)


if __name__ == "__main__":
    unittest.main()
