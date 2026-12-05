# PyVizzy 与 Vizzy 名称对照

来源为 `PyVizzy_Name_Mapping (1).xlsx`。表中的 Python 名称记录工作簿的命名建议，“工作簿示例”保留原表列出的调用写法。当前版本可用的接口以编译器源码为准。

[查询注册表](../pyvizzy/queries.py) · [编译器](../pyvizzy/compiler.py) · [Vizzy 操作示例](vizzy-operations.md)

## 游戏查询

参数个数指查询名之后的额外输入数量。

| Vizzy 原名 | Python 名称建议 | 参数个数 | 工作簿查询示例 | 工作簿快捷写法 |
| --- | --- | --- | --- | --- |
| `Time.TimeSinceLaunch` | `Time.TimeSinceLaunch` | 0 | `game.read("Time.TimeSinceLaunch")` | `game.time_since_launch / time()` |
| `Time.FrameDeltaTime` | `Time.FrameDeltaTime` | 0 | `game.read("Time.FrameDeltaTime")` | `game.frame_delta_time` |
| `Time.RealTime` | `Time.RealTime` | 0 | `game.read("Time.RealTime")` |  |
| `Time.TotalTime` | `Time.TotalTime` | 0 | `game.read("Time.TotalTime")` | `game.total_time` |
| `Time.WarpAmount` | `Time.WarpAmount` | 0 | `game.read("Time.WarpAmount")` |  |
| `ActivationGroup` | `ActivationGroup` | 1 | `game.read("ActivationGroup", arg1)` |  |
| `Altitude.AGL` | `Altitude.AGL` | 0 | `game.read("Altitude.AGL")` | `game.altitude_agl` |
| `Altitude.ASL` | `Altitude.ASL` | 0 | `game.read("Altitude.ASL")` | `game.altitude_asl` |
| `Atmosphere.AirDensity` | `Atmosphere.AirDensity` | 0 | `game.read("Atmosphere.AirDensity")` |  |
| `Atmosphere.AirPressure` | `Atmosphere.AirPressure` | 0 | `game.read("Atmosphere.AirPressure")` |  |
| `Atmosphere.Composition` | `Atmosphere.Composition` | 0 | `game.read("Atmosphere.Composition")` |  |
| `Atmosphere.Elements` | `Atmosphere.Elements` | 0 | `game.read("Atmosphere.Elements")` |  |
| `Atmosphere.SpeedOfSound` | `Atmosphere.SpeedOfSound` | 0 | `game.read("Atmosphere.SpeedOfSound")` |  |
| `Atmosphere.Temperature` | `Atmosphere.Temperature` | 0 | `game.read("Atmosphere.Temperature")` |  |
| `Craft.Altitude` | `Craft.Altitude` | 1 | `game.read("Craft.Altitude", arg1)` |  |
| `Craft.Apoapsis` | `Craft.Apoapsis` | 1 | `game.read("Craft.Apoapsis", arg1)` |  |
| `Craft.ApoapsisTime` | `Craft.ApoapsisTime` | 1 | `game.read("Craft.ApoapsisTime", arg1)` |  |
| `Craft.BoundMax` | `Craft.BoundMax` | 1 | `game.read("Craft.BoundMax", arg1)` |  |
| `Craft.BoundMin` | `Craft.BoundMin` | 1 | `game.read("Craft.BoundMin", arg1)` |  |
| `Craft.Destroyed` | `Craft.Destroyed` | 1 | `game.read("Craft.Destroyed", arg1)` |  |
| `Craft.Eccentricity` | `Craft.Eccentricity` | 1 | `game.read("Craft.Eccentricity", arg1)` |  |
| `Craft.Grounded` | `Craft.Grounded` | 1 | `game.read("Craft.Grounded", arg1)` |  |
| `Craft.IDToName` | `Craft.IDToName` | 1 | `game.read("Craft.IDToName", arg1)` |  |
| `Craft.Inclination` | `Craft.Inclination` | 1 | `game.read("Craft.Inclination", arg1)` |  |
| `Craft.IsPlayer` | `Craft.IsPlayer` | 1 | `game.read("Craft.IsPlayer", arg1)` |  |
| `Craft.Mass` | `Craft.Mass` | 1 | `game.read("Craft.Mass", arg1)` |  |
| `Craft.MeanAnomaly` | `Craft.MeanAnomaly` | 1 | `game.read("Craft.MeanAnomaly", arg1)` |  |
| `Craft.MeanMotion` | `Craft.MeanMotion` | 1 | `game.read("Craft.MeanMotion", arg1)` |  |
| `Craft.PartCount` | `Craft.PartCount` | 1 | `game.read("Craft.PartCount", arg1)` |  |
| `Craft.Periapsis` | `Craft.Periapsis` | 1 | `game.read("Craft.Periapsis", arg1)` |  |
| `Craft.PeriapsisArgument` | `Craft.PeriapsisArgument` | 1 | `game.read("Craft.PeriapsisArgument", arg1)` |  |
| `Craft.PeriapsisTime` | `Craft.PeriapsisTime` | 1 | `game.read("Craft.PeriapsisTime", arg1)` |  |
| `Craft.Period` | `Craft.Period` | 1 | `game.read("Craft.Period", arg1)` |  |
| `Craft.Planet` | `Craft.Planet` | 1 | `game.read("Craft.Planet", arg1)` |  |
| `Craft.Position` | `Craft.Position` | 1 | `game.read("Craft.Position", arg1)` |  |
| `Craft.RightAscension` | `Craft.RightAscension` | 1 | `game.read("Craft.RightAscension", arg1)` |  |
| `Craft.SemiMajorAxis` | `Craft.SemiMajorAxis` | 1 | `game.read("Craft.SemiMajorAxis", arg1)` |  |
| `Craft.SemiMinorAxis` | `Craft.SemiMinorAxis` | 1 | `game.read("Craft.SemiMinorAxis", arg1)` |  |
| `Craft.TrueAnomaly` | `Craft.TrueAnomaly` | 1 | `game.read("Craft.TrueAnomaly", arg1)` |  |
| `Craft.Velocity` | `Craft.Velocity` | 1 | `game.read("Craft.Velocity", arg1)` |  |
| `Fuel.AllStages` | `Fuel.AllStages` | 0 | `game.read("Fuel.AllStages")` |  |
| `Fuel.Battery` | `Fuel.Battery` | 0 | `game.read("Fuel.Battery")` |  |
| `Fuel.FuelInStage` | `Fuel.FuelInStage` | 0 | `game.read("Fuel.FuelInStage")` |  |
| `Fuel.Mono` | `Fuel.Mono` | 0 | `game.read("Fuel.Mono")` |  |
| `Input.Brake` | `Input.Brake` | 0 | `game.read("Input.Brake")` |  |
| `Input.Pitch` | `Input.Pitch` | 0 | `game.read("Input.Pitch")` |  |
| `Input.Roll` | `Input.Roll` | 0 | `game.read("Input.Roll")` |  |
| `Input.Slider1` | `Input.Slider1` | 0 | `game.read("Input.Slider1")` |  |
| `Input.Slider2` | `Input.Slider2` | 0 | `game.read("Input.Slider2")` |  |
| `Input.Slider3` | `Input.Slider3` | 0 | `game.read("Input.Slider3")` |  |
| `Input.Slider4` | `Input.Slider4` | 0 | `game.read("Input.Slider4")` |  |
| `Input.Throttle` | `Input.Throttle` | 0 | `game.read("Input.Throttle")` | `game.throttle` |
| `Input.TranslateForward` | `Input.TranslateForward` | 0 | `game.read("Input.TranslateForward")` |  |
| `Input.TranslateRight` | `Input.TranslateRight` | 0 | `game.read("Input.TranslateRight")` |  |
| `Input.TranslateUp` | `Input.TranslateUp` | 0 | `game.read("Input.TranslateUp")` |  |
| `Input.TranslationMode` | `Input.TranslationMode` | 0 | `game.read("Input.TranslationMode")` |  |
| `Input.Yaw` | `Input.Yaw` | 0 | `game.read("Input.Yaw")` |  |
| `Misc.CameraPointing` | `Misc.CameraPointing` | 0 | `game.read("Misc.CameraPointing")` |  |
| `Misc.CameraPosition` | `Misc.CameraPosition` | 0 | `game.read("Misc.CameraPosition")` |  |
| `Misc.CameraUp` | `Misc.CameraUp` | 0 | `game.read("Misc.CameraUp")` |  |
| `Misc.Grounded` | `Misc.Grounded` | 0 | `game.read("Misc.Grounded")` |  |
| `Misc.NumStages` | `Misc.NumStages` | 0 | `game.read("Misc.NumStages")` |  |
| `Misc.PidPitch` | `Misc.PidPitch` | 0 | `game.read("Misc.PidPitch")` |  |
| `Misc.PidRoll` | `Misc.PidRoll` | 0 | `game.read("Misc.PidRoll")` |  |
| `Misc.SolarRadiation` | `Misc.SolarRadiation` | 0 | `game.read("Misc.SolarRadiation")` |  |
| `Misc.Stage` | `Misc.Stage` | 0 | `game.read("Misc.Stage")` |  |
| `Name.Craft` | `Name.Craft` | 0 | `game.read("Name.Craft")` |  |
| `Nav.AngleOfAttack` | `Nav.AngleOfAttack` | 0 | `game.read("Nav.AngleOfAttack")` |  |
| `Nav.AutopilotPitch` | `Nav.AutopilotPitch` | 0 | `game.read("Nav.AutopilotPitch")` |  |
| `Nav.BankAngle` | `Nav.BankAngle` | 0 | `game.read("Nav.BankAngle")` |  |
| `Nav.CraftDirection` | `Nav.CraftDirection` | 0 | `game.read("Nav.CraftDirection")` |  |
| `Nav.CraftHeading` | `Nav.CraftHeading` | 0 | `game.read("Nav.CraftHeading")` |  |
| `Nav.CraftRight` | `Nav.CraftRight` | 0 | `game.read("Nav.CraftRight")` |  |
| `Nav.CraftUp` | `Nav.CraftUp` | 0 | `game.read("Nav.CraftUp")` |  |
| `Nav.East` | `Nav.East` | 0 | `game.read("Nav.East")` |  |
| `Nav.North` | `Nav.North` | 0 | `game.read("Nav.North")` |  |
| `Nav.Pitch` | `Nav.Pitch` | 0 | `game.read("Nav.Pitch")` |  |
| `Nav.Position` | `Nav.Position` | 0 | `game.read("Nav.Position")` |  |
| `Nav.SideSlip` | `Nav.SideSlip` | 0 | `game.read("Nav.SideSlip")` |  |
| `Orbit.Apoapsis` | `Orbit.Apoapsis` | 0 | `game.read("Orbit.Apoapsis")` |  |
| `Orbit.Eccentricity` | `Orbit.Eccentricity` | 0 | `game.read("Orbit.Eccentricity")` |  |
| `Orbit.Inclination` | `Orbit.Inclination` | 0 | `game.read("Orbit.Inclination")` |  |
| `Orbit.Periapsis` | `Orbit.Periapsis` | 0 | `game.read("Orbit.Periapsis")` |  |
| `Orbit.Period` | `Orbit.Period` | 0 | `game.read("Orbit.Period")` |  |
| `Orbit.Planet` | `Orbit.Planet` | 0 | `game.read("Orbit.Planet")` | `game.planet` |
| `Orbit.TimeToApoapsis` | `Orbit.TimeToApoapsis` | 0 | `game.read("Orbit.TimeToApoapsis")` |  |
| `Orbit.TimeToPeriapsis` | `Orbit.TimeToPeriapsis` | 0 | `game.read("Orbit.TimeToPeriapsis")` |  |
| `Part.Activated` | `Part.Activated` | 1 | `game.read("Part.Activated", arg1)` |  |
| `Part.Drag` | `Part.Drag` | 1 | `game.read("Part.Drag", arg1)` |  |
| `Part.DryMass` | `Part.DryMass` | 1 | `game.read("Part.DryMass", arg1)` |  |
| `Part.IDToName` | `Part.IDToName` | 1 | `game.read("Part.IDToName", arg1)` |  |
| `Part.LocalToPci` | `Part.LocalToPci` | 2 | `game.read("Part.LocalToPci", arg1, arg2)` |  |
| `Part.Mass` | `Part.Mass` | 1 | `game.read("Part.Mass", arg1)` |  |
| `Part.MaxID` | `Part.MaxID` | 1 | `game.read("Part.MaxID", arg1)` |  |
| `Part.MinID` | `Part.MinID` | 1 | `game.read("Part.MinID", arg1)` |  |
| `Part.NameToID` | `Part.NameToID` | 1 | `game.read("Part.NameToID", arg1)` |  |
| `Part.PartType` | `Part.PartType` | 1 | `game.read("Part.PartType", arg1)` |  |
| `Part.PciToLocal` | `Part.PciToLocal` | 2 | `game.read("Part.PciToLocal", arg1, arg2)` |  |
| `Part.Position` | `Part.Position` | 1 | `game.read("Part.Position", arg1)` |  |
| `Part.Temperature` | `Part.Temperature` | 1 | `game.read("Part.Temperature", arg1)` |  |
| `Part.ThisID` | `Part.ThisID` | 1 | `game.read("Part.ThisID", arg1)` |  |
| `Part.UnderWater` | `Part.UnderWater` | 1 | `game.read("Part.UnderWater", arg1)` |  |
| `Part.WetMass` | `Part.WetMass` | 1 | `game.read("Part.WetMass", arg1)` |  |
| `Performance.Mass` | `Performance.Mass` | 0 | `game.mass` |  |
| `Performance.MaxActiveEngineThrust` | `Performance.MaxActiveEngineThrust` | 0 | `game.read("Performance.MaxActiveEngineThrust")` |  |
| `Planet.apoapsis` | `Planet.apoapsis` | 1 | `game.read("Planet.apoapsis", arg1)` |  |
| `Planet.apoapsistime` | `Planet.apoapsistime` | 1 | `game.read("Planet.apoapsistime", arg1)` |  |
| `Planet.atmosphereComposition` | `Planet.atmosphereComposition` | 1 | `game.read("Planet.atmosphereComposition", arg1)` |  |
| `Planet.atmosphereDensity` | `Planet.atmosphereDensity` | 1 | `game.read("Planet.atmosphereDensity", arg1)` |  |
| `Planet.atmosphereElements` | `Planet.atmosphereElements` | 1 | `game.read("Planet.atmosphereElements", arg1)` |  |
| `Planet.atmosphereHeight` | `Planet.atmosphereHeight` | 1 | `game.read("Planet.atmosphereHeight", arg1)` |  |
| `Planet.atmosphereScale` | `Planet.atmosphereScale` | 1 | `game.read("Planet.atmosphereScale", arg1)` |  |
| `Planet.childPlanets` | `Planet.childPlanets` | 1 | `game.read("Planet.childPlanets", arg1)` |  |
| `Planet.craftids` | `Planet.craftids` | 1 | `game.read("Planet.craftids", arg1)` |  |
| `Planet.crafts` | `Planet.crafts` | 1 | `game.read("Planet.crafts", arg1)` |  |
| `Planet.day` | `Planet.day` | 1 | `game.read("Planet.day", arg1)` |  |
| `Planet.eccentricity` | `Planet.eccentricity` | 1 | `game.read("Planet.eccentricity", arg1)` |  |
| `Planet.hasTerrain` | `Planet.hasTerrain` | 1 | `game.read("Planet.hasTerrain", arg1)` |  |
| `Planet.hydrosphereDensity` | `Planet.hydrosphereDensity` | 1 | `game.read("Planet.hydrosphereDensity", arg1)` |  |
| `Planet.hydrosphereElement` | `Planet.hydrosphereElement` | 1 | `game.read("Planet.hydrosphereElement", arg1)` |  |
| `Planet.inclination` | `Planet.inclination` | 1 | `game.read("Planet.inclination", arg1)` |  |
| `Planet.mass` | `Planet.mass` | 1 | `game.read("Planet.mass", arg1)` |  |
| `Planet.meananomaly` | `Planet.meananomaly` | 1 | `game.read("Planet.meananomaly", arg1)` |  |
| `Planet.meanmotion` | `Planet.meanmotion` | 1 | `game.read("Planet.meanmotion", arg1)` |  |
| `Planet.parent` | `Planet.parent` | 1 | `game.read("Planet.parent", arg1)` |  |
| `Planet.periapsis` | `Planet.periapsis` | 1 | `game.read("Planet.periapsis", arg1)` |  |
| `Planet.periapsisargument` | `Planet.periapsisargument` | 1 | `game.read("Planet.periapsisargument", arg1)` |  |
| `Planet.periapsistime` | `Planet.periapsistime` | 1 | `game.read("Planet.periapsistime", arg1)` |  |
| `Planet.period` | `Planet.period` | 1 | `game.read("Planet.period", arg1)` |  |
| `Planet.radius` | `Planet.radius` | 1 | `game.read("Planet.radius", arg1)` |  |
| `Planet.rightascension` | `Planet.rightascension` | 1 | `game.read("Planet.rightascension", arg1)` |  |
| `Planet.semimajoraxis` | `Planet.semimajoraxis` | 1 | `game.read("Planet.semimajoraxis", arg1)` |  |
| `Planet.semiminoraxis` | `Planet.semiminoraxis` | 1 | `game.read("Planet.semiminoraxis", arg1)` |  |
| `Planet.soiradius` | `Planet.soiradius` | 1 | `game.read("Planet.soiradius", arg1)` |  |
| `Planet.solarPosition` | `Planet.solarPosition` | 1 | `game.read("Planet.solarPosition", arg1)` |  |
| `Planet.structures` | `Planet.structures` | 1 | `game.read("Planet.structures", arg1)` |  |
| `Planet.toLatLongAgl` | `Planet.toLatLongAgl` | 1 | `game.read("Planet.toLatLongAgl", arg1)` |  |
| `Planet.toLatLongAsl` | `Planet.toLatLongAsl` | 1 | `game.read("Planet.toLatLongAsl", arg1)` |  |
| `Planet.toPosition` | `Planet.toPosition` | 1 | `game.read("Planet.toPosition", arg1)` |  |
| `Planet.toPositionOverSea` | `Planet.toPositionOverSea` | 1 | `game.read("Planet.toPositionOverSea", arg1)` |  |
| `Planet.trueanomaly` | `Planet.trueanomaly` | 1 | `game.read("Planet.trueanomaly", arg1)` |  |
| `Planet.velocity` | `Planet.velocity` | 1 | `game.read("Planet.velocity", arg1)` |  |
| `Planet.year` | `Planet.year` | 1 | `game.read("Planet.year", arg1)` |  |
| `Raycast` | `Raycast` | 2 | `game.read("Raycast", arg1, arg2)` |  |
| `Target.Name` | `Target.Name` | 0 | `game.read("Target.Name")` |  |
| `Target.Planet` | `Target.Planet` | 0 | `game.read("Target.Planet")` |  |
| `Target.Position` | `Target.Position` | 0 | `game.read("Target.Position")` |  |
| `Target.Velocity` | `Target.Velocity` | 0 | `game.read("Target.Velocity")` |  |
| `Terrain.Color` | `Terrain.Color` | 1 | `game.read("Terrain.Color", arg1)` |  |
| `Terrain.Height` | `Terrain.Height` | 1 | `game.read("Terrain.Height", arg1)` |  |
| `Vel.Acceleration` | `Vel.Acceleration` | 0 | `game.read("Vel.Acceleration")` |  |
| `Vel.AngularVelocity` | `Vel.AngularVelocity` | 0 | `game.read("Vel.AngularVelocity")` |  |
| `Vel.Drag` | `Vel.Drag` | 0 | `game.read("Vel.Drag")` |  |
| `Vel.Gravity` | `Vel.Gravity` | 0 | `game.read("Vel.Gravity")` |  |
| `Vel.LateralSurfaceVelocity` | `Vel.LateralSurfaceVelocity` | 0 | `game.read("Vel.LateralSurfaceVelocity")` |  |
| `Vel.MachNumber` | `Vel.MachNumber` | 0 | `game.read("Vel.MachNumber")` |  |
| `Vel.OrbitVelocity` | `Vel.OrbitVelocity` | 0 | `game.read("Vel.OrbitVelocity")` | `game.orbit_velocity` |
| `Vel.SurfaceVelocity` | `Vel.SurfaceVelocity` | 0 | `game.read("Vel.SurfaceVelocity")` | `game.surface_velocity` |
| `Vel.VerticalSurfaceVelocity` | `Vel.VerticalVelocity` | 0 | `game.read("Vel.VerticalSurfaceVelocity")` | `game.vertical_velocity` |

