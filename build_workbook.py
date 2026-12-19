"""Build the optimized PyVizzy name-mapping workbook."""
import math
import re
from collections import Counter

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

SRC = r"C:\Users\terry\Downloads\PyVizzy_Name_Mapping.xlsx"
DST = r"C:\Users\terry\Documents\ChatGPT\PyVizzy\PyVizzy_Name_Mapping_optimized.xlsx"

DARK = "FF233B50"
GRAY = "FF566C7D"
BLUE = "FF225982"
LIGHT_BLUE = "FFE8F3FA"
LIGHT_GRAY = "FFE9EFF3"

# (Vizzy original, optimised python name, category, call args, note)
ROWS = [
    ("Time.TimeSinceLaunch", "time_since_launch", "时间", "", "发射以来经过的时间"),
    ("Time.FrameDeltaTime", "frame_delta_time", "时间", "", "上一帧耗时"),
    ("Time.RealTime", "real_time", "时间", "", ""),
    ("Time.TotalTime", "total_time", "时间", "", ""),
    ("Time.WarpAmount", "time_warp", "时间", "", "WarpAmount → time_warp：时间加速倍率"),

    ("ActivationGroup", "activation_group", "系统", "group", "激活组状态"),

    ("Altitude.AGL", "altitude_agl", "高度", "", "离地高度（Above Ground Level）"),
    ("Altitude.ASL", "altitude_asl", "高度", "", "海平面高度（Above Sea Level）"),

    ("Atmosphere.AirDensity", "atmosphere_density", "大气", "", "统一 atmosphere_ 前缀"),
    ("Atmosphere.AirPressure", "atmosphere_pressure", "大气", "", "统一 atmosphere_ 前缀"),
    ("Atmosphere.Composition", "atmosphere_composition", "大气", "", "统一 atmosphere_ 前缀"),
    ("Atmosphere.Elements", "atmosphere_elements", "大气", "", "统一 atmosphere_ 前缀"),
    ("Atmosphere.SpeedOfSound", "speed_of_sound", "大气", "", ""),
    ("Atmosphere.Temperature", "atmosphere_temperature", "大气", "", "统一 atmosphere_ 前缀"),

    ("Craft.Altitude", "craft_altitude", "火箭", "craft", "指定火箭；自身高度见 altitude_asl / altitude_agl"),
    ("Craft.Apoapsis", "craft_apoapsis", "火箭", "craft", ""),
    ("Craft.ApoapsisTime", "craft_apoapsis_time", "火箭", "craft", "与 time_to_apoapsis 区分"),
    ("Craft.BoundMax", "craft_bound_max", "火箭", "craft", "沿用 Vizzy 词义：轨道边界"),
    ("Craft.BoundMin", "craft_bound_min", "火箭", "craft", "沿用 Vizzy 词义：轨道边界"),
    ("Craft.Destroyed", "craft_destroyed", "火箭", "craft", "布尔"),
    ("Craft.Eccentricity", "craft_eccentricity", "火箭", "craft", ""),
    ("Craft.Grounded", "craft_grounded", "火箭", "craft", "布尔；自身用 grounded"),
    ("Craft.IDToName", "craft_id_to_name", "火箭", "craft_id", "ID → 名称"),
    ("Craft.Inclination", "craft_inclination", "火箭", "craft", ""),
    ("Craft.IsPlayer", "craft_is_player", "火箭", "craft", "布尔"),
    ("Craft.Mass", "craft_mass", "火箭", "craft", ""),
    ("Craft.MeanAnomaly", "craft_mean_anomaly", "火箭", "craft", ""),
    ("Craft.MeanMotion", "craft_mean_motion", "火箭", "craft", ""),
    ("Craft.PartCount", "craft_part_count", "火箭", "craft", ""),
    ("Craft.Periapsis", "craft_periapsis", "火箭", "craft", ""),
    ("Craft.PeriapsisArgument", "craft_periapsis_argument", "火箭", "craft", ""),
    ("Craft.PeriapsisTime", "craft_periapsis_time", "火箭", "craft", ""),
    ("Craft.Period", "craft_period", "火箭", "craft", ""),
    ("Craft.Planet", "craft_planet", "火箭", "craft", ""),
    ("Craft.Position", "craft_position", "火箭", "craft", ""),
    ("Craft.RightAscension", "craft_right_ascension", "火箭", "craft", ""),
    ("Craft.SemiMajorAxis", "craft_semi_major_axis", "火箭", "craft", ""),
    ("Craft.SemiMinorAxis", "craft_semi_minor_axis", "火箭", "craft", ""),
    ("Craft.TrueAnomaly", "craft_true_anomaly", "火箭", "craft", ""),
    ("Craft.Velocity", "craft_velocity", "火箭", "craft", ""),

    ("Fuel.AllStages", "total_fuel", "燃料", "", "AllStages → total_fuel（全部级合计）"),
    ("Fuel.Battery", "battery", "燃料", "", "电量"),
    ("Fuel.FuelInStage", "stage_fuel", "燃料", "", "FuelInStage → stage_fuel（当前级）"),
    ("Fuel.Mono", "mono", "燃料", "", "单组元推进剂（社区叫法）"),

    ("Input.Brake", "brake", "输入", "", ""),
    ("Input.Pitch", "pitch", "输入", "", "操纵轴；姿态角见 pitch_angle"),
    ("Input.Roll", "roll", "输入", "", ""),
    ("Input.Slider1", "slider_1", "输入", "", "数字分段：slider_1 … slider_4"),
    ("Input.Slider2", "slider_2", "输入", "", ""),
    ("Input.Slider3", "slider_3", "输入", "", ""),
    ("Input.Slider4", "slider_4", "输入", "", ""),
    ("Input.Throttle", "throttle", "输入", "", ""),
    ("Input.TranslateForward", "translate_forward", "输入", "", ""),
    ("Input.TranslateRight", "translate_right", "输入", "", ""),
    ("Input.TranslateUp", "translate_up", "输入", "", ""),
    ("Input.TranslationMode", "translation_mode", "输入", "", ""),
    ("Input.Yaw", "yaw", "输入", "", ""),

    ("Misc.CameraPointing", "camera_forward", "杂项", "", "CameraPointing → camera_forward"),
    ("Misc.CameraPosition", "camera_position", "杂项", "", ""),
    ("Misc.CameraUp", "camera_up", "杂项", "", ""),
    ("Misc.Grounded", "grounded", "杂项", "", "自身；他机见 craft_grounded"),
    ("Misc.NumStages", "stage_count", "杂项", "", "NumStages → stage_count"),
    ("Misc.PidPitch", "pid_pitch", "杂项", "", ""),
    ("Misc.PidRoll", "pid_roll", "杂项", "", ""),
    ("Misc.SolarRadiation", "solar_radiation", "杂项", "", ""),
    ("Misc.Stage", "current_stage", "杂项", "", "Stage → current_stage"),

    ("Name.Craft", "craft_name", "命名", "", "自身火箭名；ID→名见 craft_id_to_name"),

    ("Nav.AngleOfAttack", "angle_of_attack", "导航", "", ""),
    ("Nav.AutopilotPitch", "autopilot_pitch", "导航", "", ""),
    ("Nav.BankAngle", "bank_angle", "导航", "", ""),
    ("Nav.CraftDirection", "craft_forward", "导航", "", "机体前向单位向量（无参数）"),
    ("Nav.CraftHeading", "craft_heading", "导航", "", ""),
    ("Nav.CraftRight", "craft_right", "导航", "", "机体右向单位向量（无参数）"),
    ("Nav.CraftUp", "craft_up", "导航", "", "机体上向单位向量（无参数）"),
    ("Nav.East", "east", "导航", "", ""),
    ("Nav.North", "north", "导航", "", ""),
    ("Nav.Pitch", "pitch_angle", "导航", "", "姿态角；操纵输入见 pitch"),
    ("Nav.Position", "position", "导航", "", "自身位置"),
    ("Nav.SideSlip", "side_slip", "导航", "", "SideSlip → side_slip"),

    ("Orbit.Apoapsis", "apoapsis", "轨道", "", "自身轨道"),
    ("Orbit.Eccentricity", "eccentricity", "轨道", "", ""),
    ("Orbit.Inclination", "inclination", "轨道", "", ""),
    ("Orbit.Periapsis", "periapsis", "轨道", "", ""),
    ("Orbit.Period", "period", "轨道", "", ""),
    ("Orbit.Planet", "planet", "轨道", "", "当前所在星球"),
    ("Orbit.TimeToApoapsis", "time_to_apoapsis", "轨道", "", ""),
    ("Orbit.TimeToPeriapsis", "time_to_periapsis", "轨道", "", ""),

    ("Part.Activated", "part_activated", "零件", "part", "布尔"),
    ("Part.Drag", "part_drag", "零件", "part", ""),
    ("Part.DryMass", "part_dry_mass", "零件", "part", ""),
    ("Part.IDToName", "part_id_to_name", "零件", "part_id", "ID → 名称"),
    ("Part.LocalToPci", "part_local_to_pci", "零件", "part, vector", "坐标系换算；第二参数为向量"),
    ("Part.Mass", "part_mass", "零件", "part", ""),
    ("Part.MaxID", "part_max_id", "零件", "part", ""),
    ("Part.MinID", "part_min_id", "零件", "part", ""),
    ("Part.NameToID", "part_name_to_id", "零件", "part_name", "名称 → ID"),
    ("Part.PartType", "part_type", "零件", "part", ""),
    ("Part.PciToLocal", "part_pci_to_local", "零件", "part, vector", "坐标系换算；第二参数为向量"),
    ("Part.Position", "part_position", "零件", "part", ""),
    ("Part.Temperature", "part_temperature", "零件", "part", ""),
    ("Part.ThisID", "part_this_id", "零件", "part", "Vizzy 部件作用域中的当前 ID"),
    ("Part.UnderWater", "part_underwater", "零件", "part", "UnderWater → underwater（拼写）"),
    ("Part.WetMass", "part_wet_mass", "零件", "part", ""),

    ("Performance.Mass", "mass", "性能", "", "自身总质量；他机见 craft_mass"),
    ("Performance.MaxActiveEngineThrust", "max_engine_thrust", "性能", "", "精简原名，保留最大推力语义"),

    ("Planet.apoapsis", "planet_apoapsis", "星球", "planet", ""),
    ("Planet.apoapsistime", "planet_apoapsis_time", "星球", "planet", ""),
    ("Planet.atmosphereComposition", "planet_atmosphere_composition", "星球", "planet", ""),
    ("Planet.atmosphereDensity", "planet_atmosphere_density", "星球", "planet", ""),
    ("Planet.atmosphereElements", "planet_atmosphere_elements", "星球", "planet", ""),
    ("Planet.atmosphereHeight", "planet_atmosphere_height", "星球", "planet", ""),
    ("Planet.atmosphereScale", "planet_atmosphere_scale", "星球", "planet", ""),
    ("Planet.childPlanets", "planet_children", "星球", "planet", "childPlanets → children"),
    ("Planet.craftids", "planet_craft_ids", "星球", "planet", "craftids → craft_ids"),
    ("Planet.crafts", "planet_crafts", "星球", "planet", ""),
    ("Planet.day", "planet_day", "星球", "planet", ""),
    ("Planet.eccentricity", "planet_eccentricity", "星球", "planet", ""),
    ("Planet.hasTerrain", "planet_has_terrain", "星球", "planet", "布尔"),
    ("Planet.hydrosphereDensity", "planet_hydrosphere_density", "星球", "planet", ""),
    ("Planet.hydrosphereElement", "planet_hydrosphere_element", "星球", "planet", ""),
    ("Planet.inclination", "planet_inclination", "星球", "planet", ""),
    ("Planet.mass", "planet_mass", "星球", "planet", ""),
    ("Planet.meananomaly", "planet_mean_anomaly", "星球", "planet", ""),
    ("Planet.meanmotion", "planet_mean_motion", "星球", "planet", ""),
    ("Planet.parent", "planet_parent", "星球", "planet", ""),
    ("Planet.periapsis", "planet_periapsis", "星球", "planet", ""),
    ("Planet.periapsisargument", "planet_periapsis_argument", "星球", "planet", ""),
    ("Planet.periapsistime", "planet_periapsis_time", "星球", "planet", ""),
    ("Planet.period", "planet_period", "星球", "planet", ""),
    ("Planet.radius", "planet_radius", "星球", "planet", ""),
    ("Planet.rightascension", "planet_right_ascension", "星球", "planet", ""),
    ("Planet.semimajoraxis", "planet_semi_major_axis", "星球", "planet", ""),
    ("Planet.semiminoraxis", "planet_semi_minor_axis", "星球", "planet", ""),
    ("Planet.soiradius", "planet_soi_radius", "星球", "planet", "soiradius → soi_radius"),
    ("Planet.solarPosition", "planet_solar_position", "星球", "planet", ""),
    ("Planet.structures", "planet_structures", "星球", "planet", ""),
    ("Planet.toLatLongAgl", "planet_to_lat_long_agl", "星球", "position", "位置 → 经纬度（AGL）"),
    ("Planet.toLatLongAsl", "planet_to_lat_long_asl", "星球", "position", "位置 → 经纬度（ASL）"),
    ("Planet.toPosition", "planet_to_position", "星球", "lat_long", "经纬度 → 位置"),
    ("Planet.toPositionOverSea", "planet_to_position_over_sea", "星球", "lat_long", "经纬度 → 海平面位置"),
    ("Planet.trueanomaly", "planet_true_anomaly", "星球", "planet", ""),
    ("Planet.velocity", "planet_velocity", "星球", "planet", ""),
    ("Planet.year", "planet_year", "星球", "planet", ""),

    ("Raycast", "raycast", "射线", "a, b", "两参数含义沿用 Vizzy 原生定义"),

    ("Target.Name", "target_name", "目标", "", ""),
    ("Target.Planet", "target_planet", "目标", "", ""),
    ("Target.Position", "target_position", "目标", "", ""),
    ("Target.Velocity", "target_velocity", "目标", "", ""),

    ("Terrain.Color", "terrain_color", "地形", "position", "参数为位置"),
    ("Terrain.Height", "terrain_height", "地形", "lat_long", "参数为纬度、经度向量"),

    ("Vel.Acceleration", "acceleration", "速度", "", ""),
    ("Vel.AngularVelocity", "angular_velocity", "速度", "", ""),
    ("Vel.Drag", "drag", "速度", "", "自身阻力分量；零件见 part_drag"),
    ("Vel.Gravity", "gravity", "速度", "", ""),
    ("Vel.LateralSurfaceVelocity", "lateral_surface_velocity", "速度", "", ""),
    ("Vel.MachNumber", "mach_number", "速度", "", ""),
    ("Vel.OrbitVelocity", "orbit_velocity", "速度", "", ""),
    ("Vel.SurfaceVelocity", "surface_velocity", "速度", "", ""),
    ("Vel.VerticalSurfaceVelocity", "vertical_velocity", "速度", "", "垂直表面速度；沿用 F 列写法"),
]

