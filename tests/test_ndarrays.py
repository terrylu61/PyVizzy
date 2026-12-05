import unittest
from pathlib import Path

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError
from tests.test_score_round import replay


def run(body, declarations=""):
    source = "import numpy as np\n" + declarations + "\n@FlightStart\ndef main():\n"
    source += "\n".join("    " + line for line in body.splitlines())
    return replay(compile_source(source).program)[0]


class ArrayTests(unittest.TestCase):
    def test_batch_vector(self):
        example = Path(__file__).resolve().parents[1] / "examples/matrix_batched_product.py"
        self.assertEqual(replay(compile_source(example.read_text()).program)[0], [4, 5, 6, 8])

    def test_rectangular_function_and_dot(self):
        body = """a = np.array([[1,2,3,4],[5,6,7,8]])
transposed = a.T
b = multiply(transposed, a)
log(b[3,3])
p = np.array([1,2,3,4])
v = p @ b
d = v @ p
log(d)"""
        self.assertEqual(run(body, "def multiply(x,y):\n    return x @ y"), [80, 5800])

    def test_batch_broadcast_and_axis_reversal(self):
        body = """a = np.array([[[[2]]],[[[3]]]])
b = np.array([[[4]],[[5]],[[6]]])
c = a @ b
t = c.T
log(c[1,2,0,0])
log(t[0,0,-1,-1])"""
        self.assertEqual(run(body), [18,18])

    def test_stack_native_vectors_and_array_rows(self):
        body = """right = Nav.CraftRight
up = vec(0, 0, 1)
forward = np.array([0, -1, 0])
rotation = np.array([right, up, forward])
north = np.array([2, 3, 4])
local = rotation @ north
log(local)"""
        source = "import numpy as np\n@FlightStart\ndef main():\n"
        source += "\n".join("    " + line for line in body.splitlines())
        program = compile_source(source).program
        self.assertEqual(replay(program, {"Nav.CraftRight": (1, 0, 0)})[0], [(2, 4, -3)])
        self.assertEqual(len(program.findall(".//CraftProperty[@property='Nav.CraftRight']")), 1)
        self.assertIsNotNone(program.find(".//LogMessage/Vector[@style='vec']"))

    def test_logging_other_array_shapes_requires_components(self):
        with self.assertRaisesRegex(CompileError, r"shape is \(3,\)"):
            run("matrix = np.array([[1, 2, 3]])\nlog(matrix)")

    def test_log_an_array_returned_by_a_function(self):
        source = """import numpy as np
from pyvizzy import FlightStart, log, vec

def combine(left):
    return np.array(vec(1, 2, left))

@FlightStart
def main():
    log(combine(3))
    saved = combine(4)
    log(combine(5))
    log(saved)
    log(np.cos(0))
"""
        self.assertEqual(replay(compile_source(source).program)[0],
                         [(1, 2, 3), (1, 2, 5), (1, 2, 4), 1])

    def test_array_subtraction_broadcasts_and_supports_in_place_assignment(self):
        body = """matrix = np.array([[6, 4, 2], [9, 7, 5]])
row = np.array([1, 2, 3])
matrix = matrix - row
log(matrix[0, 2])
log(matrix[1, 0])
log(row - np_row)"""
        self.assertEqual(run(body, "np_row = np.array([3, 2, 1])"), [-1, 8, (-2, 0, 2)])

    def test_stacking_preserves_explicit_column_dimensions(self):
        body = """right = vec(1, 2, 3)
up = vec(4, 5, 6)
forward = vec(7, 8, 9)
vectors = np.array([[right], [up], [forward]])
column = np.array([[1], [2], [3]])
log(vectors[2, 0, 1])
log(column[2, 0])"""
        self.assertEqual(run(body), [8, 3])

    def test_rejects_invalid_shapes(self):
        for body in ["x = np.array([[1],[2,3]])", "x = np.array([])",
                     "x = np.array([vec(1,2,3), 4])",
                     "a = np.array([1, 2])\nb = np.array([1, 2, 3])\nc = a - b",
                     "a = np.array([[1,2]])\nb = a @ a",
                     "a = np.array([[1,2]])\nlog(a[0,2])"]:
            with self.subTest(body=body), self.assertRaises(CompileError):
                run(body)