## 函数与操作

| 类别 | Python 名称建议 | 工作簿调用示例 | Vizzy XML 标签 / 操作 | 说明 |
| --- | --- | --- | --- | --- |
| 向量 | `vec` | `game.vector(x, y, z)` | `Vector / vec` | 构造 Vizzy 原生三维向量 |
| 向量 | `vec.x` | `game.x(v)` | `VectorOp / x` | 取 X 分量 |
| 向量 | `vec.y` | `game.y(v)` | `VectorOp / y` | 取 Y 分量 |
| 向量 | `vec.z` | `game.z(v)` | `VectorOp / z` | 取 Z 分量 |
| 向量 | `vec.dot` | `game.dot(a, b)` | `VectorOp / dot` | 两个原生向量的点积 |
| 数学函数 | `np.exp` | `game.exp(x)` | `BinaryOp / ^` | 计算 e 的 x 次方 |
| 数学函数 | `max` | `max(a, b)` | `BinaryOp / max` | 取两个值中较大的一个 |
| 数学函数 | `np.arctan2` | `np.arctan2(y, x)` | `BinaryOp / atan2` | 两个标量输入 |
| 数学函数 | `np.deg2rad` | `np.deg2rad(degrees)` | `MathFunction / deg2rad` | 角度转弧度 |
| 数学函数 | `np.sin` | `np.sin(x)` | `MathFunction / sin` | 标量正弦 |
| 数学函数 | `np.cos` | `np.cos(x)` | `MathFunction / cos` | 标量余弦 |
| 数组与矩阵 | `np.array` | `np.array([[1, 2], [3, 4]])` | `展开为标量` | 从非空、形状规则的字面量创建定长数组 |
| 数组与矩阵 | `np.array` | `np.array(v)` | `VectorOp / x, y, z` | 读取一个原生向量并提取三个分量 |
| 数组与矩阵 |  | `R.T` | `展开为标量` | 转置数组，反转轴的顺序 |
| 数组与矩阵 |  | `C = A @ B` | `展开为标量乘加` | 支持矩阵乘法及符合形状规则的向量乘法 |
| 数组与矩阵 |  | `A[i, j]` | `访问展开后的标量` | 使用常量索引，支持负索引 |
| 算术运算符 |  | `a + b` | `BinaryOp / +` | 加法 |
| 算术运算符 |  | `a - b` | `BinaryOp / -` | 减法 |
| 算术运算符 |  | `a * b` | `BinaryOp / *` | 乘法 |
| 算术运算符 |  | `a / b` | `BinaryOp / /` | 除法 |
| 算术运算符 |  | `a % b` | `BinaryOp / %` | 取余 |
| 算术运算符 |  | `a ** b` | `BinaryOp / ^` | 幂运算 |
| 算术运算符 |  | `-a` | `BinaryOp / -` | 用 0 减去操作数 |
| 比较与逻辑 |  | `a == b / a != b` | `Comparison / =, Not` | 普通数值比较，文本使用专门的比较逻辑 |
| 比较与逻辑 |  | `a < b / a <= b / a > b / a >= b` | `Comparison / l, le, g, ge` | 每个比较表达式只能有一个比较符 |
| 比较与逻辑 |  | `a and b / a or b / not a` | `BoolOp / and, or, Not` | 布尔运算 |
| 列表 | `len` | `len(items)` | `ListOp / length` | 读取列表长度 |
| 列表 |  | `items[0]` | `ListOp / get` | 列表索引为非负整数字面量 |
| 列表 | `append` | `items.append(value)` | `SetList / add` | 向列表末尾追加元素 |
| 列表 | `pop` | `items.pop(index)` | `SetList / remove` | 删除指定元素，也可把取出的值赋给变量 |
| 列表 | `clear` | `items.clear()` | `SetList / clear` | 清空列表 |
| 飞行控制 | `Set.Input` | `set_input("throttle", value)` | `SetInput` | 读取输入的名称在第一张表，写入使用此函数 |
| 飞行控制 | `Set.Target` | `set_target(name)` | `SetTarget` | 选择导航目标 |
| 飞行控制 | `Set.TargetHeading` | `set_target_heading("heading", value)` | `SetTargetHeading` | 支持 heading、pitch、pid-pitch、pid-roll |
| 飞行控制 | `Set.NavSphere` | `lock_nav_sphere("Prograde")` | `LockNavSphere` | 选择导航球锁定方向 |
| 飞行控制 | `Set.NavVector` | `lock_nav_sphere("Vector", direction)` | `LockNavSphere / lock-nav-sphere-vector` | 传入自定义方向向量 |
| 飞行控制 | `Set.ActivateGroup` | `activate_group(group, state)` | `SetActivationGroup` | state 可省略，默认 True |
| 飞行控制 | `ActivateStage` | `activate_stage()` | `ActivateStage` | 激活下一级 |
| 飞行控制 | `Set.TimeMode` | `set_time_mode("Normal")` | `SetTimeMode` | 设置时间模式，支持 TimeWarp1 到 TimeWarp10 |
| 等待与输出 | `wait` | `wait(seconds)` | `WaitSeconds` | 等待指定秒数 |
| 等待与输出 | `wait_until` | `wait_until(condition)` | `WaitUntil` | 等待条件成立 |
| 等待与输出 | `log` | `log(value)` | `LogMessage` | 写入当前零件的 Vizzy 日志 |
| 等待与输出 | `display` | `display(value, duration)` | `DisplayMessage` | duration 可省略，默认 7 秒 |
| 遥测 | `telemetry_start` | `telemetry_start()` | `StartSockets` | 启动遥测 |
| 遥测 | `telemetry` | `telemetry(field=value)` | `SentSockets` | 按关键字发送一个或多个数值字段 |
| 事件与流程 | `FlightStart` | `@FlightStart / @FlightStart()` | `Event / FlightStart` | 注册飞行开始事件 |
| 事件与流程 | `event` | `@event("FlightStart")` | `Event / FlightStart` | 同一事件的显式写法 |
| 事件与流程 |  | `if condition: … else: …` | `If / ElseIf` | 条件分支 |
| 事件与流程 |  | `while condition: …` | `While` | 条件循环 |
| 事件与流程 | `range` | `for i in range(start, stop, step): …` | `While / 标量计数器` | step 必须是非零整数字面量 |
| 事件与流程 |  | `for item in items: …` | `While / ListOp` | 遍历已声明的列表 |
| 事件与流程 |  | `break` | `Break` | 退出所在循环 |
| 自定义函数 |  | `def f(...): … / f(...)` | `CustomInstruction / CallCustomInstruction` | 定义和调用用户函数 |
