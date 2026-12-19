# PyVizzy

[English](README.md) | 简体中文

原生指令风格、选择器取值和按顺序排列的输入，见 [Vizzy 操作示例](docs/vizzy-operations.md)（抓取自 TestVizzy-info.xml）。

查询名称、参数个数和函数用法见 [PyVizzy 与 Vizzy 名称对照](docs/pyvizzy-name-mapping.md)。

PyVizzy v0.1 是一个无第三方依赖的原型编译器，把一个刻意做小的 Python 子集编译成 Juno: New Origins 的 Vizzy XML。它面向「用 VS Code 编辑源码、在终端里编译」的工作流。它**不会**在游戏里执行 Python。

原型输出原生的 `Program` 结构（`Variables`、一条或多条 `Instructions` 线程，以及 `Expressions`），生成确定性的 block ID，并使用带 BOM 的 UTF-8。其中的 XML 拼写已对照公开的 Juno craft 和独立程序样例核对过。

## 必须安装的游戏 mod

编译 Python 源码、把程序绑定到 craft、运行标准的 Vizzy 示例（包括 Local Log 和矩阵运算）都**不需要任何游戏 mod**。

如果要飞一架程序里调用了 `telemetry_start()` 或 `telemetry(...)` 的 craft，则需在开始飞行前，先在 Juno 里安装并启用这两个 mod：

