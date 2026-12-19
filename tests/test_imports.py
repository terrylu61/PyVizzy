"""Import validation for the PyVizzy Python subset.

Sibling imports require a real filename, so these tests compile against a
temporary directory and assert the friendly errors added for unsupported
import forms.
"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError


def compile_entry(entry_source, files=None):
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for name, content in (files or {}).items():
            (tmp / name).write_text(content, encoding="utf-8")
        entry = tmp / "main.py"
        entry.write_text(entry_source, encoding="utf-8")
        return compile_source(entry_source, "t", str(entry))


class ImportValidationTests(unittest.TestCase):
    def test_valid_imports_compile(self):
        result = compile_entry(
            "import numpy as np\n"
            "from pyvizzy import FlightStart, log\n"
            "from arithmetic import twice\n"
            "@FlightStart\n"
            "def main():\n"
            "    log(twice(6))\n",
            {"arithmetic.py": "def twice(v):\n    return v * 2\n"},
        )
        self.assertEqual(result.program.tag, "Program")

    def test_package_import_rejected(self):
        with self.assertRaisesRegex(CompileError, "package imports"):
            compile_entry("from pkg.mod import x\n@FlightStart\ndef main():\n    log(1)\n")

    def test_relative_import_rejected(self):
        with self.assertRaisesRegex(CompileError, "relative imports"):
            compile_entry("from .mod import x\n@FlightStart\ndef main():\n    log(1)\n")

    def test_named_alias(self):
        self.assertIsNotNone(
            compile_entry(
                "from arithmetic import twice as t\n@FlightStart\ndef main():\n    log(t(6))\n",
                {"arithmetic.py": "def twice(v):\n    return v * 2\n"},
            ).program.find(".//CustomInstruction")
        )

    def test_plain_import_rejected(self):
        with self.assertRaisesRegex(CompileError, "unsupported import 'csv'"):
            compile_entry("import csv\n@FlightStart\ndef main():\n    log(1)\n")

    def test_star_import_rejected(self):
        with self.assertRaisesRegex(CompileError, "star imports"):
            compile_entry(
                "from arithmetic import *\n@FlightStart\ndef main():\n    log(1)\n",
                {"arithmetic.py": "def twice(v):\n    return v * 2\n"},
            )

    def test_missing_sibling_rejected(self):
        with self.assertRaisesRegex(CompileError, "cannot find sibling module"):
            compile_entry("from missing import x\n@FlightStart\ndef main():\n    log(1)\n")

    def test_helper_importing_helper(self):
        result = (
            compile_entry(
                "from arithmetic import twice\n@FlightStart\ndef main():\n    log(twice(6))\n",
                {
                    "arithmetic.py": "from other import helper\ndef twice(v):\n    return helper(v) * 2\n",
                    "other.py": "def helper(v):\n    return v + 1\n",
                },
            )
        )
        self.assertEqual(len(result.program.findall(".//CustomInstruction")), 2)

    def test_module_namespaces_and_constants(self):
        result = compile_entry(
            "import left as l\nimport right as r\nfrom right import LIMIT\n"
            "value = LIMIT\n@FlightStart\ndef main():\n    log(l.f(value) + r.f(value))\n",
            {"left.py": "def f(x):\n    return x + 1\n",
             "right.py": "LIMIT = 4\ndef f(x):\n    return x * LIMIT\n"},
        )
        self.assertEqual(len(result.program.findall(".//CustomInstruction")), 2)
        self.assertEqual(result.program.find(".//Variables/Variable[@name='value']").get("number"), "4")

    def test_circular_import(self):
        with self.assertRaisesRegex(CompileError, "circular local import"):
            compile_entry("import a\n", {"a.py": "import b\n", "b.py": "import a\n"})


if __name__ == "__main__":
    unittest.main()
