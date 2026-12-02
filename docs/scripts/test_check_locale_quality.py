#!/usr/bin/env python3
"""Tests for check_locale_quality.py: python3 docs/scripts/test_check_locale_quality.py"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_locale_quality import LOCALES_DIR, glossary, lint_message  # noqa: E402
from translations import kept_names  # noqa: E402


def kinds(msgid, msgstr, locale):
    found = lint_message(msgid, msgstr, locale, glossary(LOCALES_DIR, locale), kept_names(LOCALES_DIR), False)
    return {f[0] for f in found}


class Lint(unittest.TestCase):
    def test_wrong_faucet_rendering_is_an_error(self):
        self.assertIn("mistranslation", kinds("Use the faucet.", "蛇口を使います。", "ja"))

    def test_glossary_rendering_passes(self):
        self.assertNotIn("mistranslation", kinds("Use the faucet.", "フォーセットを使います。", "ja"))

    def test_changed_url_is_an_error(self):
        self.assertTrue(kinds("See https://example.org/a now.", "Ver https://example.org/b ahora.", "es")
                        & {"markup", "placeholder"})


if __name__ == "__main__":
    unittest.main()
