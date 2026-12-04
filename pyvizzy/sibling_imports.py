"""Resolve named functions in sibling source files without executing Python."""
import ast
from pathlib import Path

from .errors import CompileError


def merge_sibling_functions(tree, filename):
    if filename == "<string>":
        return
    directory = Path(filename).resolve().parent
    modules = {}
    origins = {n.name: filename for n in tree.body if isinstance(n, ast.FunctionDef)}
    additions = []

    def include(path, name, site):
        if path not in modules:
            try:
                body = ast.parse(path.read_text(encoding="utf-8-sig"), str(path)).body
            except SyntaxError as exc:
                raise CompileError(f"{path}:{exc.lineno}:{exc.offset}: {exc.msg}") from exc
            except (UnicodeError, OSError) as exc:
                raise CompileError(f"cannot read {path.name}: {exc}", site) from exc
            functions = {}
            for stmt in body:
                for child in ast.walk(stmt):
                    child.source_path = str(path)
                if isinstance(stmt, ast.FunctionDef) and not stmt.decorator_list:
                    if stmt.name in functions:
                        raise CompileError(f"duplicate function in {path.name}: {stmt.name}", stmt)
                    functions[stmt.name] = stmt
                elif isinstance(stmt, ast.ImportFrom) and stmt.module == "pyvizzy" and not stmt.level:
                    continue
                elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
                    continue
                else:
                    raise CompileError(f"{path.name}: helper files support functions and pyvizzy imports only", stmt)
            modules[path] = functions
        functions = modules[path]
        if name not in functions:
            raise CompileError(f"{path.name} has no helper function {name!r}", site)
        if name in origins:
            if origins[name] == path:
                return
            raise CompileError(f"function {name!r} already defined in {origins[name]}", site)
        origins[name] = path
        fn = functions[name]
        additions.append(fn)
        for node in ast.walk(fn):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in functions:
                include(path, node.func.id, node)

    for stmt in tree.body:
        if isinstance(stmt, ast.Import):
            for alias in stmt.names:
                if alias.name != "numpy":
                    raise CompileError(
                        f"unsupported import {alias.name!r}; only 'import numpy' is supported", stmt)
            continue
        if not isinstance(stmt, ast.ImportFrom) or stmt.module in ("pyvizzy", "numpy"):
            continue
        if stmt.level:
            raise CompileError("relative imports are not supported", stmt)
        if "." in stmt.module:
            raise CompileError("package imports are not supported", stmt)
        path = directory / (stmt.module + ".py")
        if not path.is_file():
            raise CompileError(f"cannot find sibling module {stmt.module!r}", stmt)
        for alias in stmt.names:
            if alias.asname or alias.name == "*":
                raise CompileError("import sibling functions by name without aliases", stmt)
            include(path, alias.name, stmt)
    tree.body.extend(additions)
