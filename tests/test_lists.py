from pathlib import Path
import unittest

from pyvizzy.compiler import compile_source
from tests.test_score_round import replay


class ListTests(unittest.TestCase):
    def test_rolling_window(self):
        class Sensor(dict):
            def __getitem__(self, key):
                return next(readings)
        readings = iter(range(1, 7))
        path = Path(__file__).resolve().parents[1] / "examples/list_rolling_mean_altitude.py"
        source = path.read_text().replace("while True:", "for _ in range(6):")
        output, state = replay(compile_source(source).program, Sensor())
        self.assertEqual(state["samples"], [2, 3, 4, 5, 6])
        self.assertEqual(output[1::2], [3, 4])

    def test_pop_returns_removed_item(self):
        code = "xs=[]\nv=0\n@FlightStart\ndef main():\n xs.append(7)\n xs.append(9)\n v=xs.pop(0)\n log(v)\n log(xs[0])"
        self.assertEqual(replay(compile_source(code).program)[0], [7, 9])

    def test_altitude_average(self):
        class Sensor(dict):
            readings = iter([10, 30, 0, 15, 5])

            def __getitem__(self, key):
                assert key == "Altitude.AGL"
                return next(self.readings)

        path = Path(__file__).resolve().parents[1] / "examples/list_mean_altitude.py"
        output, _ = replay(compile_source(path.read_text()).program, Sensor())
        self.assertEqual(output, ["AGL samples (m)", 10, 30, 0, 15, 5, "Mean AGL (m)", 12])
