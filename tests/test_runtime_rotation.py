from pathlib import Path
import unittest

from pyvizzy.compiler import compile_source
from tests.test_score_round import replay


class RotationTests(unittest.TestCase):
    def test_game_vector_roundtrip(self):
        path = Path(__file__).resolve().parents[1] / "examples/coordinates_world_craft_roundtrip.py"
        xml = compile_source(path.read_text(encoding="utf-8")).program
        props = {"Nav.North": (2, 1, 3), "Nav.CraftRight": (0, -1, 0),
                 "Nav.CraftUp": (1, 0, 0), "Nav.CraftDirection": (0, 0, 1)}
        self.assertEqual(len(xml.findall(".//CraftProperty")), 4)
        output, _ = replay(xml, props)
        self.assertEqual(output, [(-1, 2, 3), (0, 0, 0)] * 5)

    def test_in_place_transpose(self):
        code = """import numpy as np
R=np.array([[1,2,3],[4,5,6],[7,8,9]])
@FlightStart
def main():
    R=R.T
    log(R[1,0])
    log(R[0,1])
"""
        self.assertEqual(replay(compile_source(code).program)[0], [2, 4])

    def test_transform_function(self):
        path = Path(__file__).resolve().parents[1] / "examples/matrix_vector_function_args.py"
        actual, _ = replay(compile_source(path.read_text(encoding="utf-8")).program)
        self.assertEqual(len(actual), 3)
        for observed, reference in zip(actual, [(2, 1, 0), (-1, 2, 0), (2, 1, 0)]):
            for x, y in zip(observed, reference):
                self.assertAlmostEqual(x, y)

    def test_matrix_return_values_are_independent(self):
        path = Path(__file__).resolve().parents[1] / "examples/matrix_return_from_function.py"
        program = compile_source(path.read_text(encoding="utf-8")).program
        actual, _ = replay(program)
        self.assertEqual(len(actual), 2)
        for observed, expected in zip(actual, [(2, 1, 0), (-1, 2, 0)]):
            for x, y in zip(observed, expected):
                self.assertAlmostEqual(x, y)

    def test_three_angles_one_flight(self):
        path = Path(__file__).resolve().parents[1] / "examples/matrix_rotate_by_variable_angle.py"
        actual, _ = replay(compile_source(path.read_text(encoding="utf-8")).program)
        self.assertEqual(actual[::2], [0, 90, 180])
        vectors = actual[1::2]
        expected = [(2, 1, 0), (-1, 2, 0), (-2, -1, 0)]
        self.assertEqual(len(vectors), len(expected))
        for observed, reference in zip(vectors, expected):
            self.assertEqual(len(observed), len(reference))
            for component, target in zip(observed, reference):
                self.assertAlmostEqual(component, target)
