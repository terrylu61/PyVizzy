import re
from openpyxl import load_workbook

SRC = r"C:\Users\terry\Downloads\PyVizzy_Name_Mapping.xlsx"
DST = r"C:\Users\terry\Documents\ChatGPT\PyVizzy\PyVizzy_Name_Mapping_optimized.xlsx"

src = load_workbook(SRC)
dst = load_workbook(DST)
print("sheets:", dst.sheetnames)
ws = dst["名称对照"]
print("dims:", ws.dimensions, "freeze:", ws.freeze_panes, "filter:", ws.auto_filter.ref)
print("merged:", [str(m) for m in ws.merged_cells.ranges])

orig = src["名称对照"]
problems = []
for r in range(7, 166):
    for col in ("B", "D", "E"):
        if ws[f"{col}{r}"].value != orig[f"{col}{r}"].value:
            problems.append((col, r, ws[f"{col}{r}"].value, orig[f"{col}{r}"].value))
    if ws[f"F{r}"].value != orig[f"F{r}"].value:
        problems.append(("F", r, ws[f"F{r}"].value, orig[f"F{r}"].value))
print("untouched-column diffs:", problems)

cvals = [ws[f"C{r}"].value for r in range(7, 166)]
print("C count:", len(cvals), "empty:", sum(1 for v in cvals if not (isinstance(v, str) and v)))
print("C unique:", len(set(cvals)))
print("bad format:", [v for v in cvals if not re.fullmatch(r"[a-z][a-z0-9_]*", str(v))])
print("max len:", max(len(v) for v in cvals))

print("G/H/I filled:", sum(1 for r in range(7, 166) if ws[f"G{r}"].value),
      sum(1 for r in range(7, 166) if ws[f"H{r}"].value),
      sum(1 for r in range(7, 166) if ws[f"I{r}"].value))
for r in (6, 7, 8, 46, 58, 91, 110, 163, 165):
    print(r, [ws[f"{c}{r}"].value for c in "BCDEFGHI"])

# quick-shortcut compatibility: every F shortcut must still exist as a canonical name
import json
quick = []
for r in range(7, 166):
    f = ws[f"F{r}"].value
    if f:
        quick.append((r, f, ws[f"C{r}"].value))
print("F shortcuts:", json.dumps(quick, ensure_ascii=False, indent=1))

gs = dst["命名规范"]
print("guide dims:", gs.dimensions, "merge:", len(list(gs.merged_cells.ranges)))
print("guide first rows:")
for r in range(1, 8):
    print(r, [gs.cell(row=r, column=c).value for c in range(2, 5)])

# ensure C keeps its original style
for r in (7, 80, 165):
    c = ws[f"C{r}"]
    print("C style", r, c.font.name, c.font.sz, str(c.font.color.rgb), c.fill.fill_type, str(c.fill.fgColor.rgb), c.number_format)
for col in "GHI":
    c = ws[f"{col}6"]
    print("hdr", col, c.value, c.font.b, c.fill.fill_type, str(c.fill.fgColor.rgb))

# formula check
formulas = [f"{c.coordinate}" for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("=")]
print("formulas:", formulas)
print("row heights sample:", {r: ws.row_dimensions[r].height for r in (2, 5, 6, 7)})
