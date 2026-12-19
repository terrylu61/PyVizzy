# PyVizzy

English | [简体中文](README.zh-CN.md)

See the [Vizzy operation samples](docs/vizzy-operations.md) for native
instruction styles, selector values, and ordered inputs captured from TestVizzy-info.xml.

See the [PyVizzy and Vizzy name mapping](docs/pyvizzy-name-mapping.md) for query names, argument counts, and operation names from the mapping workbook.

PyVizzy v0.1 is a dependency-free prototype compiler from a deliberately small
Python subset to Juno: New Origins Vizzy XML. It is designed for editing source
in VS Code and compiling from a terminal. It does **not** execute Python in the
game.

The prototype emits the native `Program` shape (`Variables`, one or more
`Instructions` threads, and `Expressions`), deterministic block IDs, and UTF-8
with BOM. Its XML spellings were checked against public Juno craft and standalone
program samples.

## Required game mods

If you Compiling Python, binding a program to a craft, and running the standard
Vizzy examples (including Local Log and matrix operations) require **no game mods**.

To fly a craft whose program calls `telemetry_start()` or `telemetry(...)`,
install and enable both mods in Juno before starting the flight:

1. [Juno Harmony](https://www.simplerockets.com/Mods/View/234638/Juno-Harmony) is the required dependency for the socket mod.
2. [Sockets service for Vizzy](https://www.simplerockets.com/Mods/View/298478/Sockets-service-for-Vizzy) provides the in-game socket blocks used to send samples to the PyVizzy CSV recorder.

## Supported Python subset

Numeric expressions support `np.exp(x)` (with `import numpy as np`) and two-argument `max(a, b)`, including in function returns.

- Module-level number, string, and boolean variable declarations
- `@FlightStart`, `@FlightStart()`, or `@event("FlightStart")`
- Simple assignment and `+=`, `-=`, `*=`, `/=`, `%=`, `**=`
- Arithmetic: `+`, `-`, `*`, `/`, `%`, `**`, and unary minus
- Comparisons: `==`, `!=`, `<`, `<=`, `>`, `>=`
- Boolean `and`, `or`, and `not`
- `if` / `else`, `while`, counted loops with `range`, list traversal, and `break`
- Fixed-shape arrays with NumPy-style indexing, transpose, and matrix multiplication
- `wait(seconds)` and `log(value)`. New examples use the current part's Vizzy Local Log. Older scripts may still use `display(value[, duration])`.
- `time()` as an alias for time since launch
- Selected read-only game properties

### Reading game data and issuing controls

Import Vizzy query groups from `pyvizzy`. Read zero-input queries as attributes,
such as `Input.Throttle`. Call queries that take inputs, such as `Part.Mass(0)`.
Type `Input.` or `Part.` in VS Code to browse the available names.

```python
from pyvizzy import Altitude, FlightStart, Input, Part, Set, Vel, log, vec

@FlightStart
def main():
    height = Altitude.AGL
    log(height)
    log(Input.Throttle)
    log(Part.Mass(0))
    log(Vel.VerticalVelocity)
    Set.NavVector(vec(1, 0, 0))
```

Use `Set.Input("throttle", value)` for an input channel, `Set.Target(name)` to
select a target, `Set.TargetHeading("heading", value)` to set a heading, and
`Set.NavSphere("Prograde")` to lock onto a named indicator.
`Set.ActivateGroup(8, False)` turns off activation group 8 and
`ActivateStage()` advances to the next stage. `Set.TimeMode("Normal")` sets
normal game speed. For native vectors, use `vec(x, y, z)`, `vec.x(v)`,
`vec.y(v)`, `vec.z(v)`, and `vec.dot(a, b)`.

### Native vector operations

| Expression | Result |
| --- | --- |
| `vec(x, y, z)` | Construct a 3D vector. |
| `vec.x(v)`, `vec.y(v)`, `vec.z(v)` | Read a component. |
| `a + b`, `a - b`, `-a` | Component-wise addition, subtraction, and negation. |
| `s * v`, `v * s`, `v / s` | Scale by a scalar. Use a nonzero divisor. |
| `vec.norm(v)` | Normalize a nonzero vector. |
| `vec.length(v)` | Return the vector's Euclidean length. |
| `vec.angle(a, b)` | Angle in degrees. |
| `vec.clamp(v, limit)` | Cap the length at a number or another vector’s length. |
| `vec.dot(a, b)` | Scalar dot product. |
| `vec.cross(a, b)` | Vector cross product. |
| `vec.dist(a, b)` | Euclidean distance. |
| `vec.min(a, b)` | Component-wise minimum. |

```python
from pyvizzy import FlightStart, log, vec

@FlightStart
def main():
    v1 = vec(1, 2, 3)
    v2 = vec(4, 5, 6)
    log(v1 + v2)  # (5, 7, 9)
    log(v2 - v1)  # (3, 3, 3)
    log((3 * vec(1, 0, 0) + 4 * vec(0, 1, 0)) / 5)  # (0.6, 0.8, 0)
```

Existing spellings such as `game.read("Input.Throttle")`,
`game.input.throttle`, `game.throttle`, `set_input(...)`, `game.vector(...)`,
and `game.exp(...)` remain supported.

Assignments in an event handler can introduce private variables, such as
`height = Altitude.AGL`. Two handlers can use the same temporary name
independently. Declare shared state such as `airborne = False` at module level.
Assign private variables before reading them on every path through the handler.
The VS Code build task reports located compiler errors in the Problems panel.

## Multi-file programs

Bind the entry file. Local modules in the same directory can export ordinary
functions and scalar literal constants. Use `from arithmetic import twice`,
`from arithmetic import twice as double`, or `import arithmetic as math_helpers`.
Helpers can import other local modules, and two modules may define the same
function name. Builds read the source files without executing them and emit one
Vizzy program. Keep event handlers and mutable shared state in the entry file.
Circular, package, relative, and star imports are unsupported.

The [filter and PID example](examples/control_math/filter_and_pid.py) uses
the same pure functions from two events. Each event keeps its own filtered
value, bounded integral, and previous error.

The reusable [controller functions](examples/control_math/controllers.py)
expose `low_pass`, `pid_integral`, and `pid_output`. Pass the sample interval
and filter time constant in seconds. Each step updates the filtered value and
the bounded integral, then computes the output using the previous error and
saves the current error for the next step. The demo logs both channels.
Its [scalar helpers](examples/control_math/scalar_math.py) include `clamp`,
`rate_limit`, `wrap_angle`, `lerp`, and `deadband`.

```console
python -m pyvizzy compile examples/control_math/filter_and_pid.py -o examples/generated/filter_and_pid.xml
```

## Example programs

| Start with | What to look for |
| --- | --- |
| [Counter](examples/loop_while_counter.py) | An event-local variable, a loop, and three local log entries |
| [Functions](examples/functions_nested_calls.py) | A function returning a value and an instruction logging the sum |
| [Multiple files](examples/multi_file/import_sibling_function.py) | A helper imported into the entry file |
| [Filter and PID](examples/control_math/filter_and_pid.py) | Two events reuse the same functions and keep independent state |
| [Rolling altitude](examples/list_rolling_mean_altitude.py) | A list of recent samples |
| [Matrix rotation](examples/matrix_rotate_vector.py) | A quarter turn applied to a vector |
| [Batched matrix multiplication](examples/matrix_batched_product.py) | Apply two 2×4 matrices to the same four-component vector |
| [Telemetry](examples/telemetry_record_altitude.py) | Named samples sent to the CSV recorder |
| [Activation groups](examples/event_wait_for_activation_group.py) | Wait for AG1 before logging |
| [Timed wait](examples/timing_wait_then_log.py) | Wait eight seconds before logging |
| [Counted loop](examples/loop_range_with_break.py) | Leave a range loop early |
| [Boolean variables](examples/variables_boolean_initial_values.py) | Read true and false initial values |
| [Local variables](examples/functions_local_scope.py) | Keep function-local values separate across calls |
| [List traversal](examples/list_mean_altitude.py) | Compute mean altitude from a list |
| [Text comparison](examples/strings_compare_target_name.py) | Compare text and check whether the target name is empty |
| [Variable rotation](examples/matrix_rotate_by_variable_angle.py) | Rotate a vector through several angles |
| [Matrix return value](examples/matrix_return_from_function.py) | Return independent matrices from function calls |
| [Transform function](examples/matrix_vector_function_args.py) | Pass a matrix and vector to a function |
| [Craft and part axes](examples/coordinates_compare_craft_and_part_axes.py) | Compare craft-frame and part-frame coordinates |
| [Coordinate round trip](examples/coordinates_world_craft_roundtrip.py) | Transform a direction to craft coordinates and back |

## Quick start

Use `Nav.CraftHeading` for a measured property. Pass query inputs in native
order, as in `Part.LocalToPci(0, vec(1, 0, 0))` and
`Planet.radius(Orbit.Planet)`. Read an activation group with
`ActivationGroup(1)`. Native Vizzy vectors and fixed-size NumPy arrays have
separate operations.

Python 3.9 or newer is sufficient; the compiler has no runtime dependencies.

```console
python -m pyvizzy compile examples/loop_while_counter.py -o examples/generated/loop_while_counter.xml
```

The example writes 1, 2, and 3 to the local log at one-second intervals.

To install an editable command locally:

```console
python -m pip install -e .
pyvizzy compile examples/loop_while_counter.py -o counter.xml
```

## Game API reference

The compiler accepts only names that are registered in the repository, and no
documentation is generated. These files are the reference:

| What | Where | Size |
| --- | --- | --- |
| `game.read(...)` query names, each with its XML style and input count | `pyvizzy/queries.py` | 159: 75 take no input, 81 take one, 3 take two |
| The same names as type stubs, so an editor can check them | `pyvizzy/_game.pyi` | 159, argument counts identical to `queries.py` |
| Public Python names and their Vizzy equivalents | `pyvizzy/queries.py`, `PYTHON_QUERY_NAMES` | 159 |
| Instruction blocks: tag, style, selector, ordered inputs | [Vizzy operation samples](docs/vizzy-operations.md) | captured from TestVizzy-info.xml |

`TestVizzy-info.xml` is exported from the game and is not in this repository;
`queries.py` is the checked-in snapshot. Query names are case-sensitive. The
prefixes and their counts are `Planet` 38, `Craft` 26, `Part` 16, `Input` 13,
`Nav` 12, `Misc` 9, `Vel` 9, `Orbit` 8, `Atmosphere` 6, `Time` 5, `Fuel` 4,
`Target` 4, `Altitude` 2, `Terrain` 2, plus `ActivationGroup`, `Name`,
`Performance`, and `Raycast` with one each.

`queries.py` and `_game.pyi` hold one list in two forms. Change both together.

String arguments accept these values:

| Call | Literal values |
| --- | --- |
| `Set.Input(name, value)` | `roll`, `pitch`, `yaw`, `throttle`, `brake`, `slider1`–`slider4`, `translateForward`, `translateRight`, `translateUp`, `translationMode` |
| `Set.TargetHeading(property, value)` | `heading`, `pitch`, `pid-pitch`, `pid-roll` |
| `Set.NavSphere(indicator)` | `None`, `Prograde`, `Retrograde`, `Target`, `BurnNode`, `Current`. Use `Set.NavVector(direction)` for a vector. |
| `Set.TimeMode(mode)` | `Normal`, `Paused`, `SlowMotion`, `FastForward`, `TimeWarp1`–`TimeWarp10` |

### Editor support

`pyvizzy` ships `py.typed` and `_game.pyi`. Pylance or Pyright completes the
`game.` attributes and the intrinsics such as `log` and `set_input`, and shows
their docstrings on hover. `game.read(` offers three overloads, one per input
count.

`Literal` parameters are not autocompleted, so `game.read("` prompts nothing;
look the name up in `queries.py`. A wrong name still fails at compile time with
a located error:

```console
pyvizzy: error: source.py:5:9: unknown game query 'Nav.Bogus'
```

Argument counts, `game.<attribute>`, the string arguments above, and the closed
set of reserved function names are checked the same way.

## Build from VS Code on Windows

Open the project folder, save the active Python file, and press `Ctrl+Shift+B`.
The task runs `python -m pyvizzy build <active-file>`. Bindings in
`pyvizzy.json` select the craft and map each source path to one part ID.
Paths in the configuration are relative to the project file.

| Active file | TestVizzy host | Expected behavior on flight start |
| --- | --- | --- |
| `examples/loop_while_counter.py` | 0, command disc | Count to three |
| `examples/timing_wait_then_log.py` | 1, command chip | Log `Timer complete` after eight seconds |

Each build updates the bound program in the craft and writes its standalone
XML to the source folder's `generated` directory. The first in-place build
retains the original craft as `TestVizzy.xml.bak`; later builds leave that
backup unchanged. Reload TestVizzy in Juno and start a new flight to run both
programs.

## Bind a host and record telemetry

In VS Code, choose **Terminal → Run Task → PyVizzy: Open Bindings**. The task uses the python command on PATH and opens the workspace project. From a terminal, run `python -m pyvizzy bindings` in the project folder. Select the craft
XML, the Python source, and the target part. The host list includes parts with
an existing flight program and command pods. Selecting a command pod without
a program lets PyVizzy create one when it writes the craft.

The window speaks English or Chinese. On Windows, `PyVizzy-Bindings.cmd` opens
the English window and `PyVizzy-Bindings.zh-cn.cmd` the Chinese one; from a
terminal, add `--lang en` or `--lang zh`. Without `--lang` the window follows
the system language.

1. Enable both [required telemetry mods](#required-game-mods). In your script,
   call `telemetry_start()` once, then call `telemetry(...)` for each sample.
   Use the same named numeric fields in the same order throughout the flight.
   The first sample and every 32 samples thereafter send a separate header.
   Use one FlightStart thread to publish telemetry.
   Data frames contain values in header order. The recorder also reads legacy
   PV1 frames and waits for the next header if connected mid-flight.
   See [the working example](examples/telemetry_record_altitude.py).
2. Click **Save and write to craft** (**保存并写入 craft** in the Chinese
   window). When the compiled program sends telemetry, the binding window
   starts a recorder automatically. Keep the window open, reload the saved
   craft in the game, and start the flight.
3. The status changes from **Waiting for game telemetry** to **Recording** when
   data reaches the CSV. Click **Stop telemetry** to stop. Closing the binding
   window also stops its recorder.

Automatic recordings go in the `telemetry/` folder beside `pyvizzy.json`.
For example, `telemetry/L1_20261201_143052_123456.csv` contains the craft
name and the recorder's local start date and time, including six microsecond
digits. Earlier recordings stay in their original locations.

For a VS Code task or CLI build, start the recorder separately. The following
command waits for the game to open the local telemetry port (10809), then
writes to the filename you chose. Use a new filename for each recording.
Press Ctrl+C to stop.

```powershell
python -m pyvizzy record --wait -o yz9_flight04.csv
```

## Multidimensional arrays

Inside a FlightStart handler, `v = np.array(game.read("Nav.North"))`
samples a native game vector once and extracts its three components.
Use a vector-valued expression here. For 3×3 matrices use `Rt = R.T`
or `world = R.T @ local`. Transpose reverses a frame transform when the
axes form an orthonormal basis. See `examples/coordinates_world_craft_roundtrip.py`.

To stack three native vectors as rows, write `R = np.array([right, up, forward])`.
This produces a 3×3 matrix when each row comes from `vec(...)` or a vector-valued
query such as `Nav.CraftRight`. Wrapping each vector in its own list adds a
dimension, so `np.array([[right], [up], [forward]])` has shape `(3, 1, 3)`.
After `local = R @ n`, `log(local)` prints a shape-`(3,)` result as one
native Vizzy vector. Subtract two arrays element by element with `delta = world - north`,
or log a three-component difference directly with `log(world - north)`.
Array subtraction supports broadcasting over singleton dimensions. For other
log output shapes, print individual components with indices.

For larger arrays, write ordinary nested literals with `np.array`. PyVizzy
infers a fixed shape from nonempty rectangular lists or tuples. Array cells
are stored in row-major order. Read a scalar with constant indices such as
`A[3, 0]` or `B[1, 0, 2]`. Negative indices count from the end of each axis.
Assign a product with `C = A @ B`. The final two axes are matrix dimensions;
leading batch axes broadcast when equal or singleton. Vector operands support
dot products and matrix-vector products. Transpose (`A.T`) reverses the axes.
Use a fresh destination when the result shape changes. Dynamic shapes, slices,
and empty dimensions are outside this subset.

For example, the leading dimension in `matrices` selects one of two 2×4
matrices. Multiplication by a four-component vector produces a 2×2 array.

```python
import numpy as np
from pyvizzy import FlightStart, log

matrices = np.array([[[1, 0, 0, 1], [0, 1, 0, 1]],
                     [[2, 0, 0, 0], [0, 2, 0, 0]]])
point = np.array([3, 4, 5, 1])

@FlightStart
def main():
    projected = matrices @ point
    log(projected[0, 0])  # 4
    log(projected[1, 1])  # 8
```

Compile the complete example from the project folder:

```console
python -m pyvizzy compile examples/matrix_batched_product.py -o examples/generated/matrix_batched_product.xml
```

The compiler expands these operations into scalar Vizzy blocks. The game
requires no NumPy installation. Existing scripts can still use `mat34`.

## Game compatibility record

| Example | Verification |
| --- | --- |
| [World/craft round trip](examples/coordinates_world_craft_roundtrip.py) | In-game local logs showed errors below 1e-14 per component across five samples. |
| [Batched matrix product](examples/matrix_batched_product.py) | Compiled and replayed in compiler tests. The four output values were 4, 5, 6, and 8. |

### Test expressions without starting Juno

For a Vizzy expression with known inputs, compile it to XML and evaluate the
expression with the installed game's `ModApi.dll`. On Windows, we used
PowerShell to load the DLL and call the expression's `Evaluate()` method.
Juno's evaluator returned `(5, 7, 9)` for `vec(1, 2, 3) + vec(4, 5, 6)`
and `(3, 5, 6)` for `vec(4, 7, 9) - vec(1, 2, 3)`.

Flight tests are still needed to verify game-state queries such as
`Nav.North` and `Part.PciToLocal`, control inputs, and timing across events.

## Safe craft-copy injection

To build a separate craft copy instead, specify a distinct output path:

```console
python -m pyvizzy compile examples/loop_while_counter.py -o counter.xml \
  --inject path/to/original-craft.xml \
  --craft-output path/to/counter-demo-copy.xml
```

The source craft is parsed read-only and is never overwritten. If a craft has
multiple `FlightProgram` parts, select one with `--part-id ID`. The existing
`FlightProgram` wrapper and its settings are preserved; only its child
`Program` is replaced in the copy.

## Generated XML excerpt

The counter example produces blocks in this native form (IDs abbreviated):

```xml
<Program name="counter">
  <Variables>
    <Variable name="counter" number="0" />
  </Variables>
  <Instructions>
    <Event id="0" style="flight-start" event="FlightStart" pos="-10,-20" />
    <While id="..." style="while">
      <Comparison op="l" style="op-lt">...</Comparison>
      <Instructions>...</Instructions>
    </While>
  </Instructions>
  <Expressions />
</Program>
```

Run the full test suite with:

```console
python -m unittest discover -v
```

## v0.1 limitations

Plain Python functions compile to Vizzy Custom Instructions. Positional
parameters are read-only local references. A final `return expression`
writes to a generated per-program result variable. The compiler saves
intermediate values when a later call could overwrite them.
See `examples/functions_nested_calls.py` for nested calls expected to log 7.
Compile it with `python -m pyvizzy compile examples/functions_nested_calls.py -o examples/generated/functions_nested_calls.xml`.
This mapping follows the two-parameter custom instruction in TestVizzy.
In-game execution of the generated function demo is pending.

Multiple FlightStart handlers can call the same pure scalar function. The
compiler gives each handler its own function storage and return slots.
Functions with side effects or shared-state access require a single owner.
Calls must be acyclic.
Assignments in custom functions create function-private storage. Initialize each
local on every path before reading it. Use `global name` to update a shared
module variable. Parameters remain read-only. See `examples/functions_local_scope.py`.
Optional parameters with literal defaults are supported (`def f(x=1)`); a call may
omit trailing arguments to use their defaults.
Early returns, keyword arguments, and custom
calls inside short-circuit expressions or while conditions are unsupported.

- Counted loops support `range(stop)` and `range(start, stop, step)`. Bounds are evaluated once and must yield integers. The optional step is a nonzero integer literal. The stop value is excluded. Use `break` to exit the innermost loop. See [counted loops](examples/loop_range_with_break.py).
- Unsupported features include loop `else`, `continue`,
  imports at runtime, classes, exceptions, comprehensions, chained comparisons,
  or Python libraries.
- Event-local variables must be assigned on every path before use.
- `FlightStart` is the supported event. Control instructions include `set_input`, `activate_group`, and `activate_stage`.
- XML structural tests cannot prove editor or runtime compatibility. Final
  verification requires importing the generated XML into the target Juno
  version and inspecting/running the blocks in game.

## Development and licensing

The implementation uses only Python's standard library and does not copy code
from third-party Vizzy projects. It is released under the MIT License. The
source lives at https://github.com/terrylu61/PyVizzy.

