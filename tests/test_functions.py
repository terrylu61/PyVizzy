import unittest

from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError


class FunctionTests(unittest.TestCase):
    def test_exp_of_clamped_height(self):
        root = compile_source("""def density(rho0, h, scale):
    return rho0 * game.exp(-max(h, 0.0) / scale)
@FlightStart
def main():
    log(density(1, 100, 10))
""").program
        power = root.find(".//BinaryOp[@op='^']")
        self.assertAlmostEqual(float(power[0].get("number")), 2.718281828459045)
        maximum = power.find("./BinaryOp[@op='/']/BinaryOp[@op='-']/BinaryOp[@op='max']")
        self.assertEqual(maximum[0].get("variableName"), "h")
        self.assertEqual(float(maximum[1].get("number")), 0)

    def test_nested_calls_and_shared_result(self):
        source = """\
def add_one(x):
    return x + 1

def announce_sum(a, b):
    display(add_one(a) + add_one(b))

@FlightStart
def main():
    announce_sum(2, 3)
"""
        root = compile_source(source).program
        event, add, announce = root.findall("Instructions")
        self.assertEqual(event[1].get("call"), "announce_sum")
        self.assertEqual(add[0].get("format"), "add_one |x| ")
        self.assertEqual(announce[0].get("callFormat"), "announce_sum (0) (1) ")
        slot = add[1][0].get("variableName")
        self.assertEqual(add[1][1][0].get("local"), "true")
        self.assertEqual([b.tag for b in announce[1:]], [
            "CallCustomInstruction", "SetVariable", "CallCustomInstruction", "DisplayMessage"])
        tmp = announce[2][0].get("variableName")
        self.assertNotEqual(tmp, slot)
        self.assertEqual(announce[2][1].get("variableName"), slot)
        self.assertEqual([v.get("variableName") for v in announce[4][0]], [tmp, slot])

    def test_nested_argument_and_reserved_variable_collision(self):
        root = compile_source("__pv_return=99\ndef f(x):\n return x\n"
                              "@FlightStart\ndef run():\n display(f(f(2)))").program
        event = root.find("Instructions")
        self.assertEqual([b.tag for b in event], ["Event", "CallCustomInstruction",
                                                  "CallCustomInstruction", "DisplayMessage"])
        self.assertNotEqual(event[2][0].get("variableName"), "__pv_return")

    def test_rejected_calls(self):
        for definition, call in [
            ("def f(x):\n return f(x)", "f(1)"),
            ("def f(x):\n display(x)", "display(f(1))"),
            ("def f(x):\n return x", "f()"),
            ("def f(x):\n if x:\n  return x\n return 0", "f(1)"),
        ]:
            with self.subTest(definition=definition, call=call), self.assertRaises(CompileError):
                compile_source(definition + "\n@FlightStart\ndef main():\n " + call)
