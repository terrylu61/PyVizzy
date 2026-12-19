from pathlib import Path
import unittest

from pyvizzy.compiler import compile_source
from tests.test_score_round import replay


class ControlMathTests(unittest.TestCase):
    def test_filter_and_pid_compiled_for_both_threads(self):
        path = Path(__file__).resolve().parents[1] / "examples/control_math/filter_and_pid.py"
        program = compile_source(path.read_text(encoding="utf-8"), filename=str(path)).program
        for event, sign in enumerate((1, -1)):
            output, _ = replay(program, event_index=event)
            self.assertEqual(len(output), 5)
            filtered, integral, previous = 0, 0, sign
            for observed in output:
                filtered += (sign - filtered) / 6
                error = sign - filtered
                integral += error * 0.1
                expected = error + 0.2 * integral + error - previous
                self.assertAlmostEqual(observed, expected)
                previous = error
