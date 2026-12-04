import unittest

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError
from tests.test_score_round import replay


class RangeTests(unittest.TestCase):
    def test_bounds_snapshot_and_independent_cursor(self):
        program = compile_source("""@FlightStart
def main():
    stop = 3
    for i in range(stop):
        log(i)
        stop = 0
        i = 99
    for i in range(0):
        log(100)
""").program
        self.assertEqual(replay(program)[0], [0, 1, 2])

    def test_nested_break_and_function_calls(self):
        program = compile_source("""def twice(x):
    return x * 2
@FlightStart
def main():
    for i in range(1, 3):
        for j in range(4, 0, -1):
            if j == 3:
                break
            log(twice(j) + i)
    log(i)
""").program
        self.assertEqual(replay(program)[0], [9, 10, 2])

    def test_invalid_step_and_bounds(self):
        for args in ("1, 3, 0", "1, 3, 0.5", "-2.5", "3.5", "1, 3, step"):
            with self.subTest(args=args), self.assertRaises(CompileError):
                compile_source(f"@FlightStart\ndef main():\n    for i in range({args}):\n        log(i)")
