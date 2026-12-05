import sys
from openpyxl import load_workbook

path = r"C:\Users\terry\Downloads\PyVizzy_Name_Mapping.xlsx"
wb = load_workbook(path, data_only=False)
print("SHEETS:", wb.sheetnames)
for ws in wb.worksheets:
    print("=" * 80)
    print("SHEET:", ws.title, "dims:", ws.dimensions, "max_row:", ws.max_row, "max_col:", ws.max_column)
    print("merged:", ws.merged_cells.ranges)
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=ws.max_column):
        vals = []
        for c in row:
            if c.value is not None:
                vals.append(f"{c.coordinate}={c.value!r}")
        if vals:
            print(" | ".join(vals))
