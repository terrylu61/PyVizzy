"""Full-surface checks for the PyVizzy Python subset.

The coverage example (examples/feature_coverage.py) exercises every feature
the compiler accepts. These tests (1) prove it still compiles, (2) prove the
generated XML contains one block per feature, and (3) differentially run the
numeric/logic/list/function core through the replay harness and compare the
result against hand-computed Python semantics.
"""

import math
from pathlib import Path
import unittest

from pyvizzy.compiler import compile_source
from tests.test_score_round import replay


COVERAGE = Path(__file__).resolve().parents[1] / "examples" / "feature_coverage.py"

# A replay-safe subset of the language: the replay harness executes arithmetic,
# comparisons (< <= ==), loops, lists, custom functions, game vector helpers,
# NumPy trigonometry, and fixed-shape arrays. It does not execute boolean
# and/or/not, !=, control instructions, or telemetry, so those are covered by
# the structural assertions above and by other test modules.
NUMERIC_CORE = """
import numpy as np
from pyvizzy import FlightStart, log

counter = 0
xs = []

def add(a, b):
    return a + b

def scale(x, k):
    return x * k

@FlightStart
def main():
    # Arithmetic precedence and the + - * / % operators.
    log(2 + 3 * 4)
    log(10 - 4 / 2)
    log(11 % 4)
    log(-(3 + 4))
    # While, aug-assign, comparison, break, and if/else.
    counter = 0
    total = 0
    while counter < 5:
        counter += 1
        if counter == 3:
            break
        total += counter
    log(total)
    log(counter)
    if total <= 3:
        log(100)
    else:
        log(200)
    # range loops in three forms, including a negative step.
    for j in range(3):
        log(j)
    for k in range(10, 0, -2):
        log(k)
    # Lists: append, index, length, pop, clear, and traversal.
    xs.clear()
    xs.append(10)
    xs.append(20)
    xs.append(30)
    log(len(xs))
    log(xs[0])
    first = xs.pop(0)
    log(first)
    log(len(xs))
    running = 0
    for value in xs:
        running += value
    log(running)
    # Custom functions with nested calls.
    log(scale(add(1, 2), 10))
    # Game vector construction and component access.
    v = game.vector(1, 2, 3)
    log(game.x(v))
    log(game.y(v))
    log(game.z(v))
    # NumPy trigonometry.
    log(np.sin(0))
    log(np.cos(0))
    log(np.deg2rad(180))
    # Fixed-shape arrays, matrix multiplication, transpose, and indexing.
    R = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    vec = np.array([1, 2, 3])
    rotated = R @ vec
    log(rotated[0])
    log(rotated[1])
    log(rotated[2])
    Rt = R.T
    back = Rt @ rotated
    log(back[0])
    log(back[1])
    log(back[2])
"""


class FeatureCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.program = compile_source(
            COVERAGE.read_text(encoding="utf-8"),
            "feature_coverage",
            str(COVERAGE),
        ).program

    def find(self, path):
        node = self.program.find(path)
        self.assertIsNotNone(node, path)
        return node

    def test_compiles_to_a_well_formed_program(self):
        self.assertEqual(self.program.tag, "Program")
        self.assertEqual(self.program.get("name"), "feature_coverage")
        self.assertIsNotNone(self.program.find("Variables"))
        self.assertIsNotNone(self.program.find("Expressions"))
        # @FlightStart and @event("FlightStart") both produce FlightStart threads.
        events = self.program.findall("Instructions/Event[@event='FlightStart']")
        self.assertEqual(len(events), 2)
        ids = [n.get("id") for n in self.program.iter() if n.get("id") is not None]
        self.assertEqual(len(ids), len(set(ids)))

    def test_emits_every_instruction_block(self):
        for tag in [
            "SetTarget", "SetTargetHeading", "SetInput", "SetActivationGroup",
            "ActivateStage", "SetTimeMode", "LockNavSphere", "SetVariable",
            "LogMessage", "DisplayMessage", "If", "ElseIf", "While", "Break",
            "CallCustomInstruction", "CustomInstruction", "WaitSeconds",
            "WaitUntil", "SetList", "StartSockets", "SentSockets",
        ]:
            with self.subTest(tag=tag):
                self.find(f".//{tag}")
        # LockNavSphere supports both named indicators and a vector direction.
        self.find(".//LockNavSphere[@style='lock-nav-sphere']")
        self.find(".//LockNavSphere[@style='lock-nav-sphere-vector']")
        # Lists exercise add, remove, and clear.
        for op in ("add", "remove", "clear"):
            with self.subTest(setlist=op):
                self.find(f".//SetList[@op='{op}']")

    def test_emits_every_expression_operator(self):
        for style in ("op-add", "op-sub", "op-mul", "op-div", "op-mod",
                      "op-exp", "op-max", "op-atan-2"):
            with self.subTest(binop=style):
                self.find(f".//BinaryOp[@style='{style}']")
        for style in ("op-eq", "op-lt", "op-lte", "op-gt", "op-gte"):
            with self.subTest(comparison=style):
                self.find(f".//Comparison[@style='{style}']")
        for style in ("op-and", "op-or"):
            with self.subTest(boolop=style):
                self.find(f".//BoolOp[@style='{style}']")
        self.find(".//Not[@style='op-not']")
        # Constants: booleans, numbers, and text.
        self.find(".//Constant[@bool='true']")
        self.find(".//Constant[@bool='false']")
        self.find(".//Constant[@number]")
        self.find(".//Constant[@text]")
        # Variables: global slots and read-only local/parameter slots.
        self.find(".//Variable[@local='false']")
        self.find(".//Variable[@local='true']")
        # Lists, game reads, and vector helpers.
        self.find(".//ListOp[@op='length']")
        self.find(".//ListOp[@op='get']")
        self.find(".//CraftProperty")
        self.find(".//ActivationGroup[@style='activation-group']")
        self.find(".//Planet[@op='radius']")
        self.find(".//VectorOp[@style='vec-op-1']")
        self.find(".//VectorOp[@style='vec-op-2']")
        self.find(".//Vector[@style='vec']")
        self.find(".//MathFunction[@style='op-math']")
        # Text comparison lowers to length + contains.
        self.find(".//StringOp[@style='length']")
        self.find(".//StringOp[@style='contains']")

    def test_numeric_core_matches_python(self):
        output, _ = replay(compile_source(NUMERIC_CORE).program)
        expected = [
            14, 8.0, 3, -7,          # arithmetic and unary minus
            3, 3, 100,               # while / break / aug-assign / if-else
            0, 1, 2,                 # range(3)
            10, 8, 6, 4, 2,          # range(10, 0, -2)
            3, 10, 10, 2, 50,        # list length/index/pop/traversal sum
            30,                      # nested custom function call
            1, 2, 3,                 # vector components
            0.0, 1.0, math.pi,       # NumPy sin/cos/deg2rad
            -2, 1, 3,                # R @ vec
            1, 2, 3,                 # R.T @ (R @ vec) round-trips
        ]
        self.assertEqual(len(output), len(expected))
        for index, (observed, reference) in enumerate(zip(output, expected)):
            with self.subTest(index=index):
                self.assertAlmostEqual(observed, reference)


if __name__ == "__main__":
    unittest.main()