wb = load_workbook(SRC)
ws = wb["名称对照"]

sheet_names = {ws[f"B{r}"].value: r for r in range(7, 166)}
assert len(ROWS) == 159, len(ROWS)
assert len(sheet_names) == 159, len(sheet_names)
assert set(sheet_names) == {r[0] for r in ROWS}, (
    set(sheet_names) ^ {r[0] for r in ROWS}
)
names = [r[1] for r in ROWS]
assert len(set(names)) == len(names), [n for n, c in Counter(names).items() if c > 1]
for n in names:
    assert re.fullmatch(r"[a-z][a-z0-9_]*", n), n
    assert "__" not in n and not n.endswith("_"), n

# keep the original values of the untouched columns for later verification
before = {
    col: [ws[f"{col}{r}"].value for r in range(7, 166)]
    for col in ("B", "D", "E", "F")
}

thin = Side(style="thin", color="FFD3DEE6")

for idx, (vizzy, name, category, args, note) in enumerate(ROWS):
    r = 7 + idx
    assert ws[f"B{r}"].value == vizzy, (r, ws[f"B{r}"].value, vizzy)
    ws[f"C{r}"] = name
    ws[f"G{r}"] = category
    ws[f"H{r}"] = f"game.{name}({args})" if args else f"game.{name}"
    ws[f"I{r}"] = note
    for col in ("C", "G", "H", "I"):
        cell = ws[f"{col}{r}"]
        cell.font = Font(name="Helvetica Neue", size=10, color=DARK if col != "I" else GRAY)
        cell.alignment = Alignment(
            horizontal="center" if col == "G" else "left",
            vertical="center",
            wrap_text=(col == "I"),
        )
        cell.border = Border()
    ws[f"C{r}"].number_format = "@"

