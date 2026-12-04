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

    def test_alias_rejected(self):
        with self.assertRaisesRegex(CompileError, "without aliases"):
            compile_entry(
                "from arithmetic import twice as t\n@FlightStart\ndef main():\n    log(t(6))\n",
                {"arithmetic.py": "def twice(v):\n    return v * 2\n"},
            )

    def test_plain_import_rejected(self):
        with self.assertRaisesRegex(CompileError, "unsupported import 'csv'"):
            compile_entry("import csv\n@FlightStart\ndef main():\n    log(1)\n")

    def test_star_import_rejected(self):
        with self.assertRaisesRegex(CompileError, "without aliases"):
            compile_entry(
                "from arithmetic import *\n@FlightStart\ndef main():\n    log(1)\n",
                {"arithmetic.py": "def twice(v):\n    return v * 2\n"},
            )

    def test_missing_sibling_rejected(self):
        with self.assertRaisesRegex(CompileError, "cannot find sibling module"):
            compile_entry("from missing import x\n@FlightStart\ndef main():\n    log(1)\n")

    def test_helper_importing_helper_rejected(self):
        with self.assertRaisesRegex(CompileError, "helper files support functions"):
            compile_entry(
                "from arithmetic import twice\n@FlightStart\ndef main():\n    log(twice(6))\n",
                {
                    "arithmetic.py": "from other import helper\ndef twice(v):\n    return helper(v) * 2\n",
                    "other.py": "def helper(v):\n    return v + 1\n",
                },
            )


if __name__ == "__main__":
    unittest.main()
