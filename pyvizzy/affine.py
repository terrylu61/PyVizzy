"""Lower fixed-shape arrays and affine operations to scalar Vizzy instructions."""

import ast
from copy import deepcopy
from itertools import product
from math import prod
from .errors import CompileError
from .queries import GROUPED_PROPERTIES, PROPERTY_ALIASES


VECTOR_PROPERTIES = frozenset({
    "Misc.CameraPointing", "Misc.CameraPosition", "Misc.CameraUp",
    "Nav.CraftDirection", "Nav.CraftRight", "Nav.CraftUp", "Nav.East", "Nav.North", "Nav.Position",
    "Target.Position", "Target.Velocity", "Vel.Acceleration", "Vel.AngularVelocity",
    "Vel.Drag", "Vel.Gravity", "Vel.LateralSurfaceVelocity", "Vel.OrbitVelocity", "Vel.SurfaceVelocity",
})
VECTOR_CALLS = frozenset({
    "vec", "game.vector", "vec.norm", "vec.clamp", "vec.cross", "vec.min",
    "Craft.BoundMax", "Craft.BoundMin", "Craft.Position", "Craft.Velocity",
    "Part.LocalToPci", "Part.PciToLocal", "Part.Position",
    "Planet.toLatLongAgl", "Planet.toLatLongAsl", "Planet.toPosition", "Planet.toPositionOverSea",
})


def native_vector(node, names):
    if isinstance(node, ast.Name):
        return node.id in names
    if isinstance(node, ast.Attribute):
        name = ast.unparse(node)
        return (GROUPED_PROPERTIES.get(name) or PROPERTY_ALIASES.get(name) or name) in VECTOR_PROPERTIES
    if isinstance(node, ast.Call):
        name = ast.unparse(node.func)
        if name == "game.read" and node.args and isinstance(node.args[0], ast.Constant):
            return node.args[0].value in VECTOR_PROPERTIES | VECTOR_CALLS
        return name in VECTOR_CALLS
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
        return native_vector(node.left, names) and native_vector(node.right, names)
    return False


def vector_names(function):
    """Find names whose assignments all produce native vectors."""
    assignments = {}
    for node in ast.walk(function):
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name):
                    assignments.setdefault(target.id, []).append(node.value)
        elif isinstance(node, ast.For) and isinstance(node.target, ast.Name):
            assignments.setdefault(node.target.id, []).append(None)

    names = set()
    while True:
        known = {name for name, values in assignments.items()
                 if all(native_vector(value, names) for value in values)}
        if known == names:
            return names
        names = known


def array_literal(node, leaf=None):
    """Infer a rectangular shape and flatten its expressions in row-major order."""
    if not isinstance(node, (ast.List, ast.Tuple)):
        return leaf(node) if leaf else ((), [node])
    if not node.elts:
        raise CompileError("empty arrays are unsupported", node)
    children = [array_literal(child, leaf) for child in node.elts]
    shape = children[0][0]
    if any(child_shape != shape for child_shape, _ in children):
        raise CompileError("array literal must be rectangular", node)
    return (len(children), *shape), [v for _, cells in children for v in cells]


def indices(shape):
    return product(*(range(size) for size in shape))


def offset(shape, index):
    result = 0
    for size, i in zip(shape, index):
        result = result * size + i
    return result


def name_ref(slot):
    return ast.Name(id=slot, ctx=ast.Load())


