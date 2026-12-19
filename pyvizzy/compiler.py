from __future__ import annotations

import ast
from copy import deepcopy
import math
from .affine import lower_affine
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

from .errors import CompileError, source_path
from .socket_defaults import PORT, BUFFER_BYTES
from .queries import GROUPED_PROPERTIES, PROPERTY_ALIASES, PYTHON_QUERY_NAMES, QUERIES
from .sibling_imports import merge_sibling_functions
from .functions import FunctionLowering
from .generator import constant, element, property_element, variable, write_xml, xml_text


BINOPS = {
    ast.Add: ("+", "op-add"), ast.Sub: ("-", "op-sub"),
    ast.Mult: ("*", "op-mul"), ast.Div: ("/", "op-div"),
    ast.Mod: ("%", "op-mod"), ast.Pow: ("^", "op-exp"),
}
CMPOPS = {
    ast.Eq: ("=", "op-eq"),
    ast.Lt: ("l", "op-lt"), ast.LtE: ("le", "op-lte"),
    ast.Gt: ("g", "op-gt"), ast.GtE: ("ge", "op-gte"),
}
BOOLOPS = {ast.And: ("and", "op-and"), ast.Or: ("or", "op-or")}

CONTROL_ALIASES = {
    "Set.Input": "set_input",
    "Set.Target": "set_target",
    "Set.TargetHeading": "set_target_heading",
    "Set.NavSphere": "lock_nav_sphere",
    "Set.ActivateGroup": "activate_group",
    "Set.TimeMode": "set_time_mode",
    "ActivateStage": "activate_stage",
}

VECTOR_CONSTRUCTORS = {"vec", "game.vector"}
VECTOR_OPERATIONS = {
    "vec.x": ("x", 1), "game.x": ("x", 1),
    "vec.y": ("y", 1), "game.y": ("y", 1),
    "vec.z": ("z", 1), "game.z": ("z", 1),
    "vec.norm": ("norm", 1),
    "vec.length": ("length", 1),
    "vec.angle": ("angle", 2),
    "vec.clamp": ("clamp", 2),
    "vec.cross": ("cross", 2),
    "vec.dot": ("dot", 2), "game.dot": ("dot", 2),
    "vec.dist": ("dist", 2),
    "vec.min": ("min", 2),
}

NUMPY_MATH_FUNCTIONS = {
    "sin": "sin",
    "cos": "cos",
    "tan": "tan",
    "asin": "asin",
    "arcsin": "asin",
    "acos": "acos",
    "arccos": "acos",
    "atan": "atan",
    "arctan": "atan",
    "ln": "ln",
    "log": "ln",
    "log10": "log",
    "deg2rad": "deg2rad",
}


@dataclass
class Compilation:
    program: ET.Element
    variables: tuple[str, ...]

    def to_xml(self) -> str:
        return xml_text(self.program)

    def write(self, path: str | Path) -> Path:
        target = Path(path)
        write_xml(self.program, target)
        return target


