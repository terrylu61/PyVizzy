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

    def test_rejects_invalid_shapes(self):
        for body in ["x = np.array([[1],[2,3]])", "x = np.array([])",
                     "a = np.array([[1,2]])\nb = a @ a",
                     "a = np.array([[1,2]])\nlog(a[0,2])"]:
            with self.subTest(body=body), self.assertRaises(CompileError):
                run(body)