def lower_affine(tree):
    numpy_names = {alias.asname or alias.name for stmt in tree.body if isinstance(stmt, ast.Import)
                   for alias in stmt.names if alias.name == "numpy"}
    dimensions = {}
    constructors = {"mat34": 12, "vec3": 3}
    operations = {"compose", "transform_point", "transform_direction"}
    shapes = {}
    declarations = []
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    used.update(n.arg for n in ast.walk(tree) if isinstance(n, ast.arg))

    def storage(prefix, count):
        names = []
        for i in range(count):
            name = f"__pv_{prefix}_{i}"
            while name in used:
                name += "_"
            used.add(name)
            names.append(name)
        return names

    def assign(name, value, origin):
        return ast.copy_location(ast.Assign(targets=[ast.Name(id=name, ctx=ast.Store())], value=value), origin)

    def stack_arrays(node, names, slots, sizes, initializers):
        snapshots = {}

        def leaf(value):
            if isinstance(value, ast.Name) and value.id in slots:
                return sizes[value.id], [name_ref(cell) for cell in slots[value.id]]
            if not native_vector(value, names):
                return (), [value]
            sample = storage("native_vec", 1)[0]
            initializers.append(assign(sample, ast.Constant(value=0), value))
            components = [
                ast.Call(func=ast.Attribute(value=name_ref("vec"), attr=axis, ctx=ast.Load()),
                         args=[name_ref(sample)], keywords=[])
                for axis in "xyz"
            ]
            snapshots[id(components[0])] = assign(sample, value, value)
            return (3,), components

        shape, cells = array_literal(node, leaf)
        return shape, cells, snapshots

    # Return array cells through dedicated slots, then copy them to the caller.
    returns = {}
    prefixes = []
    originals = {f.name: deepcopy(f) for f in tree.body if isinstance(f, ast.FunctionDef) and not f.decorator_list}
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef) or fn.decorator_list or not isinstance(fn.body[-1], ast.Return):
            continue
        ret = fn.body[-1]
        value = ret.value
        named = (isinstance(value, ast.Name) and len(fn.body) >= 2
                 and isinstance(fn.body[-2], ast.Assign) and len(fn.body[-2].targets) == 1
                 and isinstance(fn.body[-2].targets[0], ast.Name)
                 and fn.body[-2].targets[0].id == value.id)
        if named:
            value = fn.body[-2].value
        if not (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)
                and value.func.attr == "array" and isinstance(value.func.value, ast.Name)
                and value.func.value.id in numpy_names):
            continue
        if value.keywords or len(value.args) != 1:
            continue
        arg = value.args[0]
        names = vector_names(fn)
        if not isinstance(arg, (ast.List, ast.Tuple)) and not native_vector(arg, names):
            continue
        shape, cells, snapshots = stack_arrays(arg, names, {}, {}, prefixes)
        slots = storage(fn.name + "_result", len(cells))
        returns[fn.name] = slots, shape
        prefixes.extend(assign(s, ast.Constant(value=0), ret) for s in slots)
        writes = []
        for slot, cell in zip(slots, cells):
            if id(cell) in snapshots:
                writes.append(snapshots[id(cell)])
            writes.append(assign(slot, cell, ret))
        fn.body[-(2 if named else 1):] = writes
        fn.body.insert(0, ast.copy_location(ast.Global(names=slots), fn))
    declarations.extend(prefixes)

    for stmt in tree.body:
        if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call):
            call = stmt.value
            if (isinstance(call.func, ast.Attribute) and call.func.attr == "array"
                    and isinstance(call.func.value, ast.Name) and call.func.value.id in numpy_names):
                if (call.keywords or len(call.args) != 1 or not isinstance(call.args[0], (ast.List, ast.Tuple))
                        or len(stmt.targets) != 1 or not isinstance(stmt.targets[0], ast.Name)):
                    raise CompileError("expected name = np.array([...])", stmt)
                shape, values = array_literal(call.args[0])
            elif isinstance(call.func, ast.Name) and call.func.id in constructors:
                size = constructors[call.func.id]
                if len(stmt.targets) != 1 or not isinstance(stmt.targets[0], ast.Name) or len(call.args) != size or call.keywords:
                    raise CompileError(f"{call.func.id} requires {size} positional numeric literals and one target", stmt)
                shape, values = (size,), call.args
            else:
                declarations.append(stmt)
                continue
            name = stmt.targets[0].id
            if name in shapes:
                raise CompileError("duplicate array declaration", stmt)
            dimensions[name] = shape
            shapes[name] = storage(name, len(values))
            for slot, arg in zip(shapes[name], values):
                try:
                    value = ast.literal_eval(arg)
                except (ValueError, TypeError):
                    value = None
                if type(value) not in (int, float):
                    raise CompileError("expected numeric literal", arg)
                declarations.append(assign(slot, arg, stmt))
            continue
        declarations.append(stmt)
    if not shapes and not numpy_names:
        return

    class Expand(ast.NodeTransformer):
        native_names = frozenset()

        def visit_body(self, node):
            previous = self.native_names
            self.native_names = vector_names(node)
            try:
                return self.generic_visit(node)
            finally:
                self.native_names = previous

        def aggregate_call(self, node, fn):
            """Specialize the instruction for the caller's scalar/vector/matrix shapes."""
            call = node.value
            if (call.keywords or len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name)
                    or len(call.args) != len(fn.args.args) or fn.args.defaults or fn.args.vararg
                    or fn.args.kwarg or fn.args.kwonlyargs or fn.args.posonlyargs):
                raise CompileError("expected positional arguments and one result variable", node)
            if fn.name in active or not isinstance(fn.body[-1], ast.Return) or fn.body[-1].value is None:
                raise CompileError("aggregate functions require a final return and cannot recurse", node)
            signature = tuple((len(shapes[a.id]), dimensions[a.id])
                              if isinstance(a, ast.Name) and a.id in shapes else (0, False) for a in call.args)
            key = fn.name, signature
            arguments = []
            for arg, (width, _) in zip(call.args, signature):
                if width:
                    arguments.extend(ast.Name(id=s, ctx=ast.Load()) for s in shapes[arg.id])
                else:
                    arguments.append(self.visit(arg))
            if key not in variants:
                body = deepcopy(fn)
                body.name = storage(fn.name + "_typed", 1)[0]
                old_shapes, old_dimensions = shapes.copy(), dimensions.copy()
                active.add(fn.name)
                try:
                    shapes.clear()
                    dimensions.clear()
                    params = []
                    for param, (width, matrix) in zip(body.args.args, signature):
                        if width:
                            slots = storage(param.arg, width)
                            shapes[param.arg] = slots
                            dimensions[param.arg] = matrix
                            params.extend(ast.arg(arg=s) for s in slots)
                        else:
                            params.append(param)
                    body.args.args = params
                    ret = body.body.pop()
                    result = storage("result", 1)[0]
                    body.body.append(assign(result, ret.value, ret))
                    self.visit_body(body)
                    slots = shapes.get(result, [])
                    shared = storage("out", len(slots))
                    if slots:
                        temporaries.extend(assign(s, ast.Constant(value=0), ret) for s in shared)
                        body.body.insert(0, ast.Global(names=shared))
                        body.body.extend(assign(d, ast.Name(id=s, ctx=ast.Load()), ret)
                                         for d, s in zip(shared, slots))
                    else:
                        body.body.append(ast.copy_location(ast.Return(value=ast.Name(id=result, ctx=ast.Load())), ret))
                    variants[key] = body, shared, dimensions.get(result)
                finally:
                    shapes.clear()
                    shapes.update(old_shapes)
                    dimensions.clear()
                    dimensions.update(old_dimensions)
                    active.remove(fn.name)
            body, shared, matrix = variants[key]
            invoke = ast.copy_location(ast.Call(func=ast.Name(id=body.name, ctx=ast.Load()),
                                                args=arguments, keywords=[]), call)
            if not shared:
                node.value = invoke
                return node
            return [ast.copy_location(ast.Expr(value=invoke), node),
                    *self.copy_result(node, shared, matrix)]

        def destination(self, node, shape):
            if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                raise CompileError("expected one array destination", node)
            dest = node.targets[0].id
            if dest in dimensions and dimensions[dest] != shape:
                raise CompileError(f"incompatible destination shapes: {dimensions[dest]} and {shape}", node)
            if dest not in shapes:
                dimensions[dest] = shape
                shapes[dest] = storage(dest, prod(shape))
                temporaries.extend(assign(s, ast.Constant(value=0), node) for s in shapes[dest])
            return shapes[dest]

        def copy_result(self, node, slots, shape):
            dst = self.destination(node, shape)
            return [assign(d, name_ref(s), node) for d, s in zip(dst, slots)]

        def array_difference(self, node):
            if not isinstance(node, ast.BinOp) or not isinstance(node.op, ast.Sub):
                return None
            if not all(isinstance(operand, ast.Name) and operand.id in shapes
                       for operand in (node.left, node.right)):
                return None
            left, right = node.left.id, node.right.id
            a, b = dimensions[left], dimensions[right]
            rank = max(len(a), len(b))
            x = (1,) * (rank - len(a)) + a
            y = (1,) * (rank - len(b)) + b
            if any(m != n and min(m, n) != 1 for m, n in zip(x, y)):
                raise CompileError(f"incompatible - shapes {a} and {b}", node)
            shape = tuple(max(m, n) for m, n in zip(x, y))
            cells = []
            for index in indices(shape):
                ix = tuple(0 if size == 1 else i for size, i in zip(x, index))
                iy = tuple(0 if size == 1 else i for size, i in zip(y, index))
                cells.append(ast.copy_location(
                    ast.BinOp(name_ref(shapes[left][offset(x, ix)]), ast.Sub(),
                              name_ref(shapes[right][offset(y, iy)])),
                    node,
                ))
            return shape, cells

        def matmul(self, node, left, right):
            a, b = dimensions[left], dimensions[right]
            # NumPy promotes vectors to one row/column, then drops that axis.
            x = (1, *a) if len(a) == 1 else a
            y = (*b, 1) if len(b) == 1 else b
            rank = max(len(x), len(y))
            x = (1,) * (rank - len(x)) + x
            y = (1,) * (rank - len(y)) + y
            if x[-1] != y[-2] or any(m != n and min(m, n) != 1 for m, n in zip(x[:-2], y[:-2])):
                raise CompileError(f"incompatible @ shapes {a} and {b}", node)
            batch = tuple(max(m, n) for m, n in zip(x[:-2], y[:-2]))
            shape = batch + ((x[-2],) if len(a) > 1 else ()) + ((y[-1],) if len(b) > 1 else ())
            cells = []
            for prefix in indices(batch):
                ix = tuple(0 if size == 1 else i for size, i in zip(x, prefix))
                iy = tuple(0 if size == 1 else i for size, i in zip(y, prefix))
                for row, col in indices((x[-2], y[-1])):
                    terms = [ast.BinOp(name_ref(shapes[left][offset(x, (*ix, row, k))]), ast.Mult(),
                                       name_ref(shapes[right][offset(y, (*iy, k, col))]))
                             for k in range(x[-1])]
                    total = terms[0]
                    for term in terms[1:]:
                        total = ast.BinOp(total, ast.Add(), term)
                    cells.append(total)
            if not shape:
                if not isinstance(node.targets[0], ast.Name) or node.targets[0].id in shapes:
                    raise CompileError("vector dot product requires a scalar destination", node)
                return assign(node.targets[0].id, cells[0], node)
            dst = self.destination(node, shape)
            if dst is shapes[left] or dst is shapes[right]:
                scratch = storage("product", len(dst))
                temporaries.extend(assign(s, ast.Constant(value=0), node) for s in scratch)
                return ([assign(s, v, node) for s, v in zip(scratch, cells)]
                        + self.copy_result(node, scratch, shape))
            return [assign(s, v, node) for s, v in zip(dst, cells)]

        def visit_FunctionDef(self, node):
            if not node.decorator_list and any(
                isinstance(n, ast.Name) and n.id in shapes for n in ast.walk(node)
            ):
                raise CompileError("affine storage is supported in event handlers only", node)
            return self.visit_body(node)

        def visit_Expr(self, node):
            call = node.value
            if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                    and call.func.id == "log" and len(call.args) == 1 and not call.keywords):
                value = call.args[0]
                if isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id in returns:
                    result = storage("log_result", 1)[0]
                    setup = self.visit_Assign(assign(result, value, value))
                    call.args[0] = ast.copy_location(name_ref(result), value)
                    statements = setup if isinstance(setup, list) else [setup]
                    return [*statements, self.visit_Expr(node)]
                if isinstance(value, ast.Name) and value.id in shapes:
                    array = dimensions[value.id], [name_ref(cell) for cell in shapes[value.id]]
                else:
                    array = self.array_difference(value)
                if array is not None:
                    shape, cells = array
                    if shape != (3,):
                        raise CompileError("log() can print a whole array only when its shape is (3,)", value)
                    call.args[0] = ast.copy_location(
                        ast.Call(func=name_ref("vec"), args=cells, keywords=[]),
                        value,
                    )
                    return node
            return self.generic_visit(node)

        def visit_Name(self, node):
            if node.id in shapes:
                raise CompileError("use an affine operation or index a component", node)
            return node

        def visit_Subscript(self, node):
            if isinstance(node.value, ast.Name) and node.value.id in shapes:
                slots = shapes[node.value.id]
                shape = dimensions[node.value.id]
                parts = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
                if len(parts) != len(shape):
                    raise CompileError(f"expected {len(shape)} indices for shape {shape}", node)
                index = []
                for part, size in zip(parts, shape):
                    try:
                        value = ast.literal_eval(part)
                    except (ValueError, TypeError):
                        value = None
                    if type(value) is not int or not -size <= value < size:
                        raise CompileError("expected an in-range constant integer index", node)
                    index.append(value % size)
                return ast.copy_location(ast.Name(id=slots[offset(shape, index)], ctx=node.ctx), node)
            return self.generic_visit(node)

        def visit_Assign(self, node):
            call = node.value
            difference = self.array_difference(call)
            if difference is not None:
                shape, cells = difference
                return [assign(slot, cell, node) for slot, cell in zip(self.destination(node, shape), cells)]
            if isinstance(call, ast.Attribute) and call.attr == "T" and isinstance(call.value, ast.Name):
                source = call.value.id
                if source not in shapes:
                    raise CompileError("transpose requires an array", node)
                shape = dimensions[source]
                result_shape = shape[::-1]
                order = [shapes[source][offset(shape, idx[::-1])] for idx in indices(result_shape)]
                dst = self.destination(node, result_shape)
                prefix = []
                if dst is shapes[source]:
                    saved = storage("transpose", len(order))
                    temporaries.extend(assign(s, ast.Constant(value=0), node) for s in saved)
                    prefix = [assign(d, name_ref(s), node) for d, s in zip(saved, order)]
                    order = saved
                return prefix + self.copy_result(node, order, result_shape)
            if isinstance(call, ast.BinOp) and isinstance(call.op, ast.MatMult):
                before = []
                for side in ("left", "right"):
                    operand = getattr(call, side)
                    if ((isinstance(operand, ast.Attribute) and operand.attr == "T")
                            or (isinstance(operand, ast.BinOp) and isinstance(operand.op, ast.MatMult))):
                        name = storage("array_expr", 1)[0]
                        expanded = self.visit_Assign(assign(name, operand, node))
                        before.extend(expanded if isinstance(expanded, list) else [expanded])
                        setattr(call, side, ast.Name(id=name, ctx=ast.Load()))
                if before:
                    return before + self.visit_Assign(node)
            if isinstance(call, ast.Name) and call.id in shapes and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                return self.copy_result(node, shapes[call.id], dimensions[call.id])
            if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id in originals
                    and any(isinstance(a, ast.Name) and a.id in shapes for a in call.args)):
                return self.aggregate_call(node, originals[call.func.id])
            if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id in returns:
                slots, shape = returns[call.func.id]
                return [ast.copy_location(ast.Expr(value=call), node), *self.copy_result(node, slots, shape)]
            if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                    and call.func.attr == "array" and isinstance(call.func.value, ast.Name)
                    and call.func.value.id in numpy_names):
                seq = (ast.List, ast.Tuple)
                if (len(call.args) == 1 and not call.keywords and not isinstance(call.args[0], seq)
                        and isinstance(call.args[0], (ast.Call, ast.Name, ast.Attribute))):
                    native = call.args[0]
                    if isinstance(native, ast.Name) and native.id in shapes:
                        return self.copy_result(node, shapes[native.id], dimensions[native.id])
                    sample = storage("native_vec", 1)[0]
                    temporaries.append(assign(sample, ast.Constant(value=0), node))
                    components = [ast.Call(func=ast.Attribute(value=ast.Name(id="game", ctx=ast.Load()),
                                                              attr=axis, ctx=ast.Load()),
                                           args=[ast.Name(id=sample, ctx=ast.Load())], keywords=[])
                                  for axis in "xyz"]
                    call.args = [ast.List(elts=components, ctx=ast.Load())]
                    return [assign(sample, self.visit(native), node), *self.visit_Assign(node)]
                if (len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name)
                        or call.keywords or len(call.args) != 1 or not isinstance(call.args[0], seq)):
                    raise CompileError("expected name = np.array([...])", node)
                shape, values, snapshots = stack_arrays(call.args[0], self.native_names, shapes,
                                                        dimensions, temporaries)
                self.destination(node, shape)
                dest = node.targets[0].id
                if not any(isinstance(n, ast.Call) or (isinstance(n, ast.Name)
                           and (n.id == dest or n.id in shapes[dest]))
                           for value in values for n in ast.walk(value)):
                    return [assign(s, self.visit(v), node) for s, v in zip(shapes[dest], values)]
                stage = storage("array", len(values))
                temporaries.extend(assign(s, ast.Constant(value=0), node) for s in stage)
                writes = []
                for slot, value in zip(stage, values):
                    if id(value) in snapshots:
                        writes.append(self.visit(snapshots[id(value)]))
                    writes.append(assign(slot, self.visit(value), node))
                return (writes +
                        [assign(d, ast.Name(id=s, ctx=ast.Load()), node) for d, s in zip(shapes[dest], stage)])
            if isinstance(call, ast.BinOp) and isinstance(call.op, ast.MatMult):
                if not all(isinstance(arg, ast.Name) and arg.id in shapes for arg in (call.left, call.right)):
                    raise CompileError("@ requires array operands", call)
                return self.matmul(node, call.left.id, call.right.id)
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id in operations):
                return self.generic_visit(node)
            size = 12 if call.func.id == "compose" else 3
            names = [*node.targets, *call.args]
            if (len(node.targets) != 1 or len(call.args) != 2 or call.keywords or
                    any(not isinstance(n, ast.Name) or n.id not in shapes for n in names)):
                raise CompileError("affine operands and destination must be declared aggregates", node)
            dst, left, right = [shapes[n.id] for n in names]
            if [len(dst), len(left), len(right)] != [size, 12, size]:
                raise CompileError("incompatible affine shapes", node)
            overlap = dst is left or dst is right
            scratch = storage("stage", size) if overlap else dst
            blocks = []
            for i, slot in enumerate(scratch):
                row, col = divmod(i, 4) if size == 12 else (i, 0)
                terms = [f"{left[4*row+k]} * {right[4*k+col if size == 12 else k]}" for k in range(3)]
                if col == 3 or call.func.id == "transform_point":
                    terms.append(left[4*row+3])
                if overlap:
                    temporaries.append(assign(slot, ast.Constant(value=0), node))
                blocks.append(assign(slot, ast.parse(" + ".join(terms), mode="eval").body, node))
            if overlap:
                blocks.extend(assign(d, ast.Name(id=s, ctx=ast.Load()), node) for d, s in zip(dst, scratch))
            return blocks

    temporaries = []
    variants = {}
    active = set()
    # Discover signatures at event call sites before lowering scalar-only definitions.
    tree.body = [s for s in declarations if not isinstance(s, ast.FunctionDef) or s.decorator_list]
    expand = Expand()
    expand.visit(tree)
    specialized = {name for name, _ in variants}
    for fn in declarations:
        if isinstance(fn, ast.FunctionDef) and not fn.decorator_list and fn.name not in specialized:
            tree.body.append(expand.visit(fn))
    tree.body.extend(body for body, _, _ in variants.values())
    tree.body[:0] = temporaries
    ast.fix_missing_locations(tree)
