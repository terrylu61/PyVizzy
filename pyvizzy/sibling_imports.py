"""Resolve local modules without importing or executing Python."""
import ast
from copy import deepcopy
from pathlib import Path

from .errors import CompileError


def merge_sibling_functions(tree, filename):
    if filename == "<string>":
        return
    entry = Path(filename).resolve()
    modules = {}
    active = {entry}
    additions = []
    used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    used.update(node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef))

    def load(name, site):
        if "." in name:
            raise CompileError("package imports are not supported", site)
        path = entry.with_name(name + ".py")
        if path in active:
            raise CompileError(f"circular local import of {name!r}", site)
        if path in modules:
            return modules[path]
        if not path.is_file():
            raise CompileError(f"cannot find sibling module {name!r}", site)
        try:
            module = ast.parse(path.read_text(encoding="utf-8-sig"), str(path))
        except SyntaxError as exc:
            raise CompileError(f"{path}:{exc.lineno}:{exc.offset}: {exc.msg}") from exc
        except (OSError, UnicodeError) as exc:
            raise CompileError(f"cannot read {path.name}: {exc}", site) from exc
        for node in ast.walk(module):
            node.source_path = str(path)
        active.add(path)
        symbols = {}
        functions = []
        for stmt in module.body:
            if isinstance(stmt, ast.FunctionDef) and not stmt.decorator_list:
                alias = f"__pv_module_{name}_{stmt.name}"
                while alias in used:
                    alias += "_"
                used.add(alias)
                symbols[stmt.name] = ast.Name(id=alias, ctx=ast.Load())
                functions.append((stmt, alias))
            elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                try:
                    value = ast.literal_eval(stmt.value)
                except (ValueError, TypeError):
                    raise CompileError("module constants require scalar literals", stmt) from None
                if type(value) not in (int, float, bool, str):
                    raise CompileError("module constants require scalar literals", stmt)
                symbols[stmt.targets[0].id] = ast.Constant(value=value)
            elif isinstance(stmt, (ast.Import, ast.ImportFrom)):
                continue
            elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
                continue
            else:
                raise CompileError("helper modules support functions, imports and scalar constants", stmt)
        imported, namespaces = imports(module)
        for stmt, alias in functions:
            rewrite(stmt, {**imported, **symbols}, namespaces)
            stmt.name = alias
            additions.append(stmt)
        active.remove(path)
        modules[path] = symbols
        return symbols

    def imports(module):
        symbols, namespaces = {}, {}
        for stmt in module.body:
            if isinstance(stmt, ast.Import):
                for alias in stmt.names:
                    if alias.name == "numpy":
                        if module is not tree:
                            additions.append(ast.copy_location(ast.Import(names=[alias]), stmt))
                        continue
                    if "." not in alias.name and not entry.with_name(alias.name + ".py").is_file():
                        raise CompileError(f"unsupported import {alias.name!r}; expected a local module or numpy", stmt)
                    namespaces[alias.asname or alias.name] = load(alias.name, stmt)
            elif isinstance(stmt, ast.ImportFrom):
                if stmt.level:
                    raise CompileError("relative imports are not supported", stmt)
                if stmt.module in ("pyvizzy", "numpy"):
                    continue
                exports = load(stmt.module, stmt)
                for alias in stmt.names:
                    if alias.name == "*":
                        raise CompileError("star imports are unsupported; import sibling exports by name", stmt)
                    if alias.name not in exports:
                        raise CompileError(f"{stmt.module} has no export {alias.name!r}", stmt)
                    symbols[alias.asname or alias.name] = exports[alias.name]
        return symbols, namespaces

    def rewrite(fn, symbols, namespaces):
        local = {arg.arg for arg in ast.walk(fn) if isinstance(arg, ast.arg)}
        local.update(node.id for node in ast.walk(fn)
                     if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store))

        class Resolve(ast.NodeTransformer):
            def visit_Name(self, node):
                if isinstance(node.ctx, ast.Load) and node.id in symbols and node.id not in local:
                    return ast.copy_location(deepcopy(symbols[node.id]), node)
                return node

            def visit_Attribute(self, node):
                base = node.value
                if isinstance(base, ast.Name) and base.id in namespaces and base.id not in local:
                    exports = namespaces[base.id]
                    if not isinstance(node.ctx, ast.Load) or node.attr not in exports:
                        raise CompileError(f"unsupported module member {base.id}.{node.attr}", node)
                    return ast.copy_location(deepcopy(exports[node.attr]), node)
                return self.generic_visit(node)

        Resolve().visit(fn)

    symbols, namespaces = imports(tree)
    for stmt in tree.body:
        if isinstance(stmt, ast.FunctionDef):
            rewrite(stmt, symbols, namespaces)
        elif isinstance(stmt, (ast.Assign, ast.AnnAssign)):
            rewrite(stmt, symbols, namespaces)

    functions = {stmt.name: stmt for stmt in additions if isinstance(stmt, ast.FunctionDef)}
    pending = [node.id for node in ast.walk(tree) if isinstance(node, ast.Name)]
    selected = set()
    while pending:
        name = pending.pop()
        if name not in functions or name in selected:
            continue
        selected.add(name)
        pending.extend(node.id for node in ast.walk(functions[name]) if isinstance(node, ast.Name))
    tree.body.extend(stmt for stmt in additions
                     if not isinstance(stmt, ast.FunctionDef) or stmt.name in selected)
