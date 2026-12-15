"""Theme module: Clay tokens from DESIGN.md and font resolution."""
import unittest

import theme


class TestTheme(unittest.TestCase):
    def test_tokens_match_design_md(self):
        self.assertEqual(theme.COLORS["primary"], "#9b6f58")
        self.assertEqual(theme.COLORS["primary_strong"], "#5f4639")
        self.assertEqual(theme.COLORS["primary_soft"], "#e8ccb8")
        self.assertEqual(theme.COLORS["surface"], "#fff5e8")
        self.assertEqual(theme.COLORS["surface_muted"], "#f3dfcc")
        self.assertEqual(theme.COLORS["text"], "#3f2f2a")
        self.assertEqual(theme.COLORS["border"], "#7c5d4c")
        self.assertEqual(theme.COLORS["success"], "#16A34A")
        self.assertEqual(theme.COLORS["danger"], "#DC2626")

    def test_resolve_font_picks_first_available(self):
        self.assertEqual(theme.resolve_font_family(
            ["Libre Baskerville", "Georgia"], {"Georgia", "Arial"}), "Georgia")
        self.assertEqual(theme.resolve_font_family(
            ["Libre Baskerville", "Georgia"],
            {"Libre Baskerville", "Georgia"}), "Libre Baskerville")
        # ninguno disponible: cae al ultimo candidato
        self.assertEqual(theme.resolve_font_family(
            ["Libre Baskerville", "Georgia"], {"Arial"}), "Georgia")

    def test_serif_and_mono_return_positive_sizes(self):
        fam = theme.resolve_font_family(["Georgia"], {"Georgia"})
        f = theme.serif(10, "bold")
        self.assertEqual(f[0], fam)
        self.assertGreater(f[1], 0)
        m = theme.mono(10)
        self.assertGreater(m[1], 0)

    def test_resolved_families_are_nonempty(self):
        self.assertTrue(theme.SERIF_FAMILY)
        self.assertTrue(theme.MONO_FAMILY)


if __name__ == "__main__":
    unittest.main()
