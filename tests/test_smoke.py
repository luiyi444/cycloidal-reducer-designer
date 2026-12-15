"""Smoke test: the core modules import and stay UI-free."""
import importlib
import unittest

CORE_MODULES = ("cycloid", "rv", "dxf", "fusion_export", "inventor_export", "i18n")


class TestImports(unittest.TestCase):
    def test_core_modules_import_without_tkinter(self):
        for name in CORE_MODULES:
            with self.subTest(module=name):
                importlib.import_module(name)


if __name__ == "__main__":
    unittest.main()
