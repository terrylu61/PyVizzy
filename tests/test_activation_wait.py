import unittest
from pathlib import Path

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError


class WaitTests(unittest.TestCase):
    def test_live_condition_inside_wait(self):
        demo = Path(__file__).resolve().parents[1] / "examples/event_wait_for_activation_group.py"
        blocks = compile_source(demo.read_text(encoding="utf8")).program.find("Instructions")
        self.assertEqual([b.tag for b in blocks], ["Event", "LogMessage", "WaitUntil", "LogMessage"])
        self.assertEqual(blocks[2][0].tag, "ActivationGroup")
        self.assertEqual(blocks[2][0][0].get("number"), "1")

    def test_no_eager_predicate(self):
        with self.assertRaisesRegex(CompileError, "reevaluated"):
            compile_source("def ready():\n return True\n@FlightStart\ndef main():\n wait_until(ready())")
