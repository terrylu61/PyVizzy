import json
from openpyxl import load_workbook

path = r"C:\Users\terry\Downloads\PyVizzy_Name_Mapping.xlsx"
wb = load_workbook(path, data_only=False)
ws = wb.worksheets[0]

out = {}
out["title"] = ws.title
out["cells"] = {
    "B2": ws["B2"].value,
    "B3": ws["B3"].value,
    "B5": ws["B5"].value,
    "B6": ws["B6"].value,
    "C6": ws["C6"].value,
    "D6": ws["D6"].value,
    "E6": ws["E6"].value,
    "F6": ws["F6"].value,
}
out["freeze"] = ws.freeze_panes
out["auto_filter"] = str(ws.auto_filter.ref)
out["col_widths"] = {k: v.width for k, v in ws.column_dimensions.items()}
out["row_heights"] = {k: v.height for k, v in ws.row_dimensions.items() if v.height}
out["data_validations"] = [
    {"type": dv.type, "formula1": dv.formula1, "ranges": str(dv.sqref)} for dv in ws.data_validations.dataValidation
]
out["cond_fmt"] = [str(r) for r in ws.conditional_formatting]

styles = {}
for coord in ["B2", "B3", "B5", "B6", "C6", "C7", "C8", "B7", "D7", "E7", "F7"]:
    c = ws[coord]
    styles[coord] = {
        "font": {"name": c.font.name, "sz": c.font.sz, "b": c.font.b, "color": str(c.font.color.rgb) if c.font.color else None},
        "fill": str(c.fill.fgColor.rgb) if c.fill and c.fill.fgColor else None,
        "fill_type": c.fill.fill_type if c.fill else None,
        "align": {"h": c.alignment.horizontal, "v": c.alignment.vertical, "wrap": c.alignment.wrap_text},
        "border": c.border.bottom.style,
        "numfmt": c.number_format,
    }
out["styles"] = styles
out["hidden_cols"] = [k for k, v in ws.column_dimensions.items() if v.hidden]
out["C_values_sample"] = [ws[f"C{r}"].value for r in range(7, 30)]
out["C_style_types"] = {}
for r in range(7, 166):
    c = ws[f"C{r}"]
    key = (c.font.sz, str(c.font.color.rgb) if c.font.color else None, c.fill.fill_type, str(c.fill.fgColor.rgb) if c.fill.fgColor else None)
    out["C_style_types"][str(key)] = out["C_style_types"].get(str(key), 0) + 1

with open("workbook_meta.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("ok")
