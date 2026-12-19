"""Differential check for the numeric blocks used by the score-round example."""

import operator
import math
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from examples import functions_local_scope as score_round
from pyvizzy.compiler import compile_source
from pyvizzy.errors import CompileError


def replay(program, properties=None, *, event_index=0):
    state = {v.get("name"): [] if v.find("Items") is not None else int(v.get("number")) for v in program.find("Variables")}
    threads = program.findall("Instructions")
    functions = {t[0].get("name"): t for t in threads if t[0].tag == "CustomInstruction"}
    output = []
    ops = {"+": operator.add, "*": operator.mul, "%": operator.mod, "/": operator.truediv,
           "l": operator.lt, "le": operator.le, "g": operator.gt, "-": operator.sub, "=": operator.eq}

    def value(node, frame):
        if node.tag == "ListOp":
            items = value(node[0], frame)
            if node.get("op") == "length":
                return len(items)
            index = value(node[1], frame)
            assert 1 <= index <= len(items)
            return items[index - 1]
        if node.tag == "CraftProperty" and properties is not None:
            return properties[node.attrib["property"]]
        if node.tag == "VectorOp":
            return value(node[0], frame)["xyz".index(node.attrib["op"])]
        if node.tag == "Vector":
            return tuple(value(child, frame) for child in node)
        if node.tag == "MathFunction":
            fn = {"sin": math.sin, "cos": math.cos, "deg2rad": math.radians}[node.attrib["function"]]
            return fn(value(node[0], frame))
        if node.tag == "Variable":
            scope = frame if node.get("local") == "true" else state
            return scope[node.get("variableName")]
        if node.tag == "Constant":
            if "text" in node.attrib:
                return node.attrib["text"]
            number = node.attrib["number"]
            try:
                return int(number)
            except ValueError:
                return float(number)
        if node.tag in ("BinaryOp", "Comparison"):
            return ops[node.attrib["op"]](value(node[0], frame), value(node[1], frame))
        raise AssertionError(node.tag)

    class LoopBreak(Exception):
        pass

    def run(blocks, frame):
        branch = None
        for block in blocks:
            if block.tag == "SetList":
                items = value(block[0], frame)
                if block.get("op") == "clear":
                    items.clear()
                elif block.get("op") == "remove":
                    index = value(block[1], frame)
                    assert 1 <= index <= len(items)
                    items.pop(index - 1)
                elif block.get("op") == "add":
                    items.append(value(block[1], frame))
                else:
                    raise AssertionError(block.attrib)
            elif block.tag == "SetVariable":
                state[block[0].attrib["variableName"]] = value(block[1], frame)
            elif block.tag == "WaitSeconds":
                value(block[0], frame)
            elif block.tag == "CallCustomInstruction":
                fn = functions[block.attrib["call"]]
                params = re.findall(r"\|([^|]+)\|", fn[0].attrib["format"])
                run(fn[1:], dict(zip(params, [value(arg, frame) for arg in block])))
            elif block.tag == "If":
                branch = value(block[0], frame)
                if branch:
                    run(block[1], frame)
            elif block.tag == "ElseIf" and block.get("style") == "else":
                if branch is False:
                    run(block[1], frame)
            elif block.tag == "While":
                for _ in range(100):
                    if not value(block[0], frame):
                        break
                    try:
                        run(block[1], frame)
                    except LoopBreak:
                        break
                else:
                    raise AssertionError("loop did not terminate")
            elif block.tag == "Break":
                raise LoopBreak
            elif block.tag in ("DisplayMessage", "LogMessage"):
                output.append(value(block[0], frame))
            else:
                raise AssertionError(block.tag)

    event = [t for t in threads if t[0].get("event") == "FlightStart"][event_index]
    run(event[1:], {})
    return output, state


class LongFunctionTests(unittest.TestCase):
    def test_score_round_matches_python(self):
        source = Path(score_round.__file__).read_text()
        xml = compile_source(source).to_xml()
        actual, state = replay(ET.fromstring(xml))
        expected = []
        with patch.multiple(score_round, calls=0, log=expected.append):
            score_round.main()
            self.assertEqual(state["calls"], score_round.calls)
        self.assertEqual(actual, expected)

    def test_shadowing_across_nested_calls(self):
        source = """score = 99
def inner():
    score = 3
    return score
def outer():
    score = 8
    return inner() + score
@FlightStart
def main():
    display(outer())
    display(score)
"""
        output, _ = replay(compile_source(source).program)
        self.assertEqual(output, [11, 99])

    def test_no_stale_local_from_previous_call(self):
        for body in ("if x:\n        score = 2", "while x:\n        score = 2", "score += 1"):
            source = f"def f(x):\n    {body}\n    return score\n@FlightStart\ndef main():\n    display(f(0))"
            with self.subTest(body=body), self.assertRaisesRegex(CompileError, "before assignment"):
                compile_source(source)
