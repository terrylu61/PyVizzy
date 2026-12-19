import ast
import math
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from pyvizzy.compiler import compile_source


CRAFT_DIR = Path(__file__).resolve().parents[1] / "MineCraft" / "YZ-11-L2"


class TestVector:
    def __call__(self, x, y, z):
        return x, y, z

    def x(self, value):
        return value[0]

    def y(self, value):
        return value[1]

    def z(self, value):
        return value[2]


class AutonomousRunwayApproachTests(unittest.TestCase):
    def test_final_brake_fades_before_flare_and_protects_low_approach(self):
        with patch("sys.path", [str(CRAFT_DIR), *sys.path]):
            scope = runpy.run_path(str(CRAFT_DIR / "autonomous_runway_approach.py"))
        demand = scope["final_brake_demand"]
        self.assertEqual(demand(20, 3000, 0, -12), 0.35)
        self.assertAlmostEqual(demand(20, 1200, 0, -12), 0.175)
        for state in [(20, 700, 0, -12), (3, 3000, 0, -12),
                      (20, 3000, 25, -12), (20, 3000, 0, -20)]:
            self.assertEqual(demand(*state), 0)

    def test_pitch_assist_requires_little_time_and_excess_sink_near_runway(self):
        with patch("sys.path", [str(CRAFT_DIR), *sys.path]):
            scope = runpy.run_path(str(CRAFT_DIR / "autonomous_runway_approach.py"))
        assist = scope["flare_pitch_assist"]
        self.assertGreater(assist(43.6, 479, -10.86), 0)
        self.assertEqual(assist(43.6, 800, -15), 0)
        self.assertEqual(assist(60, 479, -10.86), 0)
        self.assertEqual(assist(15, 100, -3), 0)
        self.assertEqual(assist(20, 100, -20), scope["FLARE_EXTRA_MAX_RAD"])

    def test_shallow_westbound_intercept_can_use_full_slope(self):
        with patch("sys.path", [str(CRAFT_DIR), *sys.path]):
            scope = runpy.run_path(str(CRAFT_DIR / "autonomous_runway_approach.py"))
        shortfall = scope["descent_shortfall_m"]
        self.assertEqual(shortfall(80000, 70224, 2602, 9296, 12285, 250), 0)
        self.assertGreater(shortfall(80000, 70224, 2602, 9296, 13000, 250), 0)
        self.assertGreater(shortfall(80000, 70224, 2602, 9296, 12285, 440), 0)
        self.assertGreater(shortfall(80000, 70224, 6000, 9296, 12285, 250), 0)

    def test_final_trim_corrects_low_path_and_stops_at_limits(self):
        with patch("sys.path", [str(CRAFT_DIR), *sys.path]):
            scope = runpy.run_path(str(CRAFT_DIR / "autonomous_runway_approach.py"))
        update = scope["final_sink_trim"]
        trim = 0
        for _ in range(100):
            trim = update(trim, 20, -8, 0.05)
        self.assertAlmostEqual(trim, 1.6)
        self.assertLess(update(trim, -20, -8, 0.05), trim)
        self.assertEqual(update(4, 20, 4, 0.05), 4)
        self.assertEqual(update(-4, -20, -38, 0.05), -4)
        self.assertEqual(update(5, 20, -8, 0.05), 5)

    def test_cardinal_arrivals_join_both_runway_directions_tangentially(self):
        with patch("pyvizzy.vec", TestVector()):
            geometry = runpy.run_path(str(CRAFT_DIR / "runway_route_geometry.py"), init_globals={"np": math})
        choose = geometry["shortest_route"]
        lengths_for = geometry["route_lengths"]
        point = geometry["route_point"]
        wrap = geometry["wrap_angle"]
        radius = 9000
        for east, north, heading in ((3500, -15500, math.pi / 2), (3500, 15500, -math.pi / 2),
                                      (12000, 800, 0), (-12000, 800, math.pi)):
            for gate in ((-10000, 0, 0), (10000, 0, math.pi)):
                with self.subTest(start=(east, north, heading), gate=gate):
                    start = (east, north, heading)
                    route = choose(start, gate, radius)
                    lengths = lengths_for(start, gate, route, radius)
                    self.assertTrue(all(length >= 0 for length in lengths))
                    self.assertAlmostEqual(math.dist(point(start, gate, route, lengths, radius, 0)[:2],
                                                     start[:2]), 0, places=5)
                    for station in (lengths[0], sum(lengths[:2]), sum(lengths)):
                        before = point(start, gate, route, lengths, radius, station - 0.01)
                        after = point(start, gate, route, lengths, radius, station + 0.01)
                        self.assertAlmostEqual(math.dist(before[:2], after[:2]), 0.02, places=5)
                        self.assertAlmostEqual(wrap(after[2] - before[2]), 0, places=5)
                    self.assertAlmostEqual(math.dist(
                        point(start, gate, route, lengths, radius, sum(lengths) - 0.01)[:2],
                        gate[:2]), 0.01, places=5)
        center = (0, radius, 0)
        pose = geometry["circle_pose"](center, math.radians(190), 1, radius)
        self.assertAlmostEqual(geometry["arc_progress"](
            center, pose[0], pose[1], 0, 1, radius, math.radians(175) * radius),
            math.radians(190) * radius)

    def test_flight_program_compiles(self):
        source = CRAFT_DIR / "autonomous_runway_approach.py"
        program = compile_source(source.read_text(encoding="utf-8"), "auto-approach", str(source)).program
        self.assertIsNotNone(program.find(".//Event[@event='FlightStart']"))

    def test_long_route_does_not_time_out_before_the_gate(self):
        with patch("sys.path", [str(CRAFT_DIR), *sys.path]):
            scope = runpy.run_path(str(CRAFT_DIR / "autonomous_runway_approach.py"))
        timeout = scope["route_timeout"]
        self.assertEqual(timeout(55028), 480)
        self.assertGreater(timeout(127519), 480 + (127519 - 124096) / 250)

    def test_combined_telemetry_uses_one_socket_worker_and_one_schema(self):
        compose = runpy.run_path(str(CRAFT_DIR / "build_autonomous_deorbit_landing.py"))["compose"]
        source = compose(CRAFT_DIR)
        program = compile_source(source, "auto-deorbit", str(CRAFT_DIR / "autonomous_deorbit_landing.py")).program
        self.assertEqual(len(program.findall(".//StartSockets")), 1)
        self.assertEqual(len(program.findall(".//SentSockets")), 4)

        functions = {node.name: node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}
        worker_calls = {node.func.id for node in ast.walk(functions["recovery_telemetry_worker"])
                        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
        publishers = ("publish_reentry_telemetry", "approach_publish_telemetry")
        self.assertTrue(set(publishers) <= worker_calls)
        schemas = []
        for publisher in publishers:
            send = next(node for node in ast.walk(functions[publisher]) if isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Name) and node.func.id == "telemetry")
            schemas.append([field.arg for field in send.keywords])
        self.assertEqual(*schemas)

    def test_normal_glide_below_fifty_metres_does_not_abort(self):
        check = runpy.run_path(str(CRAFT_DIR / "runway_route_geometry.py"))["final_abort_reason"]
        # Conditions at the false go-around recorded on the westbound approach.
        self.assertEqual(check(389.8, 49.4, 49.25, 0.1, 0, 188.6, 240, 188, 3113, 45), 0)
        self.assertEqual(check(389.8, 30, 49.25, 0.1, 0, 188.6, 240, 188, 3113, 45), 3)
        self.assertEqual(check(389.8, 49.4, 49.25, 50, 0, 188.6, 240, 188, 3113, 45), 3)
        self.assertEqual(check(-2700, 15, 0, 0.1, 0, 168, 240, 168, 3113, 45), 4)