hdr_font = Font(name="Helvetica Neue", size=10, bold=True, color=DARK)
hdr_fill = PatternFill("solid", fgColor=LIGHT_GRAY)
for col, title in (("G", "分类"), ("H", "推荐调用"), ("I", "命名说明")):
    cell = ws[f"{col}6"]
    cell.value = title
    cell.font = hdr_font
    cell.fill = hdr_fill
    cell.alignment = Alignment(horizontal="center", vertical="center")

ws.column_dimensions["A"].width = 2.8
ws.column_dimensions["B"].width = 31.0
ws.column_dimensions["C"].width = 30.0
ws.column_dimensions["D"].width = 11.5
ws.column_dimensions["E"].width = 52.0
ws.column_dimensions["F"].width = 34.0
ws.column_dimensions["G"].width = 10.0
ws.column_dimensions["H"].width = 44.0
ws.column_dimensions["I"].width = 52.0
ws.row_dimensions[6].height = 20.0

ws["B5"] = (
    "C 列为优化后的 Python 名称；D 列为参数数量，E 列为 game.read() 兜底写法，"
    "F 列为现有快捷写法（均继续有效）；G–I 列为分类、推荐调用与命名说明。"
)
# Replace the original table (B6:F165) with a plain filter over all columns,
# so sorting cannot move B-F without G-I.
del ws.tables["VizzyNameMapping"]
ws.auto_filter.ref = "B6:I165"