class Compiler:
    def __init__(self, program_name: str = "PyVizzy Program"):
        self.program_name = program_name
        self.next_id = 0
        self.globals: dict[str, object] = {}

    def compile(self, source: str, filename: str = "<string>") -> Compilation:
        token = source_path.set(str(Path(filename).resolve()) if filename != "<string>" else None)
        try:
            return self._compile(source, filename)
        finally:
            source_path.reset(token)

    def _compile(self, source, filename):
        try:
            tree = ast.parse(source, filename=filename)
        except SyntaxError as exc:
            raise CompileError(f"{source_path.get() or filename}:{exc.lineno}:{exc.offset}: {exc.msg}") from exc
        merge_sibling_functions(tree, filename)
        self.numpy_names = {a.asname or a.name for s in tree.body if isinstance(s, ast.Import)
                            for a in s.names if a.name == "numpy"}
        self.used_names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        self.used_names.update(n.arg for n in ast.walk(tree) if isinstance(n, ast.arg))
        self.list_names = set()
        self.telemetry_list = None
        self.telemetry_fields = None
        for fn in tree.body:
            if isinstance(fn, ast.FunctionDef) and ast.get_docstring(fn, clean=False) is not None:
                fn.body = fn.body[1:] or [ast.copy_location(ast.Pass(), fn)]
        lower_affine(tree)
        handlers = []
        self.functions = {}
        self.params = set()
        self.globals.clear()
        self.next_id = 0
        for index, statement in enumerate(tree.body):
            if (index == 0 and isinstance(statement, ast.Expr)
                    and isinstance(statement.value, ast.Constant)
                    and isinstance(statement.value.value, str)):
                continue
            if isinstance(statement, (ast.Import, ast.ImportFrom)):
                continue
            if isinstance(statement, (ast.Assign, ast.AnnAssign)):
                self._global(statement)
            elif isinstance(statement, ast.FunctionDef):
                if not statement.decorator_list:
                    if statement.name in self.functions or statement.name in {
                        "wait", "display", "log", "time",
                        "set_target", "set_target_heading", "lock_nav_sphere", "set_input", "activate_group",
                        "activate_stage", "wait_until", "set_time_mode",
                    }:
                        raise CompileError("duplicate or reserved function name", statement)
                    self.functions[statement.name] = statement
                    continue
                event_name = self._event_name(statement)
                if event_name:
                    handlers.append((event_name, statement))
                else:
                    raise CompileError("functions require @FlightStart or @event(\"FlightStart\")", statement)
            else:
                raise CompileError("only imports, global initializers, and event functions are allowed at module level", statement)
        if not handlers:
            raise CompileError("no FlightStart event handler found")

        program = element("Program", name=self.program_name)
        variables_el = ET.SubElement(program, "Variables")
        # A custom function's writable locals are shared in Vizzy. Permit
        # independent call graphs, each with isolated return/argument temporaries.
        def direct_calls(function):
            return {node.func.id for node in ast.walk(function)
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in self.functions}

        shared_names = set(self.globals)
        original_functions = deepcopy(self.functions)
        owners = {}
        event_lowerings = {}
        default_lowering = None
        telemetry_owner = None
        for _, event_function in handlers:
            reachable = set()
            pending = list(direct_calls(event_function))
            while pending:
                name = pending.pop()
                if name in reachable:
                    continue
                reachable.add(name)
                pending.extend(direct_calls(original_functions[name]))
            if any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                   and node.func.id in {"telemetry", "telemetry_start"}
                   for fn in [event_function, *(original_functions[name] for name in reachable)]
                   for node in ast.walk(fn)):
                if telemetry_owner is not None:
                    raise CompileError("telemetry requires a single FlightStart thread", event_function)
                telemetry_owner = event_function
            duplicates = reachable & owners.keys()
            if duplicates:
                replacements = {}
                for name in sorted(duplicates):
                    fn = original_functions[name]
                    if not self._pure_thread_function(fn):
                        raise CompileError(f"{name} is shared across threads and is not a pure scalar function", event_function)
                    alias = f"__pv_thread_{name}"
                    while alias in self.used_names or alias in self.functions:
                        alias += "_"
                    replacements[name] = alias
                    clone = deepcopy(fn)
                    clone.name = alias
                    self.functions[alias] = clone
                reachable -= duplicates
                reachable.update(replacements.values())
                for fn in [event_function, *(self.functions[name] for name in reachable)]:
                    for node in ast.walk(fn):
                        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                            node.func.id = replacements.get(node.func.id, node.func.id)
            lowering = FunctionLowering(tree, self.functions, self.globals) if reachable else None
            event_lowerings[event_function] = lowering
            if lowering is not None and default_lowering is None:
                default_lowering = lowering
            for name in reachable:
                owners[name] = lowering
        if self.functions and default_lowering is None:
            default_lowering = FunctionLowering(tree, self.functions, self.globals)
        for event_name, function in handlers:
            lowering = event_lowerings[function]
            allocator = lowering or FunctionLowering(tree, {}, self.globals)
            allocator.allocate_locals(function, shared_names)
            instructions = ET.SubElement(program, "Instructions")
            instructions.append(self._instruction("Event", "flight-start", event=event_name, pos="-10,-20"))
            self._statements(lowering.body(function.body) if lowering else function.body, instructions)
        for index, (name, function) in enumerate(self.functions.items(), 1):
            params = [arg.arg for arg in function.args.args]
            self.params = set(params)
            instructions = ET.SubElement(program, "Instructions")
            instructions.append(self._instruction(
                "CustomInstruction", "custom-instruction", name=name, pos=f"{index * 450},-20",
                format=" ".join([name, *(f"|{p}|" for p in params)]) + " ",
                callFormat=" ".join([name, *(f"({i})" for i in range(len(params)))]) + " ",
            ))
            self._statements(owners.get(name, default_lowering).function_body(function), instructions)
        for name, value in self.globals.items():
            attrs = {"name": name}
            if name in self.list_names:
                ET.SubElement(ET.SubElement(variables_el, "Variable", attrs), "Items")
                continue
            if isinstance(value, bool):
                attrs["bool"] = str(value).lower()
            elif isinstance(value, (int, float)):
                attrs["number"] = repr(value)
            else:
                attrs["text"] = value
            variables_el.append(element("Variable", **attrs))
        ET.SubElement(program, "Expressions")
        self._validate(program)
        return Compilation(program, tuple(self.globals))

    def _global(self, node) -> None:
        if isinstance(node, ast.Assign):
            if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                raise CompileError("global assignment target must be one name", node)
            name, value_node = node.targets[0].id, node.value
        else:
            if not isinstance(node.target, ast.Name) or node.value is None:
                raise CompileError("annotated globals require a name and value", node)
            name, value_node = node.target.id, node.value
        try:
            value = ast.literal_eval(value_node)
        except (ValueError, TypeError) as exc:
            raise CompileError("global initializer must be a number, string, or boolean literal", value_node) from exc
        if isinstance(value, list) and not value:
            self.list_names.add(name)
        elif not isinstance(value, (bool, int, float, str)):
            raise CompileError("unsupported global initializer type", value_node)
        else:
            self.list_names.discard(name)
        self.globals[name] = value

    def _event_name(self, function: ast.FunctionDef) -> str | None:
        if function.args.args or function.args.kwonlyargs or function.args.vararg or function.args.kwarg:
            raise CompileError("event handlers cannot take Python arguments", function)
        for decorator in function.decorator_list:
            if isinstance(decorator, ast.Name) and decorator.id == "FlightStart":
                return "FlightStart"
            if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Name):
                if decorator.func.id == "FlightStart" and not decorator.args:
                    return "FlightStart"
                if decorator.func.id == "event" and len(decorator.args) == 1:
                    try:
                        name = ast.literal_eval(decorator.args[0])
                    except (ValueError, TypeError):
                        continue
                    if name == "FlightStart":
                        return name
                    raise CompileError("v0.1 supports only the FlightStart event", decorator)
        return None

    def _instruction(self, tag: str, style: str, **attrs) -> ET.Element:
        attrs = {"id": self.next_id, "style": style, **attrs}
        self.next_id += 1
        return element(tag, **attrs)

    def _statements(self, statements, parent: ET.Element, *, in_loop=False) -> None:
        for node in statements:
            if isinstance(node, (ast.Global, ast.Pass)):
                continue
            if isinstance(node, ast.Assign):
                if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                    raise CompileError("assignment target must be one variable name", node)
                if self._is_list_pop(node.value):
                    call = node.value
                    remove = self._call_statement(call)
                    item = self._list_op(call.func.value.id, "get")
                    item.append(self._list_index(call.args[0]))
                    parent.append(self._set(node.targets[0].id, item, node))
                    parent.append(remove)
                else:
                    parent.append(self._set(node.targets[0].id, self._expr(node.value), node))
            elif isinstance(node, ast.AugAssign):
                if not isinstance(node.target, ast.Name) or type(node.op) not in BINOPS:
                    raise CompileError("unsupported augmented assignment", node)
                op, style = BINOPS[type(node.op)]
                expr = element("BinaryOp", op=op, style=style)
                expr.extend((variable(node.target.id), self._expr(node.value)))
                parent.append(self._set(node.target.id, expr, node))
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                call = node.value
                if isinstance(call.func, ast.Name) and call.func.id == "telemetry":
                    self._telemetry(call, parent)
                else:
                    parent.append(self._call_statement(call))
            elif isinstance(node, ast.If):
                block = self._instruction("If", "if")
                block.append(self._expr(node.test))
                body = ET.SubElement(block, "Instructions")
                self._statements(node.body, body, in_loop=in_loop)
                parent.append(block)
                if node.orelse:
                    otherwise = self._instruction("ElseIf", "else")
                    otherwise.append(constant(True))
                    other_body = ET.SubElement(otherwise, "Instructions")
                    self._statements(node.orelse, other_body, in_loop=in_loop)
                    parent.append(otherwise)
            elif isinstance(node, ast.While):
                if node.orelse:
                    raise CompileError("while ... else is not supported", node)
                block = self._instruction("While", "while")
                block.append(self._expr(node.test))
                body = ET.SubElement(block, "Instructions")
                self._statements(node.body, body, in_loop=True)
                parent.append(block)
            elif isinstance(node, ast.Break):
                if not in_loop:
                    raise CompileError("break requires an enclosing loop", node)
                parent.append(self._instruction("Break", "break"))
            elif (isinstance(node, ast.For) and isinstance(node.iter, ast.Call)
                  and isinstance(node.iter.func, ast.Name) and node.iter.func.id == "range"):
                self._range_loop(node, parent)
            elif isinstance(node, ast.For) and isinstance(node.iter, ast.Name) and node.iter.id in self.list_names:
                if node.orelse or not isinstance(node.target, ast.Name):
                    raise CompileError("list traversal requires one target and no for-else", node)
                name = node.iter.id
                target = node.target.id
                self.globals.setdefault(target, 0)
                index = f"__pv_index_{self.next_id}"
                while index in self.used_names or index in self.globals:
                    index += "_"
                self.globals[index] = 0
                parent.append(self._set(index, constant(0), node))
                loop = self._instruction("While", "while")
                test = element("Comparison", op="l", style="op-lt")
                test.extend([variable(index), self._list_op(name, "length")])
                loop.append(test)
                body = ET.SubElement(loop, "Instructions")
                advance = element("BinaryOp", op="+", style="op-add")
                advance.extend([variable(index), constant(1)])
                body.append(self._set(index, advance, node))
                item = self._list_op(name, "get")
                item.append(variable(index))
                body.append(self._set(target, item, node))
                self._statements(node.body, body, in_loop=True)
                parent.append(loop)
            else:
                raise CompileError(f"unsupported statement: {type(node).__name__}", node)

    def _range_loop(self, node, parent):
        call = node.iter
        if node.orelse or not isinstance(node.target, ast.Name):
            raise CompileError("range loops require one target and no for-else", node)
        if call.keywords or not 1 <= len(call.args) <= 3:
            raise CompileError("use range(stop) or range(start, stop[, step])", call)
        step = 1
        if len(call.args) == 3:
            try:
                step = ast.literal_eval(call.args[2])
            except (TypeError, ValueError):
                step = None
            if type(step) is not int or step == 0:
                raise CompileError("range step must be a nonzero integer literal", call.args[2])
        bounds = call.args[:2]
        for bound in bounds:
            literal = bound.operand if isinstance(bound, ast.UnaryOp) and isinstance(bound.op, ast.USub) else bound
            if isinstance(literal, ast.Constant) and type(literal.value) is not int:
                raise CompileError("range bounds must be integers", bound)
        start = self._expr(bounds[0]) if len(bounds) == 2 else constant(0)
        stop = self._expr(bounds[-1])
        slots = []
        for role, value in (("index", start), ("stop", stop)):
            name = f"__pv_range_{role}_{self.next_id}"
            while name in self.used_names or name in self.globals:
                name += "_"
            self.globals[name] = 0
            parent.append(self._set(name, value, node))
            slots.append(name)
        index, limit = slots
        loop = self._instruction("While", "while")
        test = element("Comparison", op="l", style="op-lt")
        operands = (index, limit) if step > 0 else (limit, index)
        test.extend(variable(name) for name in operands)
        loop.append(test)
        body = ET.SubElement(loop, "Instructions")
        body.append(self._set(node.target.id, variable(index), node))
        advance = element("BinaryOp", op="+", style="op-add")
        advance.extend((variable(index), constant(step)))
        body.append(self._set(index, advance, node))
        self._statements(node.body, body, in_loop=True)
        parent.append(loop)

    def _set(self, name: str, value: ET.Element, node) -> ET.Element:
        if name in self.list_names:
            raise CompileError("use append or clear to modify a list", node)
        if name in self.params:
            raise CompileError("custom instruction parameters are read-only", node)
        if name not in self.globals:
            raise CompileError(f"variable {name!r} must be declared at module level", node)
        block = self._instruction("SetVariable", "set-variable")
        block.extend((variable(name), value))
        return block

    def _list_op(self, name, op):
        block = element("ListOp", op=op, style="list-" + op)
        block.append(element("Variable", list="true", local="false", variableName=name))
        return block

    def _is_list_pop(self, node):
        return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "pop" and isinstance(node.func.value, ast.Name)
                and node.func.value.id in self.list_names)

    def _list_index(self, index):
        if not isinstance(index, ast.Constant) or type(index.value) is not int or index.value < 0:
            raise CompileError("list index must be a non-negative integer literal", index)
        return constant(index.value + 1)

    def _pure_thread_function(self, fn):
        locals_ = {arg.arg for arg in fn.args.args}
        locals_.update(node.id for node in ast.walk(fn)
                       if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store))
        math_names = {"abs", "min", "max", "range"}
        for node in ast.walk(fn):
            if isinstance(node, (ast.Global, ast.Nonlocal, ast.Subscript)):
                return False
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                return False
            if isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Name) and (func.id in math_names or func.id in self.functions):
                    continue
                if (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name)
                        and func.value.id in self.numpy_names and func.attr in NUMPY_MATH_FUNCTIONS):
                    continue
                return False
            if (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
                    and node.id not in locals_ and node.id not in math_names
                    and node.id not in self.functions and node.id not in self.numpy_names):
                return False
        return True

    def _telemetry(self, call, parent):
        if call.args or not call.keywords or any(k.arg is None for k in call.keywords):
            raise CompileError("use telemetry(field=value, ...) with numeric fields", call)
        fields = tuple(field.arg for field in call.keywords)
        if any(name in {"PV1BEGIN", "PV1END", "PV2HEAD", "PV2DATA"} for name in fields):
            raise CompileError("telemetry field name conflicts with a frame marker", call)
        if self.telemetry_fields is None:
            self.telemetry_fields = fields
            for base, initial in (("__pv_telemetry", []), ("__pv_telemetry_count", 0)):
                name = base
                while name in self.used_names or name in self.globals:
                    name += "_"
                self.globals[name] = initial
                if isinstance(initial, list):
                    self.telemetry_list = name
                    self.list_names.add(name)
                else:
                    self.telemetry_count = name
        if fields != self.telemetry_fields:
            raise CompileError("telemetry calls must use the same fields in the same order", call)
        def ref():
            return element("Variable", list="true", local="false", variableName=self.telemetry_list)

        def frame(target, marker, values):
            clear = self._instruction("SetList", "list-clear", op="clear")
            clear.append(ref())
            target.append(clear)
            for value in (constant(marker), *values, constant("PV1END")):
                add = self._instruction("SetList", "list-add", op="add")
                add.extend((ref(), value))
                target.append(add)
            send = self._instruction("SentSockets", "SentSockets")
            send.extend((ref(), constant(str(PORT))))
            target.append(send)

        header = self._instruction("If", "if")
        test = element("Comparison", op="=", style="op-eq")
        test.extend((variable(self.telemetry_count), constant(0)))
        header.append(test)
        frame(ET.SubElement(header, "Instructions"), "PV2HEAD", [constant(name) for name in fields])
        parent.append(header)
        frame(parent, "PV2DATA", [self._expr(field.value) for field in call.keywords])
        increment = element("BinaryOp", op="+", style="op-add")
        increment.extend((variable(self.telemetry_count), constant(1)))
        cycle = element("BinaryOp", op="%", style="op-mod")
        cycle.extend((increment, constant(32)))
        parent.append(self._set(self.telemetry_count, cycle, call))

    def _call_statement(self, call: ast.Call) -> ET.Element:
        if isinstance(call.func, ast.Name) and call.func.id == "telemetry_start" and not call.args and not call.keywords:
            block = self._instruction("StartSockets", "StartSockets")
            block.extend(constant(str(s)) for s in (PORT, BUFFER_BYTES, 10808))
            return block
        if self._is_list_pop(call):
            if len(call.args) != 1 or call.keywords:
                raise CompileError("expected list.pop(index)", call)
            block = self._instruction("SetList", "list-remove", op="remove")
            block.append(element("Variable", list="true", local="false", variableName=call.func.value.id))
            block.append(self._list_index(call.args[0]))
            return block
        if (isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name)
                and call.func.value.id in self.list_names and not call.keywords):
            op = {"append": "add", "clear": "clear"}.get(call.func.attr)
            if op and len(call.args) == int(op == "add"):
                block = self._instruction("SetList", "list-" + op, op=op)
                block.append(element("Variable", list="true", local="false", variableName=call.func.value.id))
                block.extend([self._expr(arg) for arg in call.args])
                return block
        spelling = self._call_name(call)
        if (not isinstance(call.func, ast.Name)
                and spelling not in CONTROL_ALIASES and spelling != "Set.NavVector"):
            raise CompileError("unsupported instruction call", call)
        if call.keywords:
            raise CompileError("keyword arguments are not supported", call)
        if spelling in self.functions:
            block = self._instruction("CallCustomInstruction", "call-custom-instruction", call=spelling)
            block.extend([self._expr(arg) for arg in call.args])
            return block
        name = CONTROL_ALIASES.get(spelling, spelling)
        if name == "wait" and len(call.args) == 1:
            block = self._instruction("WaitSeconds", "wait-seconds")
            block.append(self._expr(call.args[0]))
            return block
        if name == "log" and len(call.args) == 1:
            block = self._instruction("LogMessage", "log")
            block.append(self._expr(call.args[0]))
            return block
        if name == "display" and len(call.args) in (1, 2):
            block = self._instruction("DisplayMessage", "display")
            block.append(self._expr(call.args[0]))
            block.append(self._expr(call.args[1]) if len(call.args) == 2 else constant(7))
            return block
        if name == "set_target" and len(call.args) == 1:
            block = self._instruction("SetTarget", "set-target")
            block.append(self._expr(call.args[0]))
            return block
        if spelling == "Set.NavVector":
            if len(call.args) != 1:
                raise CompileError("Set.NavVector expects a direction", call)
            return self._nav_vector(call.args[0])
        if name == "lock_nav_sphere" and len(call.args) in (1, 2):
            mode = self._literal_string(call.args[0], spelling)
            if mode == "Vector" and len(call.args) == 2:
                return self._nav_vector(call.args[1])
            if len(call.args) == 1 and mode in {"None", "Prograde", "Retrograde", "Target", "BurnNode", "Current"}:
                return self._instruction("LockNavSphere", "lock-nav-sphere", indicatorType=mode)
            raise CompileError(f"{spelling} expects a named indicator, or 'Vector' with a direction", call)
        if name == "set_target_heading" and len(call.args) == 2:
            prop = self._literal_string(call.args[0], spelling)
            if prop not in {"heading", "pitch", "pid-pitch", "pid-roll"}:
                raise CompileError(f"{spelling} expects 'heading', 'pitch', 'pid-pitch', or 'pid-roll'", call.args[0])
            block = self._instruction("SetTargetHeading", "set-heading", property=prop)
            block.append(self._expr(call.args[1]))
            return block
        if name == "set_input" and len(call.args) == 2:
            channel = self._literal_string(call.args[0], spelling)
            if channel not in {
                "roll", "pitch", "yaw", "throttle", "brake",
                "slider1", "slider2", "slider3", "slider4",
                "translateForward", "translateRight", "translateUp", "translationMode",
            }:
                raise CompileError(f"unknown input channel {channel!r}", call.args[0])
            block = self._instruction("SetInput", "set-input", input=channel)
            block.append(self._expr(call.args[1]))
            return block
        if name == "activate_group":
            if len(call.args) not in (1, 2):
                raise CompileError(f"{spelling} expects a group and an optional boolean state", call)
            block = self._instruction("SetActivationGroup", "set-ag")
            block.append(self._expr(call.args[0]))
            block.append(self._expr(call.args[1]) if len(call.args) == 2 else constant(True))
            return block
        if name == "set_time_mode" and len(call.args) == 1:
            mode = self._literal_string(call.args[0], spelling)
            if mode not in {"Normal", "Paused", "SlowMotion", "FastForward", *(f"TimeWarp{i}" for i in range(1, 11))}:
                raise CompileError(f"unknown time mode {mode!r}", call.args[0])
            return self._instruction("SetTimeMode", "set-time-mode", mode=mode)
        if name == "activate_stage" and not call.args:
            return self._instruction("ActivateStage", "activate-stage")
        if name == "wait_until" and len(call.args) == 1:
            block = self._instruction("WaitUntil", "wait-until")
            block.append(self._expr(call.args[0]))
            return block
        if spelling in CONTROL_ALIASES:
            raise CompileError(f"wrong number of arguments for {spelling}", call)
        raise CompileError("expected wait(seconds), log(value), or display(value[, duration])", call)

    def _nav_vector(self, direction: ast.AST) -> ET.Element:
        block = self._instruction("LockNavSphere", "lock-nav-sphere-vector", indicatorType="Vector")
        block.append(self._expr(direction))
        return block

    def _literal_string(self, node: ast.AST, caller: str) -> str:
        try:
            value = ast.literal_eval(node)
        except (ValueError, TypeError) as exc:
            raise CompileError(f"{caller} expects a literal string", node) from exc
        if not isinstance(value, str):
            raise CompileError(f"{caller} expects a literal string", node)
        return value

    def _text_operand(self, value):
        name = value.get("variableName")
        return (
            (value.tag == "Constant" and "text" in value.attrib)
            or (value.tag == "CraftProperty"
                and value.get("property") in {"Target.Name", "Target.Planet", "Orbit.Planet"})
            or (value.tag == "Variable" and name not in self.params
                and isinstance(self.globals.get(name), str))
        )

    @staticmethod
    def _text_comparison(left, right, negate):
        def length(value):
            block = element("StringOp", op="length", style="length")
            block.append(value)
            return block

        for candidate, other in ((left, right), (right, left)):
            if candidate.tag == "Constant" and candidate.get("text") == "":
                op, style = CMPOPS[ast.Gt if negate else ast.Eq]
                result = element("Comparison", op=op, style=style)
                result.extend((length(other), constant(0)))
                return result
        same_length = element("Comparison", op="=", style="op-eq")
        same_length.extend((length(left), length(right)))
        contains = element("StringOp", op="contains", style="contains")
        contains.extend((left, right))
        match = element("BoolOp", op="and", style="op-and")
        match.extend((same_length, contains))
        if negate:
            result = element("Not", style="op-not")
            result.append(match)
            return result
        return match

    def _expr(self, node: ast.AST) -> ET.Element:
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "max":
            if len(node.args) != 2 or node.keywords:
                raise CompileError("max expects two positional numbers", node)
            result = element("BinaryOp", op="max", style="op-max")
            result.extend(self._expr(arg) for arg in node.args)
            return result
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id in self.list_names:
            item = self._list_op(node.value.id, "get")
            item.append(self._list_index(node.slice))
            return item
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "len"
                and not node.keywords and len(node.args) == 1 and isinstance(node.args[0], ast.Name)
                and node.args[0].id in self.list_names):
            return self._list_op(node.args[0].id, "length")
        if isinstance(node, ast.Name) and node.id in self.list_names:
            raise CompileError("use len or for to read a list", node)
        if isinstance(node, ast.Call):
            spelling = self._call_name(node)
            if spelling == "game.read":
                if node.keywords or not node.args or not isinstance(node.args[0], ast.Constant) or not isinstance(node.args[0].value, str):
                    raise CompileError("game.read expects a literal query name and positional inputs", node)
                return self._read_query(node.args[0].value, node.args[1:], node)
            if spelling in PYTHON_QUERY_NAMES:
                name = PYTHON_QUERY_NAMES[spelling]
                if QUERIES[name][2] == 0:
                    raise CompileError(f"{spelling} is a property and takes no parentheses", node)
                return self._read_query(name, node.args, node)
            if spelling in VECTOR_CONSTRUCTORS:
                if len(node.args) != 3 or node.keywords:
                    raise CompileError(f"{spelling} expects three positional components", node)
                result = element("Vector", style="vec")
                result.extend(self._expr(arg) for arg in node.args)
                return result
            if spelling in VECTOR_OPERATIONS:
                op, count = VECTOR_OPERATIONS[spelling]
                if len(node.args) != count or node.keywords:
                    raise CompileError(f"{spelling} expects {count} positional inputs", node)
                result = element("VectorOp", op=op, style=f"vec-op-{count}")
                result.extend(self._expr(arg) for arg in node.args)
                return result
            namespace, _, member = spelling.partition(".")
            if spelling == "game.exp" or (namespace in self.numpy_names and member == "exp"):
                if len(node.args) != 1 or node.keywords:
                    raise CompileError(f"{spelling} expects one positional number", node)
                result = element("BinaryOp", op="^", style="op-exp")
                result.extend((constant(math.e), self._expr(node.args[0])))
                return result
            if namespace in self.numpy_names and member in {"atan2", "arctan2"}:
                if len(node.args) != 2 or node.keywords:
                    raise CompileError(f"{spelling} expects two positional numbers", node)
                block = element("BinaryOp", op="atan2", style="op-atan-2")
                block.extend(self._expr(arg) for arg in node.args)
                return block
            if namespace in self.numpy_names and member in NUMPY_MATH_FUNCTIONS:
                if len(node.args) != 1 or node.keywords:
                    raise CompileError(f"{spelling} expects one positional number", node)
                block = element("MathFunction", function=NUMPY_MATH_FUNCTIONS[member], style="op-math")
                block.append(self._expr(node.args[0]))
                return block
        if isinstance(node, ast.Constant) and isinstance(node.value, (bool, int, float, str)):
            return constant(node.value)
        if isinstance(node, ast.Name):
            if node.id in self.params:
                return element("Variable", list="false", local="true", variableName=node.id)
            if node.id in self.globals:
                return variable(node.id)
            raise CompileError(f"unknown variable {node.id!r}", node)
        if isinstance(node, ast.BinOp) and type(node.op) in BINOPS:
            op, style = BINOPS[type(node.op)]
            result = element("BinaryOp", op=op, style=style)
            result.extend((self._expr(node.left), self._expr(node.right)))
            return result
        if isinstance(node, ast.Compare):
            if len(node.ops) != 1 or (type(node.ops[0]) not in CMPOPS and not isinstance(node.ops[0], ast.NotEq)):
                raise CompileError("only one non-chained comparison is supported", node)
            op_type = type(node.ops[0])
            left, right = self._expr(node.left), self._expr(node.comparators[0])
            if op_type in (ast.Eq, ast.NotEq) and any(self._text_operand(v) for v in (left, right)):
                return self._text_comparison(left, right, op_type is ast.NotEq)
            op, style = CMPOPS[ast.Eq if op_type is ast.NotEq else op_type]
            comparison = element("Comparison", op=op, style=style)
            comparison.extend((left, right))
            if op_type is ast.NotEq:
                result = element("Not", style="op-not")
                result.append(comparison)
                return result
            return comparison
        if isinstance(node, ast.BoolOp) and type(node.op) in BOOLOPS and len(node.values) >= 2:
            op, style = BOOLOPS[type(node.op)]
            result = self._expr(node.values[0])
            for value_node in node.values[1:]:
                combined = element("BoolOp", op=op, style=style)
                combined.extend((result, self._expr(value_node)))
                result = combined
            return result
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            result = element("BinaryOp", op="-", style="op-sub")
            result.extend((constant(0), self._expr(node.operand)))
            return result
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            result = element("Not", style="op-not")
            result.append(self._expr(node.operand))
            return result
        if isinstance(node, ast.Attribute):
            dotted = self._dotted(node)
            if dotted in PYTHON_QUERY_NAMES:
                name = PYTHON_QUERY_NAMES[dotted]
                return self._read_query(name, [], node)
            name = GROUPED_PROPERTIES.get(dotted) or PROPERTY_ALIASES.get(dotted)
            if name is not None:
                return property_element(name)
            raise CompileError(f"unknown game property {dotted!r}", node)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "time" and not node.args:
            return property_element("Time.TimeSinceLaunch")
        raise CompileError(f"unsupported expression: {type(node).__name__}", node)

    def _read_query(self, name: str, args: list[ast.AST], node: ast.AST) -> ET.Element:
        if name not in QUERIES:
            raise CompileError(f"unknown game query {name!r}", node)
        tag, style, count = QUERIES[name]
        if len(args) != count or (isinstance(node, ast.Call) and node.keywords):
            raise CompileError(f"{name} expects {count} inputs", node)
        if tag == "CraftProperty":
            result = property_element(name)
        elif tag == "Planet":
            result = element(tag, style=style, op=name.split(".", 1)[1])
        else:
            result = element(tag, style=style)
        result.extend(self._expr(arg) for arg in args)
        return result

    def _call_name(self, node: ast.Call) -> str:
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            return self._dotted(node.func)
        return ""

    def _dotted(self, node: ast.Attribute) -> str:
        pieces = [node.attr]
        value = node.value
        while isinstance(value, ast.Attribute):
            pieces.append(value.attr)
            value = value.value
        if not isinstance(value, ast.Name):
            return ast.unparse(node)
        pieces.append(value.id)
        return ".".join(reversed(pieces))

    def _validate(self, program: ET.Element) -> None:
        if program.tag != "Program" or program.find("Variables") is None or program.find("Expressions") is None:
            raise AssertionError("internal schema error")
        ids = [node.get("id") for node in program.iter() if node.get("id") is not None]
        if len(ids) != len(set(ids)):
            raise AssertionError("internal duplicate block id")


def compile_source(source: str, program_name: str = "PyVizzy Program", filename: str = "<string>") -> Compilation:
    return Compiler(program_name).compile(source, filename)


def compile_file(source_path: str | Path, output_path: str | Path, program_name: str | None = None) -> Compilation:
    source = Path(source_path)
    compilation = compile_source(source.read_text(encoding="utf-8"), program_name or source.stem, str(source))
    compilation.write(output_path)
    return compilation

