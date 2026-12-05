import tempfile
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError
from pyvizzy.queries import PYTHON_QUERY_NAMES, QUERIES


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

    def test_grouped_game_properties_share_vizzy_queries(self):
        cases = (
            ("Time.TimeSinceLaunch", "prop-time", "time.time_since_launch", "time_since_launch"),
            ("Altitude.AGL", "prop-altitude", "altitude.agl", "altitude_agl"),
            ("Performance.Mass", "prop-performance", "performance.mass", "mass"),
            ("Vel.VerticalSurfaceVelocity", "prop-velocity",
             "vel.vertical_surface_velocity", "vertical_velocity"),
            ("Orbit.Planet", "prop-name", "orbit.planet", "planet"),
            ("Input.Pitch", "prop-input", "input.pitch", None),
            ("Nav.Pitch", "prop-nav", "nav.pitch", None),
        )
        for name, style, grouped, flat in cases:
            expressions = [f"game.{grouped}", f"game.read({name!r})"]
            if flat is not None:
                expressions.append(f"game.{flat}")
            for expression in expressions:
                with self.subTest(expression=expression):
                    source = f"@FlightStart\ndef main():\n    log({expression})\n"
                    block = compile_source(source).program.find(".//CraftProperty")
                    self.assertIsNotNone(block)
                    self.assertEqual(block.get("property"), name)
                    self.assertEqual(block.get("style"), style)

    def test_short_flightstart_decorator_and_time_alias(self):
        source = "x = 0\n@FlightStart\ndef main():\n    x = time()\n"
        root = compile_source(source).program
        self.assertIsNotNone(root.find(".//CraftProperty[@property='Time.TimeSinceLaunch']"))
        root_with_call = compile_source("x = 0\n@FlightStart()\ndef main():\n    x = time()\n").program
        self.assertIsNotNone(root_with_call.find(".//Event[@event='FlightStart']"))

    def test_python_query_names_emit_the_same_xml_as_game_read(self):
        self.assertEqual(set(PYTHON_QUERY_NAMES.values()), set(QUERIES))
        for name, original in PYTHON_QUERY_NAMES.items():
            args = ["1"] * QUERIES[original][2]
            direct = f"{name}({', '.join(args)})" if args else name
            legacy = f"game.read({', '.join([repr(original), *args])})"
            template = "@FlightStart\ndef main():\n    log({})\n"
            with self.subTest(name=name):
                self.assertEqual(compile_source(template.format(direct)).to_xml(),
                                 compile_source(template.format(legacy)).to_xml())

    def test_query_names_require_property_or_call_syntax(self):
        for expression in ("Input.Throttle()", "Part.Mass", "Part.Mass()", "Raycast(1)", "Part.Mass(part=0)"):
            with self.subTest(expression=expression), self.assertRaises(CompileError):
                compile_source(f"@FlightStart\ndef main():\n    log({expression})\n")

    def test_short_vector_and_numpy_exp_names_emit_the_same_xml(self):
        template = "import numpy as np\n@FlightStart\ndef main():\n    log({})\n"
        pairs = (
            ("vec(1, 2, 3)", "game.vector(1, 2, 3)"),
            ("vec.x(vec(1, 2, 3))", "game.x(game.vector(1, 2, 3))"),
            ("vec.y(vec(1, 2, 3))", "game.y(game.vector(1, 2, 3))"),
            ("vec.z(vec(1, 2, 3))", "game.z(game.vector(1, 2, 3))"),
            ("vec.dot(vec(1, 2, 3), vec(4, 5, 6))",
             "game.dot(game.vector(1, 2, 3), game.vector(4, 5, 6))"),
            ("np.exp(2)", "game.exp(2)"),
        )
        for direct, legacy in pairs:
            with self.subTest(direct=direct):
                self.assertEqual(compile_source(template.format(direct)).to_xml(),
                                 compile_source(template.format(legacy)).to_xml())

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

