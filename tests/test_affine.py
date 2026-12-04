import unittest
from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError
from tests.test_score_round import replay


class AffineTests(unittest.TestCase):
    def test_square_in_place_and_transform_in_place(self):
        source = """T = mat34(1,2,0,3, 0,1,1,4, 1,0,1,5)
p = vec3(1,2,3)
d = vec3(1,2,3)
@FlightStart
def main():
    T = compose(T,T)
    p = transform_point(T,p)
    d = transform_direction(T,d)
"""
        for name in ("p", "d"):
            for index in range(3):
                source += f"    display({name}[{index}])\n"
        # Apply the original map twice as an independent reference.
        def step(v, translation):
            x, y, z = v
            return (x+2*y+3*translation, y+z+4*translation, x+z+5*translation)
        expected = [c for t in (1, 0) for c in step(step((1,2,3), t), t)]
        self.assertEqual(replay(compile_source(source).program)[0], expected)

    def test_wrong_shape(self):
        with self.assertRaisesRegex(CompileError, "shapes"):
            compile_source("p=vec3(0,0,0)\n@FlightStart\ndef main():\n p=compose(p,p)")