1. [Juno Harmony](https://www.simplerockets.com/Mods/View/234638/Juno-Harmony)：socket mod 的必需依赖。
2. [Sockets service for Vizzy](https://www.simplerockets.com/Mods/View/298478/Sockets-service-for-Vizzy)：提供游戏内的 socket block，用来把采样发送给 PyVizzy 的 CSV 录制器。

## 支持的 Python 子集

数值表达式支持 `np.exp(x)` 和双参数 `max(a, b)`，函数返回值里同样可用。

- 模块级的数字、字符串、布尔变量声明
- `@FlightStart`、`@FlightStart()` 或 `@event("FlightStart")`
- 简单赋值，以及 `+=`、`-=`、`*=`、`/=`、`%=`、`**=`
- 算术：`+`、`-`、`*`、`/`、`%`、`**`，以及一元负号
- 比较：`==`、`!=`、`<`、`<=`、`>`、`>=`
- 布尔 `and`、`or`、`not`
- `if` / `else`、`while`、用 `range` 的计数循环、列表遍历，以及 `break`
- 定形数组，支持 NumPy 风格索引、转置和矩阵乘法
- `wait(seconds)` 和 `log(value)`。新示例使用当前部件的 Vizzy Local Log；较早的脚本仍可使用 `display(value[, duration])`。
- `time()`，等价于起飞后经过的时间
- 部分只读的游戏属性

### 读取游戏数据与发送指令

从 `pyvizzy` 导入 Vizzy 查询分组。零参数查询直接读取属性，例如
`Input.Throttle`。需要参数的查询写成函数调用，例如 `Part.Mass(0)`。
在 VS Code 里输入 `Input.` 或 `Part.` 可以查看可用名称。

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

用 `Set.Input("throttle", value)` 写入油门，用 `Set.Target(name)` 选择目标，
用 `Set.TargetHeading("heading", value)` 设置航向，用 `Set.NavSphere("Prograde")`
锁定导航球方向。`Set.ActivateGroup(8, False)` 关闭第 8 组，`ActivateStage()`
进入下一级，`Set.TimeMode("Normal")` 恢复正常时间速度。

用 `vec(x, y, z)` 构造原生向量，`vec.x(v)`、`vec.y(v)`、`vec.z(v)` 读取
分量，`vec.dot(a, b)` 计算点积。导入 `numpy as np` 后可用 `np.exp(x)`。

### 原生向量操作

| 写法 | 结果 |
| --- | --- |
| `vec(x, y, z)` | 构造三维向量。 |
| `vec.x(v)`, `vec.y(v)`, `vec.z(v)` | 读取指定分量。 |
| `a + b`, `a - b`, `-a` | 逐分量相加、相减和取负。 |
| `s * v`, `v * s`, `v / s` | 用标量缩放，除数须非零。 |
| `vec.norm(v)` | 将非零向量归一化。 |
| `vec.length(v)` | 返回向量的欧氏长度。 |
| `vec.angle(a, b)` | 两个向量的夹角，单位为度。 |
| `vec.clamp(v, limit)` | 限制模长，上限可用数值或另一个向量的模长。 |
| `vec.dot(a, b)` | 点积，返回标量。 |
| `vec.cross(a, b)` | 叉积，返回向量。 |
| `vec.dist(a, b)` | 欧氏距离。 |
| `vec.min(a, b)` | 逐分量取较小值。 |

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

`game.read(...)`、`game.input.throttle`、`game.throttle`、`set_input(...)`、
`game.vector(...)` 和 `game.exp(...)` 等旧写法仍可使用。

事件处理器里的赋值会创建私有变量，例如 `height = Altitude.AGL`。两个处理器可以各自独立地使用同名临时变量。像 `airborne = False` 这种共享状态要声明在模块级。私有变量必须在处理器的每条路径上都先赋值再读取。VS Code 的构建任务会把定位好的编译错误显示在 Problems 面板。

## 多文件程序

绑定入口文件。同目录的模块可以导出普通函数和标量字面量常量，并可导入其他同目录模块。支持 `from arithmetic import twice`、`from arithmetic import twice as double` 和 `import arithmetic as helpers`。不同模块可以定义同名函数。构建时读取源码并生成一份 Vizzy 程序，事件和可变共享状态放在入口文件。循环导入、包导入、相对导入和星号导入暂不支持。

[低通滤波和 PID 示例](examples/control_math/filter_and_pid.py)由两个事件调用同一套纯函数，各自保存滤波值、限幅积分量和上一轮误差，并将两路结果写入 Local Log。

[控制函数模块](examples/control_math/controllers.py)提供 `low_pass`、`pid_integral` 和 `pid_output`。采样间隔和滤波时间常数都用秒。每轮先更新滤波值和限幅积分，再用上一轮误差计算输出，最后保存本轮误差。[标量工具模块](examples/control_math/scalar_math.py)还提供 `clamp`、`rate_limit`、`wrap_angle`、`lerp` 和 `deadband`。

```console
python -m pyvizzy compile examples/control_math/filter_and_pid.py -o examples/generated/filter_and_pid.xml
```

## 示例程序

| 从这里开始 | 看点 |
| --- | --- |
| [计数器](examples/loop_while_counter.py) | 一个事件内局部变量、一个循环，以及三条本地日志 |
| [函数](examples/functions_nested_calls.py) | 一个返回值的函数，以及把和记入日志的指令 |
| [多文件](examples/multi_file/import_sibling_function.py) | 入口文件导入的辅助文件 |
| [滤波和 PID](examples/control_math/filter_and_pid.py) | 两个事件复用函数并各自保存状态 |
| [滚动高度](examples/list_rolling_mean_altitude.py) | 最近若干采样的列表 |
| [矩阵旋转](examples/matrix_rotate_vector.py) | 对向量施加四分之一转 |
| [批量矩阵乘法](examples/matrix_batched_product.py) | 把两个 2×4 矩阵作用于同一个四分量向量 |
| [遥测](examples/telemetry_record_altitude.py) | 发送到 CSV 录制器的具名采样 |
| [激活组](examples/event_wait_for_activation_group.py) | 等 AG1 之后再记日志 |
| [定时等待](examples/timing_wait_then_log.py) | 等八秒后再记日志 |
| [计数循环](examples/loop_range_with_break.py) | 提前跳出 range 循环 |
| [布尔变量](examples/variables_boolean_initial_values.py) | 读取 true / false 初始值 |
| [局部变量](examples/functions_local_scope.py) | 跨调用保持函数内的局部值相互独立 |
| [列表遍历](examples/list_mean_altitude.py) | 由列表计算平均高度 |
| [文本比较](examples/strings_compare_target_name.py) | 比较文本并检查目标名称是否为空 |
| [变量角度旋转](examples/matrix_rotate_by_variable_angle.py) | 用多个角度旋转向量 |
| [矩阵返回值](examples/matrix_return_from_function.py) | 从函数调用返回相互独立的矩阵 |
| [变换函数](examples/matrix_vector_function_args.py) | 把矩阵和向量传给函数 |
| [Craft 与部件坐标轴](examples/coordinates_compare_craft_and_part_axes.py) | 比较 craft 坐标系与部件坐标系 |
| [坐标往返](examples/coordinates_world_craft_roundtrip.py) | 把方向变换到 craft 坐标再转回来 |

## 快速开始

用 `Nav.CraftHeading` 读取航向。查询参数按 Vizzy 的顺序传入，例如
`Part.LocalToPci(0, vec(1, 0, 0))` 和 `Planet.radius(Orbit.Planet)`。
用 `ActivationGroup(1)` 读取激活组状态。原生 Vizzy 向量和定长 NumPy 数组各有自己的操作。

Python 3.9 或更高版本足够；编译器没有运行时依赖。

```console
python -m pyvizzy compile examples/loop_while_counter.py -o examples/generated/loop_while_counter.xml
```

该示例会以一秒间隔向本地日志写入 1、2、3。

要在本地安装一个可编辑的命令：

```console
python -m pip install -e .
pyvizzy compile examples/loop_while_counter.py -o counter.xml
```

## 游戏 API 参考

编译器只接受仓库里登记过的名字，也没有自动生成的文档。下面这几个文件就是参考：

| 内容 | 位置 | 规模 |
| --- | --- | --- |
| `game.read(...)` 的查询名，以及每个名字的 XML style 和输入个数 | `pyvizzy/queries.py` | 159 条：0 参 75、1 参 81、2 参 3 |
| 同一份清单的类型存根，供编辑器检查 | `pyvizzy/_game.pyi` | 159 条，参数个数与 `queries.py` 完全一致 |
| Python 查询名称及对应的 Vizzy 名称 | `pyvizzy/queries.py` 中的 `PYTHON_QUERY_NAMES` | 159 个 |
| 指令 block 的 tag、style、选择器、有序输入 | [Vizzy 操作示例](docs/vizzy-operations.md) | 抓取自 TestVizzy-info.xml |

`TestVizzy-info.xml` 由游戏导出，不在本仓库；`queries.py` 是它的固化快照。查询名区分大小写。按前缀分组如下：`Planet` 38、`Craft` 26、`Part` 16、`Input` 13、`Nav` 12、`Misc` 9、`Vel` 9、`Orbit` 8、`Atmosphere` 6、`Time` 5、`Fuel` 4、`Target` 4、`Altitude` 2、`Terrain` 2，另有 `ActivationGroup`、`Name`、`Performance`、`Raycast` 各 1 条。

`queries.py` 和 `_game.pyi` 是同一份清单的两种形式，改动时要一起改。

字符串参数只接受下列取值：

| 调用 | 允许的字面量 |
| --- | --- |
| `Set.Input(name, value)` | `roll`、`pitch`、`yaw`、`throttle`、`brake`、`slider1`–`slider4`、`translateForward`、`translateRight`、`translateUp`、`translationMode` |
| `Set.TargetHeading(property, value)` | `heading`、`pitch`、`pid-pitch`、`pid-roll` |
| `Set.NavSphere(indicator)` | `None`、`Prograde`、`Retrograde`、`Target`、`BurnNode`、`Current`；用 `Vector` 时还要再传一个方向 |
| `Set.TimeMode(mode)` | `Normal`、`Paused`、`SlowMotion`、`FastForward`、`TimeWarp1`–`TimeWarp10` |

### 编辑器支持

`pyvizzy` 自带 `py.typed` 和 `_game.pyi`。Pylance 或 Pyright 会补全 `game.` 下的属性和 `log`、`set_input` 这类内置函数，并在 hover 时显示 docstring。`game.read(` 会给出三个重载，分别对应三种输入个数。

`Literal` 参数不会触发自动补全，所以在 `game.read("` 之后不会弹出候选，名字要查 `queries.py`。写错名字仍会在编译期失败，报出带位置的信息：

```console
pyvizzy: error: source.py:5:9: unknown game query 'Nav.Bogus'
```

参数个数、`game.<attribute>`、上表中的字符串参数，以及保留函数名的封闭集合，都按同样方式检查。

## 在 Windows 上用 VS Code 构建

打开项目文件夹，保存当前活动的 Python 文件，然后按 `Ctrl+Shift+B`。该任务会运行 `python -m pyvizzy build <active-file>`。`pyvizzy.json` 里的绑定用来指定 craft，并把每个源文件映射到一个部件 ID。配置里的路径都相对于项目文件。

| 当前活动文件 | TestVizzy 宿主 | 飞行开始时预期行为 |
| --- | --- | --- |
| `examples/loop_while_counter.py` | 0，指令盘 | 数到三 |
| `examples/timing_wait_then_log.py` | 1，指令芯片 | 八秒后记录 `Timer complete` |

每次构建都会更新 craft 里绑定的程序，并把独立的 XML 写到源码目录下的 `generated` 文件夹。首次就地构建会把原 craft 保留为 `TestVizzy.xml.bak`（仅首次创建，之后不会覆盖）。在 Juno 里重新加载 TestVizzy 并开始新飞行，即可运行这两个程序。

## 绑定宿主并录制遥测

在 VS Code 里选择 **Terminal → Run Task → PyVizzy: Open Bindings**。该任务使用 PATH 上的 python 命令，并打开工作区项目。也可以在终端里进入项目文件夹运行 `python -m pyvizzy bindings`。依次选择 craft 的 XML、Python 源文件和目标部件。宿主列表里包含已有飞行程序的部件，以及指令舱。选中一个还没有程序的指令舱时，PyVizzy 会在写入 craft 时替它创建一个。

窗口有英文和中文两种。Windows 下双击 `PyVizzy-Bindings.cmd` 打开英文窗口，双击 `PyVizzy-Bindings.zh-cn.cmd` 打开中文窗口；在终端里用 `--lang en` 或 `--lang zh` 指定。不带 `--lang` 时跟随系统语言。

1. 启用那两个[必需的遥测 mod](#必须安装的游戏-mod)。脚本里调用一次 `telemetry_start()`，然后每个采样调用一次 `telemetry(...)`。整个飞行过程中要保持具名数值字段的名称和顺序一致。参见[可用的示例](examples/telemetry_record_altitude.py)。
2. 点击 **保存并写入 craft**。当编译出的程序会发送遥测时，绑定窗口会自动启动录制器。保持窗口打开，在游戏里重新加载已保存的 craft，然后开始飞行。
3. 数据到达 CSV 后，状态会从 **等待游戏遥测** 变为 **正在记录**。点击 **停止遥测** 即可停止。关闭绑定窗口同样会停止它的录制器。

自动录制文件放在 `pyvizzy.json` 旁边的 `telemetry/` 文件夹里。例如 `telemetry/L1_20261201_143052_123456.csv` 包含 craft 名称和录制器本地启动日期时间，精确到六位微秒。更早的录制文件仍留在原位置。

由一个 FlightStart 线程负责发送遥测。首条样本发送表头，之后每隔 32 条样本重发表头，数据帧按字段顺序传数值。中途连接的录制器会等到下一张表头，也可以读取旧版 PV1 数据。

如果是用 VS Code 任务或 CLI 构建，则需要单独启动录制器。下面的命令会等待游戏打开本地遥测端口（10809），然后写入你指定的文件名。每次录制请换一个新文件名。按 Ctrl+C 停止。

```powershell
python -m pyvizzy record --wait -o yz9_flight04.csv
```

## 多维数组

在 FlightStart 处理器里，`v = np.array(game.read("Nav.North"))` 会对原生游戏向量采样一次，并取出它的三个分量。这里要用向量取值的表达式。3×3 矩阵则用 `Rt = R.T` 或 `world = R.T @ local`。当各轴构成正交基时，转置可以反转坐标变换。参见 `examples/coordinates_world_craft_roundtrip.py`。

用 `R = np.array([right, up, forward])` 把三个原生向量按行堆成 3×3 矩阵。每行可以来自 `vec(...)` 或 `Nav.CraftRight` 这类返回向量的查询。给每个向量再套一层列表会增加一维，`np.array([[right], [up], [forward]])` 的形状是 `(3, 1, 3)`。

`local = R @ n` 得到形状为 `(3,)` 的结果时，可以直接用 `log(local)` 将它作为一个 Vizzy 向量打印。两个数组可用 `delta = world - north` 逐元素相减，长度为 1 的维度可广播。三分量差值可以直接写 `log(world - north)`。其他形状的数组可以用索引打印分量。

更大的数组用 `np.array` 写普通嵌套字面量。PyVizzy 会从非空矩形列表或元组推断出定形。数组单元按行主序存储。用常量索引读取标量，例如 `A[3, 0]` 或 `B[1, 0, 2]`。负索引从每个轴的末尾开始数。用 `C = A @ B` 赋值一个乘积。最后两个轴是矩阵维度；前导的批量轴在相等或为单例时广播。向量操作数支持点积和矩阵-向量乘法。转置（`A.T`）反转各轴。结果形状变化时要使用新的目标变量。动态形状、切片和空维度不在这个子集内。

例如，`matrices` 的前导维度用来从两个 2×4 矩阵中选一个。再乘一个四分量向量，就得到一个 2×2 数组。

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

在项目文件夹里编译完整示例：

```console
python -m pyvizzy compile examples/matrix_batched_product.py -o examples/generated/matrix_batched_product.xml
```

编译器会把这些运算展开成标量 Vizzy block。游戏端不需要安装 NumPy。已有脚本仍可继续使用 `mat34`。

## 游戏兼容性记录

| 示例 | 验证情况 |
| --- | --- |
| [世界/ craft 坐标往返](examples/coordinates_world_craft_roundtrip.py) | 游戏内本地日志显示，五个采样中每个分量的误差都低于 1e-14。 |
| [批量矩阵乘法](examples/matrix_batched_product.py) | 已编译并在编译器测试中回放。四个输出值是 4、5、6 和 8。 |

### 无需启动 Juno 即可验证表达式

当 Vizzy 表达式的输入已知时，可以先编译成 XML，再用本机 Juno 的
`ModApi.dll` 求值。在 Windows 上，我们用 PowerShell 加载这个库并调用
表达式的 `Evaluate()` 方法。Juno 对 `vec(1, 2, 3) + vec(4, 5, 6)`
返回了 `(5, 7, 9)`，对 `vec(4, 7, 9) - vec(1, 2, 3)` 返回了 `(3, 5, 6)`。

`Nav.North`、`Part.PciToLocal` 等游戏状态查询，以及飞行控制指令和事件间的时序，
仍需要在游戏场景中验证。

## 安全的 craft 副本注入

如果要改为构建一份独立的 craft 副本，请指定不同的输出路径：

```console
python -m pyvizzy compile examples/loop_while_counter.py -o counter.xml \
  --inject path/to/original-craft.xml \
  --craft-output path/to/counter-demo-copy.xml
```

源 craft 只会被只读解析，绝不会被覆盖。如果一份 craft 里有多个 `FlightProgram` 部件，用 `--part-id ID` 选择其中一个。原有的 `FlightProgram` 包装及其设置会被保留；在副本里只替换它下面的 `Program`。

## 生成的 XML 片段

计数器示例会产出下面这种原生形态的 block（ID 已缩写）：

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

运行完整测试套件：

```console
python -m unittest discover -v
```

## v0.1 限制

普通 Python 函数会编译成 Vizzy 自定义指令。位置参数以只读的局部引用形式传入。结尾的 `return expression` 会写入一个按程序生成的返回结果变量。当后续调用可能覆盖中间值时，编译器会先保存它们。参见 `examples/functions_nested_calls.py`，其中的嵌套调用预期记录 7。用 `python -m pyvizzy compile examples/functions_nested_calls.py -o examples/generated/functions_nested_calls.xml` 编译它。这个映射遵循 TestVizzy 里那个双参数自定义指令。生成函数示例在游戏内的执行仍待验证。

多个 FlightStart 处理器可以调用同一个纯标量函数。编译器为每个事件分配独立的函数存储和返回槽。带副作用或访问共享状态的函数仍需由单个事件调用，函数调用不能成环。每个局部变量都要在每条路径上先初始化再读取。用 `global name` 更新共享变量。参数保持只读。支持带字面量默认值的可选参数。早期返回、关键字参数，以及在短路表达式或 while 条件里调用自定义函数，均不支持。

- 计数循环支持 `range(stop)` 和 `range(start, stop, step)`。边界只求值一次，且必须得到整数。可选的 step 必须是非零整数字面量。stop 值不包含在内。用 `break` 跳出最内层循环。参见[计数循环](examples/loop_range_with_break.py)。
- 不支持的特性包括循环 `else`、`continue`、运行时导入、类、异常、推导式、链式比较，以及 Python 库。
- 事件内局部变量在每条路径上都必须先赋值再使用。
- `FlightStart` 是受支持的事件。控制指令包括 `set_input`、`activate_group` 和 `activate_stage`。
- XML 结构测试无法证明编辑器或运行时兼容性。最终验证仍需要把生成的 XML 导入目标 Juno 版本，并在游戏里检查、运行这些 block。

## 开发与许可

实现只使用 Python 标准库，不复制任何第三方 Vizzy 项目的代码。以 MIT License 发布。源码在 https://github.com/terrylu61/PyVizzy。
