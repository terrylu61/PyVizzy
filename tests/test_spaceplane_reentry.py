import ast
import math
import unittest
from dataclasses import replace
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace


planner = import_module("MineCraft.YZ-11-L2.reentry_planner")
FLIGHT_SOURCE = Path(__file__).resolve().parents[1] / "MineCraft" / "YZ-11-L2" / "reentry_aoa_probe.py"
PREDICTION_SOURCE = FLIGHT_SOURCE.with_name("deorbit_prediction.py")


class DeorbitWindowTests(unittest.TestCase):
    def test_skip_bank_requires_excess_lift_and_nose_down_demand(self):
        tree = ast.parse(FLIGHT_SOURCE.read_text(encoding="utf-8"))
        tree.body = [node for node in tree.body
                     if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                     or isinstance(node, ast.FunctionDef) and node.name == "skip_bank_magnitude"]
        scope = {"limit": lambda x, low, high: min(high, max(low, x))}
        exec(compile(tree, str(FLIGHT_SOURCE), "exec"), scope)
        bank = scope["skip_bank_magnitude"]
        self.assertEqual(bank(0.95, 19, 165), 45)
        self.assertEqual(bank(0.95, 14, 50), 30)
        self.assertEqual(bank(0.95, 14, -5), 0)
        self.assertEqual(bank(0.95, 3, 80), 0)
        self.assertEqual(bank(-0.95, 14, 80), 0)

    def test_brake_hold_matches_recorded_deceleration_and_lift(self):
        tree = ast.parse(PREDICTION_SOURCE.read_text(encoding="utf-8"))
        tree.body = [node for node in tree.body
                     if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                     or isinstance(node, ast.FunctionDef) and node.name == "hold_lift_area"]
        scope = {"limit": lambda x, low, high: min(high, max(low, x))}
        exec(compile(tree, str(PREDICTION_SOURCE), "exec"), scope)
        lift = scope["hold_lift_area"]
        # 23:22 flight, level hold near 19.7 km.
        pressure_per_mass = 28362.12 / 382168.59
        self.assertAlmostEqual(pressure_per_mass * scope["HOLD_DRAG_AREA_M2"], 1.19, delta=0.05)
        self.assertAlmostEqual(pressure_per_mass * lift(694.56, 13.85), 9.29, delta=1.2)
        self.assertEqual(lift(550, 14), lift(600, 14))
        self.assertEqual(lift(950, 45), lift(950, 25))

    def test_brake_hold_and_handoff_are_independent_of_glide_start(self):
        scope = {}
        tree = ast.parse(PREDICTION_SOURCE.read_text(encoding="utf-8"))
        tree.body = [node for node in tree.body
                     if isinstance(node, ast.Assign) and isinstance(node.value, (ast.Constant, ast.UnaryOp))
                     or isinstance(node, ast.FunctionDef) and node.name in ("needs_brake_hold", "handoff_speed_ready")]
        exec(compile(tree, str(PREDICTION_SOURCE), "exec"), scope)
        hold = scope["needs_brake_hold"]
        ready = scope["handoff_speed_ready"]
        self.assertEqual(scope["GLIDE_START_SPEED_MPS"], 1000)
        self.assertFalse(hold(21000, 868, False))
        self.assertTrue(hold(19750, 868, False))
        self.assertTrue(hold(20100, 601, True))
        self.assertFalse(ready(601, False))
        self.assertFalse(ready(600, True))
        self.assertFalse(hold(19750, 600, True))
        self.assertTrue(ready(600, False))
        scope["HANDOFF_SPEED_MPS"] = 550
        self.assertFalse(hold(19750, 580, False))
        self.assertFalse(ready(580, False))

    def test_glide_sink_correction_near_handoff(self):
        tree = ast.parse(PREDICTION_SOURCE.read_text(encoding="utf-8"))
        tree.body = [node for node in tree.body
                     if isinstance(node, ast.Assign) and isinstance(node.value, (ast.Constant, ast.UnaryOp))
                     or isinstance(node, ast.FunctionDef) and node.name == "glide_sink_correction"]
        scope = {"limit": lambda x, low, high: min(high, max(low, x))}
        exec(compile(tree, str(PREDICTION_SOURCE), "exec"), scope)
        correction = scope["glide_sink_correction"]
        self.assertEqual(correction(25000, -217), 0)
        self.assertEqual(correction(20000, -50), 0)
        self.assertEqual(correction(20000, 90), 0)
        self.assertAlmostEqual(correction(22500, -100), 2.5)
        self.assertEqual(correction(19750, -217), 10)

    def test_transition_accepts_inbound_shortfall_only(self):
        scope = {}
        for path in (PREDICTION_SOURCE, FLIGHT_SOURCE, FLIGHT_SOURCE.with_name("recovery_transition.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            tree.body = [node for node in tree.body
                         if isinstance(node, ast.Assign) and isinstance(node.value, (ast.Constant, ast.UnaryOp))
                         or isinstance(node, ast.FunctionDef) and node.name == "transition_in_range"]
            exec(compile(tree, str(path), "exec"), scope)
        accepts = scope["transition_in_range"]
        east = math.radians(-124.11 - scope["RUNWAY_LON_DEG"]) * scope["DROO_RADIUS_M"]
        north = math.radians(7.41 - scope["RUNWAY_LAT_DEG"]) * scope["DROO_RADIUS_M"]
        distance_sq = east ** 2 + north ** 2
        dot = east * -536.85 + north * -648.87
        self.assertTrue(accepts(distance_sq, dot))
        self.assertFalse(accepts(distance_sq, -dot))
        self.assertFalse(accepts(distance_sq, 0))
        self.assertTrue(accepts(200000 ** 2, -dot))
        self.assertTrue(accepts(230000 ** 2, dot))
        self.assertFalse(accepts(230001 ** 2, dot))

    def test_guidance_fades_and_rejects_previous_pass(self):
        tree = ast.parse(FLIGHT_SOURCE.read_text(encoding="utf-8"))
        tree.body = [node for node in tree.body
                     if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                     or isinstance(node, ast.FunctionDef) and node.name == "guidance_weight"]
        scope = {"limit": lambda x, low, high: min(high, max(low, x))}
        exec(compile(tree, str(FLIGHT_SOURCE), "exec"), scope)
        weight = scope["guidance_weight"]
        self.assertEqual(weight(32, 1, 1), 1)
        self.assertAlmostEqual(weight(52.5, 2, 2), 0.5)
        for age in (-1, 65, 80):
            self.assertEqual(weight(age, 2, 2), 0)
        self.assertEqual(weight(3, 1, 2), 0)

    def test_range_guidance_rejects_unreliable_predictions_and_limits_trim(self):
        tree = ast.parse(PREDICTION_SOURCE.read_text(encoding="utf-8"))
        tree.body = [node for node in tree.body
                     if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                     or isinstance(node, ast.FunctionDef) and node.name == "range_guidance"]
        class Vector:
            def __call__(self, *values):
                return values

            length = staticmethod(abs)
            dot = staticmethod(lambda a, b: 0)
            y = staticmethod(lambda value: value[1])

        scope = {"vec": Vector(), "limit": lambda x, low, high: min(high, max(low, x)),
                 "along_track_error": lambda *args: args[-1][0]}
        exec(compile(tree, str(PREDICTION_SOURCE), "exec"), scope)
        for error, response, duration, expected in (
                (50000, -10000, 100, 2), (-50000, -10000, 100, -2),
                (5000, -10000, 100, 0), (50000, 10000, 100, 0),
                (50000, -1000, 100, 0), (50000, -10000, 0, 0)):
            with self.subTest(error=error, response=response, duration=duration):
                scope["propagate_handoff"] = lambda *args: (error + response * args[-1], duration, 0)
                result = scope["range_guidance"](1, 3000, 1, 1, 200000, 0)
                self.assertEqual(result[2], expected)

    def test_earliest_reachable_orbit_wins_over_later_lower_error(self):
        tree = ast.parse(PREDICTION_SOURCE.read_text(encoding="utf-8"))
        tree.body = [node for node in tree.body
                     if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                     or isinstance(node, ast.FunctionDef)
                     and node.name in ("search_deorbit_window", "window_score")]
        scope = {
            "limit": lambda value, low, high: min(high, max(low, value)),
            "np": math,
            "predicted_direction": lambda *args: (1, 0, 0),
            "handoff_motion_along_axis": lambda *args: math.cos(args[-1]),
            "vec": SimpleNamespace(dot=lambda a, b: sum(x * y for x, y in zip(a, b)),
                                   cross=lambda a, b: (0, 0, 0), x=lambda v: v[0], y=lambda v: v[1]),
        }
        exec(compile(tree, str(PREDICTION_SOURCE), "exec"), scope)
        runway = (1, 0, 0)
        spin = (0, 0, 1)
        period = 100
        for first_error, expected_orbit in ((20000, 0), (90000, 1)):
            with self.subTest(first_error=first_error):
                scope["window_error"] = lambda *args: (first_error if args[-1] < period else 1000, 120000, 0)
                delay = scope["search_deorbit_window"](runway, (0, 1, 0), spin, runway,
                                                      0.1, math.tau / period, (0, 1, 0), 0, 350, 0)
                self.assertEqual(int(delay // period), expected_orbit)
        scope["window_error"] = lambda *args: (1000, 120000, 0)
        for direction in (1, -1):
            with self.subTest(direction=direction):
                delay = scope["search_deorbit_window"](runway, (0, 1, 0), spin, runway,
                                                      0.1, math.tau / period, (0, 1, 0), 0, 350, direction)
                self.assertGreater(direction * math.cos(math.tau * delay / period), 0)


class DeorbitArmingTests(unittest.TestCase):
    def test_ag1_retries_after_an_invalid_orbit_and_a_failed_prediction(self):
        group_states = {1: True, 2: True}
        changes = []
        prediction_results = iter((False, True))
        orbit = SimpleNamespace(Planet="Droo", Apoapsis=751000, Periapsis=751000, Period=4500)
        scope = {
            "Orbit": orbit,
            "Performance": SimpleNamespace(Mass=190000, MaxActiveEngineThrust=3e6),
            "Misc": SimpleNamespace(Grounded=False),
            "ActivationGroup": group_states.__getitem__,
            "log": lambda message: None,
        }

        def set_activation_group(group, enabled):
            changes.append((group, enabled))
            group_states[group] = enabled

        def wait_until(condition):
            if condition:
                return
            if scope["prediction_requested"]:
                scope["prediction_valid"] = next(prediction_results)
                scope["prediction_requested"] = False
                scope["prediction_finished"] = True
            else:
                orbit.Apoapsis = orbit.Periapsis = 750000
                group_states[1] = True

        scope["Set"] = SimpleNamespace(ActivateGroup=set_activation_group)
        scope["wait_until"] = wait_until
        tree = ast.parse(FLIGHT_SOURCE.read_text(encoding="utf-8"))
        tree.body = [node for node in tree.body
                     if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                     or isinstance(node, ast.FunctionDef)
                     and node.name in ("wait_for_recovery_start", "deorbit_orbit_ready")]
        exec(compile(tree, str(FLIGHT_SOURCE), "exec"), scope)

        self.assertTrue(scope["wait_for_recovery_start"]())
        self.assertEqual(changes, [(1, False), (1, False)])
        self.assertTrue(group_states[1])
        self.assertTrue(scope["prediction_valid"])


class SpaceplaneReentryTests(unittest.TestCase):
    def setUp(self):
        self.planet = planner.Planet(**planner.DEMO["planet"])
        self.airframe = planner.Airframe(**planner.DEMO["airframe"])
        self.start = planner.Start(**planner.DEMO["start"])
        self.gate = planner.GlideGate(**planner.DEMO["gate"])
        self.schedule = planner.AoASchedule(**planner.DEMO["aoa_schedule"])

    def test_skip_stays_in_reentry_until_second_deceleration(self):
        result = planner.simulate(self.planet, self.airframe, self.start, self.gate, 0, 0)
        markers = [sample for sample in result.samples if sample.event]
        self.assertEqual([sample.event for sample in markers],
                         ["entry_1", "skip_coast", "entry_2", "aoa_ramp_start", "gate_reached"])
        first_entry, coast, second_entry, ramp_start, gate = markers
        self.assertLess(coast.airspeed_mps, first_entry.airspeed_mps)
        self.assertGreater(coast.vertical_mps, 0)
        self.assertLess(second_entry.vertical_mps, 0)
        self.assertGreater(second_entry.airspeed_mps, self.gate.max_speed_mps)
        self.assertLess(gate.vertical_mps, 0)
        self.assertTrue(all(sample.aoa_deg == 45 for sample in result.samples
                            if sample.time_s <= ramp_start.time_s))
        crossing_index = result.samples.index(ramp_start)
        before_ramp = result.samples[crossing_index - 1]
        self.assertTrue(before_ramp.altitude_m >= self.schedule.start_altitude_m
                        or before_ramp.airspeed_mps > self.schedule.max_start_speed_mps)
        self.assertLess(ramp_start.altitude_m, self.schedule.start_altitude_m)
        self.assertLessEqual(ramp_start.airspeed_mps, self.schedule.max_start_speed_mps)
        self.assertEqual(gate.aoa_deg, self.schedule.final_deg)
        for before, after in zip(result.samples[crossing_index:], result.samples[crossing_index + 1:]):
            self.assertLessEqual(0, before.aoa_deg - after.aoa_deg)
            self.assertLessEqual(before.aoa_deg - after.aoa_deg,
                                 self.schedule.rate_deg_s * (after.time_s - before.time_s))

    def test_high_speed_below_transition_altitude_keeps_reentry_attitude(self):
        start = replace(self.start, altitude_m=20000, east_mps=1500, up_mps=-140)
        result = planner.simulate(self.planet, self.airframe, start, self.gate, 0, 0, limit_s=3)
        self.assertEqual((result.passes, result.status), (1, "time_limit"))
        self.assertTrue(all(sample.airspeed_mps > self.schedule.max_start_speed_mps
                            and sample.aoa_deg == 45 for sample in result.samples))

    def test_selects_reachable_gate_over_direct_miss(self):
        direct = planner.simulate(self.planet, self.airframe, self.start, self.gate, 0, 30)
        self.assertEqual((direct.passes, direct.status), (1, "gate_missed"))
        result = planner.plan(self.planet, self.airframe, self.start, self.gate, [0], [30, 0, -30])
        self.assertEqual((result.bank_deg, result.passes, result.status), (0, 2, "gate_reached"))

    def test_coast_without_entry_cannot_trigger_glide(self):
        start = replace(self.start, altitude_m=100000, up_mps=0)
        result = planner.simulate(self.planet, self.airframe, start, self.gate, 0, 0, limit_s=30)
        self.assertEqual((result.passes, result.status), (0, "time_limit"))
