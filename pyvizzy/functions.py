"""Lower user calls into ordered instructions before XML generation."""

import ast
from copy import copy

from .errors import CompileError


class FunctionLowering:
    def __init__(self, tree, functions, globals_):
        self.functions = functions
        self.globals = globals_
        self.used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        self.used.update(n.arg for n in ast.walk(tree) if isinstance(n, ast.arg))
        self.used.update(globals_)  # Previous event lowerings already reserved return/temp slots.
        self.slot = self.fresh("__pv_return") if any(self.returns(f) for f in functions.values()) else None
        self.serial = 0
        graph = {}
        for name, fn in functions.items():
            args = fn.args
            if args.vararg or args.kwarg or args.kwonlyargs or args.posonlyargs:
                raise CompileError("custom instructions require plain positional parameters", fn)
            for default in args.defaults:
                try:
                    value = ast.literal_eval(default)
                except (ValueError, TypeError) as exc:
                    raise CompileError("default values must be literals", default) from exc
                if not isinstance(value, (bool, int, float, str)):
                    raise CompileError("default values must be literals", default)
            graph[name] = {n.func.id for n in ast.walk(fn) if self.custom(n)}
        done = set()

        def visit(name, active):
            if name in active:
                raise CompileError("recursive custom instructions are unsupported", functions[name])
            if name not in done:
                for child in graph[name]:
                    visit(child, active | {name})
                done.add(name)

        for name in functions:
            visit(name, set())

    @staticmethod
    def returns(fn):
        return isinstance(fn.body[-1], ast.Return) and fn.body[-1].value is not None

    def fresh(self, name):
        while name in self.used or name in self.globals:
            name += "_"
        self.used.add(name)
        self.globals[name] = 0
        return name

    def custom(self, n):
        return isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in self.functions

    def contains_call(self, n):
        return any(self.custom(child) for child in ast.walk(n))

    def allocate_locals(self, fn, shared_names=()):
        """Resolve private names and reject reads before their first assignment."""
        shared = {name for node in ast.walk(fn) if isinstance(node, ast.Global)
                  for name in node.names}
        shared.update(shared_names)
        params = {arg.arg for arg in fn.args.args}
        locals_ = {node.id for node in ast.walk(fn)
                   if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)}
        locals_ -= shared | params
        slots = {name: self.fresh(f"__pv_local_{fn.name}_{name}") for name in sorted(locals_)}

        def check_reads(expr, assigned):
            for ref in ast.walk(expr):
                if isinstance(ref, ast.Name) and ref.id in locals_ - assigned:
                    raise CompileError(f"local {ref.id!r} may be read before assignment", ref)

        def check_block(body, assigned):
            assigned = assigned.copy()
            for stmt in body:
                if isinstance(stmt, (ast.If, ast.While)):
                    check_reads(stmt.test, assigned)
                    after = check_block(stmt.body, assigned)
                    otherwise = check_block(stmt.orelse, assigned)
                    if isinstance(stmt, ast.If):
                        assigned = after & otherwise
                elif isinstance(stmt, ast.For) and isinstance(stmt.target, ast.Name):
                    check_reads(stmt.iter, assigned)
                    check_block(stmt.body, assigned | {stmt.target.id})
                    # A nonempty literal range always assigns its target, even on break.
                    call = stmt.iter
                    if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                            and call.func.id == "range" and not call.keywords
                            and 1 <= len(call.args) <= 3):
                        try:
                            values = [ast.literal_eval(arg) for arg in call.args]
                            if all(type(v) is int for v in values) and range(*values)[:1]:
                                assigned.add(stmt.target.id)
                        except (TypeError, ValueError):
                            pass
                elif isinstance(stmt, (ast.Assign, ast.AugAssign)):
                    check_reads(stmt.value, assigned)
                    targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
                    for target in targets:
                        if isinstance(stmt, ast.AugAssign):
                            check_reads(target, assigned)
                        if isinstance(target, ast.Name):
                            assigned.add(target.id)
                elif isinstance(stmt, (ast.Return, ast.Expr)) and stmt.value is not None:
                    check_reads(stmt.value, assigned)
            return assigned

        if slots:
            check_block(fn.body, set())
            for ref in ast.walk(fn):
                if isinstance(ref, ast.Name) and ref.id in slots:
                    ref.id = slots[ref.id]

    def function_body(self, fn):
        self.allocate_locals(fn)
        return self.body(fn.body, fn)

    def capture(self, value, before):
        self.serial += 1
        name = self.fresh(f"__pv_tmp_{self.serial}")
        before.append(ast.copy_location(ast.Assign(targets=[ast.Name(id=name)], value=value), value))
        return ast.copy_location(ast.Name(id=name), value)

    def operands(self, nodes, before):
        result = []
        for i, node in enumerate(nodes):
            value = self.expr(node, before)
            if any(self.contains_call(other) for other in nodes[i + 1:]):
                value = self.capture(value, before)
            result.append(value)
        return result

    def expr(self, node, before, discard=False):
        if not self.contains_call(node):
            return node
        out = copy(node)
        if isinstance(node, ast.Call):
            if node.keywords:
                raise CompileError("keyword arguments are unsupported", node)
            if self.custom(node):
                fn = self.functions[node.func.id]
                required = len(fn.args.args) - len(fn.args.defaults)
                if not (required <= len(node.args) <= len(fn.args.args)):
                    raise CompileError(
                        f"{fn.name} expects {len(fn.args.args)} arguments ({required} required)", node)
                missing = len(fn.args.args) - len(node.args)
                defaults = fn.args.defaults[-missing:] if missing else []
                out.args = self.operands([*node.args, *defaults], before)
                before.append(ast.copy_location(ast.Expr(value=out), node))
                if discard:
                    return None
                if not self.returns(fn):
                    raise CompileError(f"{fn.name} has no return value", node)
                return ast.copy_location(ast.Name(id=self.slot), node)
            out.args = self.operands(node.args, before)
        elif isinstance(node, ast.BinOp):
            out.left, out.right = self.operands([node.left, node.right], before)
        elif isinstance(node, ast.Compare) and len(node.ops) == 1:
            out.left, right = self.operands([node.left, *node.comparators], before)
            out.comparators = [right]
        elif isinstance(node, ast.UnaryOp):
            out.operand = self.expr(node.operand, before)
        else:
            raise CompileError("custom call unsupported in this expression", node)
        return out

    def body(self, nodes, fn=None):
        result = []
        for node in nodes:
            out = copy(node)
            if isinstance(node, ast.Return):
                if fn is None or node is not fn.body[-1] or node.value is None:
                    raise CompileError("only a final return with a value is supported", node)
                out = ast.copy_location(ast.Assign(targets=[ast.Name(id=self.slot)],
                                                   value=self.expr(node.value, result)), node)
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                if (isinstance(node.value.func, ast.Name) and node.value.func.id == "wait_until"
                        and self.contains_call(node.value)):
                    raise CompileError("custom instructions cannot be reevaluated inside wait_until; use a game read or comparison", node)
                out.value = self.expr(node.value, result, discard=True)
                if out.value is None:
                    continue
            elif isinstance(node, ast.Assign):
                out.value = self.expr(node.value, result)
            elif isinstance(node, ast.AugAssign) and self.contains_call(node.value):
                if not isinstance(node.target, ast.Name):
                    raise CompileError("expected variable name", node)
                expr = ast.copy_location(ast.BinOp(left=node.target, op=node.op, right=node.value), node)
                out = ast.copy_location(ast.Assign(targets=[node.target], value=self.expr(expr, result)), node)
            elif isinstance(node, ast.For):
                out.iter = self.expr(node.iter, result)
                out.body = self.body(node.body)
            elif isinstance(node, (ast.If, ast.While)):
                if isinstance(node, ast.While) and self.contains_call(node.test):
                    raise CompileError("custom calls in while conditions are unsupported", node.test)
                out.test = self.expr(node.test, result)
                out.body = self.body(node.body)
                out.orelse = self.body(node.orelse)
            result.append(out)
        return result
