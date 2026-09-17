"""Build an Excel BOM from a parts CSV.

Usage:
    uv run python scripts/bom_to_xlsx.py bom/parts-preliminary.csv bom/ping-pong-bom-preliminary.xlsx

Sheet 'BOM'    : engineering BOM with cost formulas and summary.
Sheet 'JLCPCB' : assembly upload format (Comment, Designator, Footprint, LCSC Part #).
"""
import csv
import datetime
import sys
import math

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

src, dst = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src, encoding="utf-8")))

wb = Workbook()
ws = wb.active
ws.title = "BOM"
hdr_fill = PatternFill("solid", fgColor="1B1F24")
hdr_font = Font(bold=True, color="FFFFFF")
dnp_fill = PatternFill("solid", fgColor="EEEEEE")
verify_fill = PatternFill("solid", fgColor="FBF0DA")
border = Border(bottom=Side(style="thin", color="D6DAE0"))

ws["A1"] = "Ping Pong board - preliminary BOM"
ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = (
    f"Generated {datetime.date.today()}. References, values and footprints match the schematic; supplier selections and prices remain preliminary."
)
ws["A2"].font = Font(italic=True, color="5C6570")

cols = ["Item", "Qty", "Ref Des", "Value", "Description", "MPN", "Manufacturer", "Package",
        "LCSC", "Class", "Unit price", "Ext price", "Populate", "Notes"]
ws.append([])
ws.append(cols)
HR = 4
for c in range(1, len(cols) + 1):
    cell = ws.cell(row=HR, column=c)
    cell.fill = hdr_fill
    cell.font = hdr_font
    cell.alignment = Alignment(vertical="center")

r = HR
for i, p in enumerate(rows, 1):
    r += 1
    price = float(p["UnitPrice"]) if p["UnitPrice"] else None
    ws.append([i, int(p["Qty"]), p["Ref"], p["Value"], p["Description"], p["MPN"],
               p["Manufacturer"], p["Package"], p["LCSC"], p["Class"], price, None,
               p["Populate"], p["Notes"]])
    ws.cell(row=r, column=12).value = f'=IF(M{r}="Yes",IF(ISNUMBER(K{r}),B{r}*K{r},""),0)'
    for c in (11, 12):
        ws.cell(row=r, column=c).number_format = '"$"#,##0.00'
    for c in range(1, len(cols) + 1):
        ws.cell(row=r, column=c).border = border
    if p["Populate"] != "Yes":
        for c in range(1, len(cols) + 1):
            ws.cell(row=r, column=c).fill = dnp_fill
    elif "Verify" in p["Notes"] or "confirmed" in p["Notes"]:
        ws.cell(row=r, column=14).fill = verify_fill
    for c in list(range(3, 11)) + [14]:
        ws.cell(row=r, column=c).alignment = Alignment(wrap_text=True, vertical="top")
last = r

summary = [
    ("Populated line items", f'=COUNTIF(M{HR + 1}:M{last},"Yes")', None),
    ("Populated placements", f'=SUMIF(M{HR + 1}:M{last},"Yes",B{HR + 1}:B{last})', None),
    ("Extended-part line items", f'=COUNTIFS(J{HR + 1}:J{last},"Extended",M{HR + 1}:M{last},"Yes")', None),
    ("Known component subtotal", f"=SUM(L{HR + 1}:L{last})", '"$"#,##0.00'),
    ("Unpriced BOM lines", f"=COUNTBLANK(K{HR + 1}:K{last})", None),
    ("Note", "Excludes PCB, assembly, setup fees, and unpriced components.", None),
]
r += 1
for label, value, fmt in summary:
    r += 1
    ws.cell(row=r, column=10, value=label).font = Font(bold=True)
    cell = ws.cell(row=r, column=12, value=value)
    if fmt:
        cell.number_format = fmt

widths = [6, 5, 26, 12, 44, 26, 18, 20, 11, 10, 11, 11, 9, 50]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = ws.cell(row=HR + 1, column=1)
ws.auto_filter.ref = f"A{HR}:{get_column_letter(len(cols))}{last}"

js = wb.create_sheet("JLCPCB")
js.append(["Comment", "Designator", "Footprint", "LCSC Part #"])
for c in range(1, 5):
    cell = js.cell(row=1, column=c)
    cell.fill = hdr_fill
    cell.font = hdr_font
for p in rows:
    if p["Populate"] == "Yes":
        js.append([p["Value"], p["Ref"], p["Footprint"], p["LCSC"]])
for i, w in enumerate([25, 30, 72, 14], 1):
    js.column_dimensions[get_column_letter(i)].width = w

# Explicit heights keep wrapped BOM notes and exact footprint names readable in viewers.
for row in ws.iter_rows(min_row=HR+1, max_row=last):
    lines = max(math.ceil(len(str(c.value or "")) / max(5, widths[c.column-1]-2))
                for c in row if c.column in list(range(3,11))+[14])
    ws.row_dimensions[row[0].row].height = max(30, 16*(lines+1))
for row in js.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    lines = max(math.ceil(len(str(c.value or ""))/width) for c,width in zip(row,[23,28,70,12]))
    js.row_dimensions[row[0].row].height = max(30,16*(lines+1))
js.freeze_panes = "A2"
js.auto_filter.ref = f"A1:D{js.max_row}"
# Summary labels span otherwise empty columns; formulas remain in column L.
for rr in range(last+2,last+8):
    label = ws.cell(rr,10).value
    ws.cell(rr,10).value = None
    ws.cell(rr,8,label).font = Font(bold=True)
    ws.row_dimensions[rr].height = 30
wb.save(dst)
print(f"wrote {dst}: {len(rows)} lines")