# ---------------------------------------------------------------- naming guide
gs = wb.create_sheet("命名规范")
gs.sheet_properties.tabColor = BLUE
gs.column_dimensions["A"].width = 2.6
gs.column_dimensions["B"].width = 36
gs.column_dimensions["C"].width = 66
gs.column_dimensions["D"].width = 44


def title(text: str, size: float, color: str, row: int, bold: bool = True) -> None:
    gs.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
    cell = gs.cell(row=row, column=2, value=text)
    cell.font = Font(name="Helvetica Neue", size=size, bold=bold, color=color)
    cell.alignment = Alignment(vertical="center", wrap_text=False)
    gs.row_dimensions[row].height = 26 if size >= 14 else 18


def section(text: str, row: int) -> None:
    gs.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
    cell = gs.cell(row=row, column=2, value=text)
    cell.font = Font(name="Helvetica Neue", size=11, bold=True, color=BLUE)
    cell.fill = PatternFill("solid", fgColor=LIGHT_BLUE)
    cell.alignment = Alignment(vertical="center")
    cell.border = Border(bottom=Side(style="thin", color="FFB9D6E8"))
    gs.row_dimensions[row].height = 22


def body(row: int, b: str, c: str = "", d: str = "", header: bool = False) -> None:
    merged = not d
    if merged:
        gs.merge_cells(start_row=row, start_column=3, end_row=row, end_column=4)
    cells = [(2, b), (3, c)] if merged else [(2, b), (3, c), (4, d)]
    for i, value in cells:
        cell = gs.cell(row=row, column=i, value=value)
        cell.font = Font(name="Helvetica Neue", size=10, bold=header, color=DARK)
        cell.fill = PatternFill("solid", fgColor=LIGHT_GRAY) if header else PatternFill()
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        cell.border = Border(bottom=Side(style="thin", color="FFE3EAF0"))

    if not header:
        widths = {2: 36, 3: 110 if merged else 66, 4: 44}
        lines = 1
        for i, value in cells:
            if not value:
                continue
            display = sum(2 if ord(ch) > 127 else 1 for ch in str(value))
            lines = max(lines, math.ceil(display / (widths[i] * 1.12)))
        gs.row_dimensions[row].height = max(16, lines * 14 + 6)
    else:
        gs.row_dimensions[row].height = 18


