"""The two binding-window languages must stay in step."""

import ast
import re
import unittest
from pathlib import Path

from pyvizzy import ui_text

BINDINGS = Path(__file__).resolve().parents[1] / "pyvizzy" / "bindings.py"


def placeholders(template):
    return set(re.findall(r"\{(\w+)\}", template))


class BindingTextTests(unittest.TestCase):
    def test_each_language_has_the_same_keys(self):
        self.assertEqual(set(ui_text.TEXTS["en"]), set(ui_text.TEXTS["zh"]))

    def test_no_text_is_empty(self):
        for language, table in ui_text.TEXTS.items():
            for key, value in table.items():
                self.assertTrue(value.strip(), f"{language}/{key}")

    def test_placeholders_match_between_languages(self):
        for key, english in ui_text.TEXTS["en"].items():
            self.assertEqual(placeholders(english),
                             placeholders(ui_text.TEXTS["zh"][key]), key)

    def test_templates_accept_their_arguments(self):
        for language in ui_text.LANGUAGES:
            table = ui_text.TEXTS[language]
            table["status_bound"].format(name="a.py", pid="0")
            table["status_written"].format(name="a.py", craft="c.xml", pid="0")
            table["replace_text"].format(pid="0", key="a.py", name="b.py")

    def test_explicit_language_wins(self):
        for language in ui_text.LANGUAGES:
            self.assertEqual(ui_text.resolve(language), language)

    def test_auto_resolves_to_a_supported_language(self):
        self.assertIn(ui_text.resolve("auto"), ui_text.LANGUAGES)
        self.assertIn(ui_text.resolve("nonsense"), ui_text.LANGUAGES)

    def test_window_uses_only_known_keys(self):
        tree = ast.parse(BINDINGS.read_text(encoding="utf-8"))
        used = {
            node.slice.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Subscript)
            and isinstance(node.value, ast.Name)
            and node.value.id == "s"
            and isinstance(node.slice, ast.Constant)
            and isinstance(node.slice.value, str)
        }
        self.assertTrue(used)
        self.assertEqual(used - set(ui_text.TEXTS["en"]), set())


if __name__ == "__main__":
    unittest.main()
