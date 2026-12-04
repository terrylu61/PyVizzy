import tempfile
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError


SOURCE = """
from pyvizzy import *
counter = 0
elapsed = 0.0

@event("FlightStart")
def main():
    global counter, elapsed
    while counter < 3:
        elapsed = game.frame_delta_time + 0.1
        if elapsed >= 1:
            counter += 1
            display(counter)
        else:
            wait(0.02)
"""


class CompilerTests(unittest.TestCase):
    def setUp(self):
        self.compilation = compile_source(SOURCE, "Counter")
        self.root = self.compilation.program

    def test_program_shape_and_unique_ids(self):
        self.assertEqual(self.root.tag, "Program")
        self.assertEqual(self.root.get("name"), "Counter")
        self.assertIsNotNone(self.root.find("Variables"))
        self.assertIsNotNone(self.root.find("Instructions/Event[@event='FlightStart']"))
        self.assertIsNotNone(self.root.find(".//While"))
        self.assertIsNotNone(self.root.find(".//If"))
        self.assertIsNotNone(self.root.find(".//ElseIf[@style='else']"))
        self.assertIsNotNone(self.root.find(".//DisplayMessage"))
        self.assertIsNotNone(self.root.find(".//WaitSeconds"))
        ids = [node.get("id") for node in self.root.iter() if node.get("id")]
        self.assertEqual(len(ids), len(set(ids)))

    def test_arithmetic_comparison_and_game_property(self):
        self.assertIsNotNone(self.root.find(".//BinaryOp[@style='op-add']"))
        self.assertIsNotNone(self.root.find(".//Comparison[@style='op-lt']"))
        prop = self.root.find(".//CraftProperty[@property='Time.FrameDeltaTime']")
        self.assertIsNotNone(prop)
        self.assertEqual(prop.get("style"), "prop-time")

    def test_short_flightstart_decorator_and_time_alias(self):
        source = "x = 0\n@FlightStart\ndef main():\n    x = time()\n"
        root = compile_source(source).program
        self.assertIsNotNone(root.find(".//CraftProperty[@property='Time.TimeSinceLaunch']"))
        root_with_call = compile_source("x = 0\n@FlightStart()\ndef main():\n    x = time()\n").program
        self.assertIsNotNone(root_with_call.find(".//Event[@event='FlightStart']"))

    def test_native_boolean_power_and_not_equal_spellings(self):
        source = "x=2\n@FlightStart\ndef main():\n    while x != 4 and True:\n        x = x ** 2\n"
        root = compile_source(source).program
        self.assertIsNotNone(root.find(".//BoolOp[@style='op-and']"))
        self.assertIsNotNone(root.find(".//Not[@style='op-not']/Comparison[@style='op-eq']"))
        self.assertIsNotNone(root.find(".//Constant[@style='true'][@bool='true']"))
        self.assertIsNotNone(root.find(".//BinaryOp[@style='op-exp']"))

    def test_output_has_utf8_bom(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "program.xml"
            self.compilation.write(path)
            self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertEqual(ET.parse(path).getroot().tag, "Program")

    def test_unsupported_python_has_location(self):
        with self.assertRaisesRegex(CompileError, r"line 4:5: unsupported statement: For"):
            compile_source("x=0\n@FlightStart\ndef main():\n    for i in (1, 2): pass\n")


if __name__ == "__main__":
    unittest.main()