def full_row(row: int, text: str) -> None:
    gs.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
    cell = gs.cell(row=row, column=2, value=text)
    cell.font = Font(name="Helvetica Neue", size=10, color=DARK)
    cell.alignment = Alignment(vertical="top", wrap_text=True)
    display = sum(2 if ord(ch) > 127 else 1 for ch in text)
    lines = max(1, math.ceil(display / 160))
    gs.row_dimensions[row].height = lines * 15 + 6


title("PyVizzy Python 命名规范（建议稿）", 16, DARK, 1)
title(
    "C 列 159 个名称已按本规范重写。B/E/F 列保持原样：Vizzy 原名仍可用 game.read() 查询，现有快捷写法全部继续有效。",
    10,
    GRAY,
    2,
    bold=False,
)

r = 4
section("一、九条命名原则", r); r += 1
body(r, "原则", "示例", "说明", header=True); r += 1
rows_1 = [
    ("1. 全小写 + 下划线", "Time.TotalTime → total_time", "不用点号、不用驼峰；点号会与属性访问冲突"),
    ("2. C 列只存属性名", "craft_mass", "调用时统一加 game. 前缀，接收者只有一个"),
    ("3. 裸名 = 自己 / 当前", "surface_velocity、mass、pitch、position", "不需要参数，直接读，最短路径留给最常用的值"),
    ("4. 前缀 = 要指定对象", "craft_mass(craft)、part_mass(part)、planet_radius(planet)", "看名字就知道参数是什么；craft_forward 等不带参数的表示自己的火箭"),
    ("5. 限定词放最后", "altitude_agl、apoapsis_time、semi_major_axis", "对象 → 属性 → 限定；排序时自然聚在一起"),
    ("6. 沿用 Vizzy 原词", "periapsis、soi_radius、mach_number", "只在歧义或生硬时改名，降低迁移成本"),
    ("7. 不用 get_ 动词", "craft_mass(craft)", "Python 里属性/方法本身就是读取语义"),
    ("8. 布尔用形容词", "grounded、destroyed、has_terrain、is_player", "不要 *_flag、get_is_* 这类写法"),
    ("9. 数量用 _count", "stage_count、part_count", "比 NumStages / PartCount 更像英文"),
]
for item in rows_1:
    body(r, *item); r += 1

