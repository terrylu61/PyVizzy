from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError


class EventLocalTests(unittest.TestCase):
    def test_private_and_shared_slots(self):
        root = compile_source("""airborne = False
@FlightStart
def first():
    height = game.altitude_agl
    airborne = height > 10
@FlightStart
def second():
    height = 3
    log(height)
    log(airborne)
""").program
        first, second = root.findall("Instructions")
        a = first.find("SetVariable")[0].get("variableName")
        b = second.find("SetVariable")[0].get("variableName")
        self.assertNotEqual(a, b)
        self.assertEqual(first.findall("SetVariable")[1][0].get("variableName"), "airborne")
        self.assertIn("airborne", [v.get("variableName") for v in second.iter("Variable")])

    def test_conditional_assignment(self):
        with self.assertRaisesRegex(CompileError, "line 5:9: local 'h' may be read before assignment"):
            compile_source("@FlightStart\ndef start():\n    if True:\n        h = 0\n    log(h)")

    def test_imported_error_location(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "score.py"
            path.write_text("def score():\n    return misspelled\n")
            with self.assertRaises(CompileError) as ctx:
                compile_source("from score import score\n@FlightStart\ndef start():\n    log(score())",
                               filename=str(path.with_name("main.py")))
            reported_path, _, message = str(ctx.exception).partition(":2:12: ")
            self.assertEqual(Path(reported_path), path)
            self.assertEqual(message, "unknown variable 'misspelled'")
