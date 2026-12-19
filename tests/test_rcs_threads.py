import unittest

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError


class ActuatorThreadTests(unittest.TestCase):
    def test_one_custom_function_owner_with_independent_actuator(self):
        source = """
x = 0
def adjust(value):
    return value + 1
@FlightStart
def guidance():
    x = adjust(2)
@FlightStart
def actuator():
    set_input("translateRight", x)
    set_input("translateUp", 0)
"""
        root = compile_source(source).program
        self.assertEqual(len(root.findall("./Instructions/Event")), 2)
        self.assertEqual(len(root.findall(".//SetInput[@input='translateRight']")), 1)

    def test_shared_custom_return_across_threads_is_isolated(self):
        source = """
x = 0
def adjust(value):
    return value + 1
@FlightStart
def guidance():
    x = adjust(2)
@FlightStart
def actuator():
    x = adjust(3)
"""
        root = compile_source(source).program
        calls = root.findall(".//CallCustomInstruction")
        self.assertEqual(len({node.get("call") for node in calls}), 2)

    def test_shared_impure_function_is_rejected(self):
        source = """def publish(v):
    log(v)
@FlightStart
def first():
    publish(1)
@FlightStart
def second():
    publish(2)
"""
        with self.assertRaisesRegex(CompileError, "shared across threads"):
            compile_source(source)

    def test_disjoint_worker_functions_get_distinct_return_slots(self):
        source = """
x = 0
y = 0
def control_value(v):
    return v + 1
def prediction_value(v):
    return v * 2
@FlightStart
def control():
    x = control_value(1)
@FlightStart
def worker():
    y = prediction_value(2)
"""
        root = compile_source(source).program
        slots = {n.get("name") for n in root.find("Variables") if n.get("name", "").startswith("__pv_return")}
        self.assertEqual(len(slots), 2)
        caller_slots = {n.get("variableName") for ins in root.findall("Instructions")
                        if ins.find("Event") is not None for n in ins.findall(".//Variable")
                        if n.get("variableName") in slots}
        self.assertEqual(caller_slots, slots)

    def test_transitively_shared_helper_is_cloned(self):
        source = """
x = 0
def common(v):
    return v + 1
def control_value(v):
    return common(v)
def worker_value(v):
    return common(v)
@FlightStart
def control():
    x = control_value(1)
@FlightStart
def worker():
    x = worker_value(2)
"""
        root = compile_source(source).program
        self.assertEqual(len(root.findall(".//CustomInstruction")), 4)

    def test_thread_argument_temporaries_are_isolated(self):
        source = """
x=0
y=0
def left(v):
    return v+1
def right(v):
    return v*2
def sum_control(a,b):
    return a+b
def sum_worker(a,b):
    return a+b
@FlightStart
def control():
    x=sum_control(left(1),left(2))
@FlightStart
def worker():
    y=sum_worker(right(1),right(2))
"""
        root = compile_source(source).program
        temp_sets=[]
        for ins in root.findall("Instructions"):
            if ins.find("Event") is not None:
                temp_sets.append({n.get("variableName") for n in ins.findall(".//Variable")
                                  if n.get("variableName", "").startswith("__pv_tmp_")})
        self.assertEqual(len(temp_sets), 2)
        self.assertTrue(all(temp_sets))
        self.assertFalse(temp_sets[0] & temp_sets[1])
