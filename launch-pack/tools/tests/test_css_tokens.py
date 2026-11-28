"""Every CSS custom property a theme reads without a fallback must be defined."""

from pathlib import Path
import re
import unittest

from marketplace_designs import DESIGNS
from marketplace_native import contrast, on_colour

TOOLS = Path(__file__).resolve().parents[1]
SHARED = [TOOLS / "theme-source/assets/base.css", TOOLS / "shop-commerce/assets/shop-commerce.css",
          TOOLS / "marketplace.css"]
DEFINITION = re.compile(r"(--[\w-]+)\s*:")
USE_WITHOUT_FALLBACK = re.compile(r"var\((--[\w-]+)\s*\)")


class CssTokenTest(unittest.TestCase):
    def test_shared_tokens_are_defined_for_every_theme(self):
        from marketplace_native import style
        shared = "\n".join(path.read_text(encoding="utf-8") for path in SHARED)
        for slug, spec in DESIGNS.items():
            with self.subTest(theme=slug):
                css = shared + "\n" + style(slug, spec)
                defined = set(DEFINITION.findall(css))
                missing = sorted(set(USE_WITHOUT_FALLBACK.findall(css)) - defined)
                self.assertEqual(missing, [], f"{slug} reads undefined CSS tokens")

    def test_button_text_meets_wcag_aa(self):
        for slug, spec in DESIGNS.items():
            action = spec["colors"][2]
            with self.subTest(theme=slug):
                self.assertGreaterEqual(contrast(on_colour(action), action), 4.5)


if __name__ == "__main__":
    unittest.main()
