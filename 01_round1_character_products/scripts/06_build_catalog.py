"""STEP 7: Store catalog – the 68 products Mia approved on 2026-11-30 (all INCLUDE rows of the Final List)."""
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table, TableStyleInfo
FN = "BubuDudu_Product_Research.xlsx"
v = load_workbook(FN, data_only=True)
fl = v["Final List (draft)"]
keep = [(r[0], r[1], r[2]) for r in fl.iter_rows(min_row=2, values_only=True) if r[0] and str(r[1]).startswith("INCLUDE")]
assert len(keep) == 64, len(keep)
wb = load_workbook(FN)
f = wb["Final List (draft)"]
for c in f[2]:
    if c.value == "Worldwide total": c.value = "EU + non-EU total"
for n in [n for n in wb.sheetnames if n.startswith("Store Catalog")]: del wb[n]
ws = wb.create_sheet("Store Catalog (64)", 1)
F = "Arial"; B = Font(name=F)
COLL = {"Plush": "Plush", "Keychain": "Keychains & Charms", "Figure": "Figures & Blind Boxes",
        "Mug/cup": "Mugs & Cups", "Clothing": "Couple Clothing", "Home/other": "Home & Gifts"}
hdr = ["#", "Item ID", "Shopify collection", "Listing type", "Markets", "Store title (to write)", "AliExpress title",
       "Price (EUR)", "Cost (EUR)", "Fixed shipping (EUR)", "Profit after ads (EUR)", "Sell in EU?", "Sell in US?",
       "Sell in Philippines?", "Christmas item?", "Arrives before Christmas?", "AliExpress link", "Imported to Shopify?"]
ws.append(hdr)
for c in ws[1]:
    c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="4A3B32"); c.alignment = Alignment(wrap_text=True, vertical="center")
ws.row_dimensions[1].height = 40
th = wb["Product Tracker"]; th_h = [c.value for c in th[1]]; lt = th.max_row
def lk(name, r):
    c = L(th_h.index(name) + 1)
    return f"=IFERROR(INDEX('Product Tracker'!${c}$2:${c}${lt},MATCH($B{r},'Product Tracker'!$B$2:$B${lt},0)),\"\")"
order = sorted(keep, key=lambda k: (list(COLL).index(k[2]), k[1]))
for n, (iid, dec, role) in enumerate(order, start=2):
    ltype = "Add-on / bundle" if "add-on" in dec else "Main product"
    mk = "Non-EU only" if "non-EU" in dec else "EU + non-EU"
    ws.append([n - 1, iid, COLL[role], ltype, mk, None])
    for col_i, name in enumerate(["Product title", "Final price (EUR)", "Cost to us (EUR)", "Fixed shipping fee (EUR)",
                                  "Profit after ads (EUR)", "Sell in EU?", "Sell in US?", "Sell in Philippines?",
                                  "Christmas item?", "Arrives before Christmas?"], start=7):
        ws.cell(n, col_i).value = lk(name, n)
    ws.cell(n, 17).value = "Open"; ws.cell(n, 17).hyperlink = f"https://www.aliexpress.com/item/{iid}.html"
    for c in (6, 18): ws.cell(n, c).fill = PatternFill("solid", fgColor="FFFF00")
last = ws.max_row
thin = Side(style="thin", color="D9D9D9")
for r in range(2, last + 1):
    for c in range(1, len(hdr) + 1):
        cell = ws.cell(r, c); cell.font = B; cell.border = Border(bottom=thin)
    for c in (8, 9, 10): ws.cell(r, c).number_format = "€#,##0.00"
    ws.cell(r, 11).number_format = "€#,##0.00;[Red]-€#,##0.00"
    ws.cell(r, 17).font = Font(name=F, color="0563C1", underline="single")
for c, w in zip(range(1, 19), [5, 19, 20, 15, 13, 30, 55, 10, 10, 10, 11, 16, 24, 22, 10, 12, 9, 12]): ws.column_dimensions[L(c)].width = w
ws.freeze_panes = "C2"
t = Table(displayName="StoreCatalog", ref=f"A1:{L(len(hdr))}{last}"); t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t)
sc = 20
ws.cell(1, sc, "Collection").font = Font(name=F, bold=True); ws.cell(1, sc + 1, "Products").font = Font(name=F, bold=True)
ws.cell(1, sc + 2, "of which EU").font = Font(name=F, bold=True)
for k, cname in enumerate(COLL.values(), start=2):
    ws.cell(k, sc, cname); ws.cell(k, sc + 1, f'=COUNTIF($C$2:$C${last},T{k})')
    ws.cell(k, sc + 2, f'=COUNTIFS($C$2:$C${last},T{k},$E$2:$E${last},"EU + non-EU")')
tk = 2 + len(COLL)
ws.cell(tk, sc, "TOTAL").font = Font(name=F, bold=True)
ws.cell(tk, sc + 1, f"=SUM(U2:U{tk-1})").font = Font(name=F, bold=True); ws.cell(tk, sc + 2, f"=SUM(V2:V{tk-1})").font = Font(name=F, bold=True)
ws.column_dimensions["T"].width = 22
wb.save(FN); print("catalog rows", last - 1)