r += 1
section("二、同名冲突怎么消歧", r); r += 1
body(r, "冲突", "处理方式", "", header=True); r += 1
rows_2 = [
    ("mass × 4", "自身 mass；他机 craft_mass；零件 part_mass；星球 planet_mass", ""),
    ("grounded × 2", "自身 grounded；他机 craft_grounded(craft)", ""),
    ("pitch × 2", "操纵输入 pitch；姿态角 pitch_angle", ""),
    ("position × 5", "自身 position；他机 craft_position；零件 part_position；目标 target_position；相机 camera_position", ""),
    ("轨道根数 × 3 组", "自身轨道用裸名 apoapsis / periapsis / period / eccentricity / inclination；他机加 craft_，星球加 planet_", ""),
    ("drag × 2", "自身阻力分量 drag；零件 part_drag", ""),
    ("IDToName × 2", "craft_id_to_name(craft_id)；part_id_to_name(part_id)", ""),
]
for item in rows_2:
    body(r, *item); r += 1

r += 1
section("三、改名清单（其余条目只做了蛇形化）", r); r += 1
body(r, "原名", "新名", "原因", header=True); r += 1
rows_3 = [
    ("Time.WarpAmount", "time_warp", "WarpAmount 生硬，time warp 是通用说法"),
    ("Atmosphere.Air* / Temperature", "atmosphere_density / pressure / temperature …", "统一 atmosphere_ 前缀"),
    ("Nav.Pitch", "pitch_angle", "与 Input.Pitch 消歧，并与 bank_angle 对齐"),
    ("Nav.CraftDirection", "craft_forward", "与 craft_right / craft_up 组成机体轴三件套"),
    ("Misc.CameraPointing", "camera_forward", "指向即前向，与 camera_position / camera_up 成组"),
    ("Misc.NumStages / Stage / Fuel.FuelInStage", "stage_count / current_stage / stage_fuel", "统一「级」的词汇"),
    ("Fuel.AllStages", "total_fuel", "全部级合计算「总燃料」"),
    ("Performance.MaxActiveEngineThrust", "max_engine_thrust", "精简，保留最大推力语义"),
    ("Planet.childPlanets / craftids / soiradius", "planet_children / planet_craft_ids / planet_soi_radius", "分词规范化"),
    ("Part.UnderWater", "part_underwater", "拼写规范化"),
    ("Nav.SideSlip", "side_slip", "分词规范化"),
    ("Craft.IDToName / Part.IDToName / Part.NameToID", "craft_id_to_name / part_id_to_name / part_name_to_id", "方向写进名字，避免 name 指向不明的歧义"),
    ("Input.Slider1–4", "slider_1 – slider_4", "数字分段更易读"),
]
for item in rows_3:
    body(r, *item); r += 1

