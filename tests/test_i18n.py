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
            ph_en = set(re.findall(r"{(\w+)}", en))
            ph_es = set(re.findall(r"{(\w+)}", i18n.STRINGS["es"][key]))
            self.assertEqual(ph_en, ph_es, key)
            for ph in ph_en:
                i18n.t(key, "es", **{p: 1 for p in ph_en})  # no KeyError

    def test_fallback_to_english(self):
        self.assertEqual(i18n.t("app_title", "fr"), i18n.STRINGS["en"]["app_title"])

    def test_base_keys_present(self):
        for key in ("app_title", "field_ratio", "legend_fixed", "error_input"):
            self.assertIn(key, i18n.STRINGS["en"])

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


if __name__ == "__main__":
    unittest.main()