r += 1
section("四、反例", r); r += 1
body(r, "反例", "问题", "", header=True); r += 1
rows_4 = [
    ("game.get_craft_mass(craft)", "多余动词；Python 不需要 getter", ""),
    ("game.CraftMass(craft)", "驼峰，不符合 PEP 8", ""),
    ('game.read("Craft.Mass", craft)', "能跑，但没有补全、不可读；只作兜底", ""),
    ("game.craft(craft).mass", "两级对象，和 game.mass 的扁平风格冲突", ""),
    ("game.mass2 / game.altitude_new", "用后缀消歧会越积越乱", ""),
    ("game.altitude / game.velocity", "AGL/ASL、轨道/表面各有一版，裸名必然歧义；请用 altitude_asl、surface_velocity", ""),
]
for item in rows_4:
    body(r, *item); r += 1

r += 1
section("五、为什么不采用两级命名空间", r); r += 1
full_row(
    r,
    "game.craft(craft).mass 在大型库里很常见，但这里绝大多数读取没有参数（game.mass、game.throttle、game.position）。"
    "为了少数带参数的读取引入对象包装，会让 API 同时存在两种风格，生成器和类型提示也要处理两级。"
    "扁平 + 前缀同样能靠自动补全分组：输入 game.craft 会列出 31 个名称，其中 26 个带 craft 参数。",
)
r += 2

section("六、新增名称时的自检清单", r); r += 1
for text in [
    "1. 全小写、下划线分隔、没有点号？",
    "2. 是否需要 craft_ / part_ / planet_ 前缀？",
    "3. 限定词（agl / time / count）是否放在最后？",
    "4. 与现有 159 个名字是否重复？",
    "5. 是否与 F 列现有快捷写法冲突？",
    "6. 是否不超过 3 段、24 个字符？",
]:
    full_row(r, text); r += 1

r += 1
section("七、本次检查结果", r); r += 1
body(r, "项目", "结果", "", header=True); r += 1
longest = max(names, key=len)
avg = sum(len(n) for n in names) / len(names)
shortcut_rows = [r for r in range(7, 166) if ws[f"F{r}"].value]
shortcut_names = [ws[f"C{r}"].value for r in shortcut_rows]
prefixes = Counter(
    n.split("_")[0] + "_"
    for n in names
    if "_" in n
    and n.split("_")[0] in {"craft", "planet", "part", "atmosphere", "camera", "target", "terrain"}
)
bare = sum(1 for n in names if "_" not in n)
rows_7 = [
    ("条目数", "159 条，名称 0 重复", ""),
    (
        "现有快捷写法",
        f"{len(shortcut_names)} 个全部保留为规范名：" + "、".join(shortcut_names),
        "",
    ),
    ("最长名称", f"{longest}（{len(longest)} 字符）", ""),
    ("平均长度", f"{avg:.1f} 字符", ""),
    ("前缀分布", "、".join(f"{k} {v}" for k, v in sorted(prefixes.items())) + f"；裸名 {bare}", ""),
    ("命名说明列为空", "表示只做了大小写 / 下划线转换，没有改词", ""),
]
for item in rows_7:
    body(r, *item); r += 1

gs.sheet_view.showGridLines = False
gs.freeze_panes = "A3"

wb.save(DST)
print("saved", DST)
print("longest:", longest, len(longest), "avg:", round(avg, 1))
print("prefixes:", dict(sorted(prefixes.items())))
print("rows with notes:", sum(1 for x in ROWS if x[4]))
for col, width in (("E", 52), ("H", 48), ("I", 66)):
    worst = max(
        (sum(2 if ord(ch) > 127 else 1 for ch in str(ws[f"{col}{r}"].value or "")))
        for r in range(7, 166)
    )
    print(col, "max display width:", worst, "col width:", width)
