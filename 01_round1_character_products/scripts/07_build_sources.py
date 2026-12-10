"""Source links per category: full AliExpress URL for every catalog product (+ backups), grouped by collection."""
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
FN = "BubuDudu_Product_Research.xlsx"
v = load_workbook(FN, data_only=True)
cat = [r for r in v["Store Catalog (64)"].iter_rows(min_row=2, max_col=17, values_only=True) if r[1]]
fl = {r[0]: r for r in v["Final List (draft)"].iter_rows(min_row=2, max_col=13, values_only=True) if r[0]}
tr = v["Product Tracker"]; th = [c.value for c in tr[1]]; T = {r[th.index("Item ID")]: r for r in tr.iter_rows(min_row=2, values_only=True)}
wb = load_workbook(FN)
if "Source Links" in wb.sheetnames: del wb["Source Links"]
ws = wb.create_sheet("Source Links", 2)
F = "Arial"; B = Font(name=F); BOLD = Font(name=F, bold=True)
ws["A1"] = "Supplier source links per category – AliExpress product pages (checked with ship-to Bulgaria, 29–30 Nov 2026)"; ws["A1"].font = Font(name=F, bold=True, size=13)
ws["A2"] = "Every product in the Store Catalog (64) plus the backups. Click a link to open the exact supplier listing."; ws["A2"].font = B
hdr = ["#", "Item ID", "Listing type", "Markets", "Status", "Seller positive %", "Cost (EUR)", "Price (EUR)", "AliExpress title", "Source link (AliExpress)"]
row = 4
COLLS = ["Plush", "Keychains & Charms", "Figures & Blind Boxes", "Mugs & Cups", "Couple Clothing", "Home & Gifts"]
cat_fill = PatternFill("solid", fgColor="E8DCCB"); hfill = PatternFill("solid", fgColor="4A3B32")
thin = Side(style="thin", color="D9D9D9")
def put_header(r):
    for j, h in enumerate(hdr, 1):
        c = ws.cell(r, j, h); c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = hfill
def put_item(r, n, iid, ltype, mk):
    t = T.get(iid)
    url = f"https://www.aliexpress.com/item/{iid}.html"
    vals = [n, iid, ltype, mk, t[th.index("Status")], t[th.index("Seller positive %")], t[th.index("Cost to us (EUR)")],
            t[th.index("Final price (EUR)")], t[th.index("Product title")], url]
    for j, val in enumerate(vals, 1):
        c = ws.cell(r, j, val); c.font = B; c.border = Border(bottom=thin)
    ws.cell(r, 10).hyperlink = url; ws.cell(r, 10).font = Font(name=F, color="0563C1", underline="single")
    ws.cell(r, 7).number_format = "€#,##0.00"; ws.cell(r, 8).number_format = "€#,##0.00"; ws.cell(r, 6).number_format = '0.0"%"'
total = 0
for coll in COLLS:
    items = [r for r in cat if r[2] == coll]
    c = ws.cell(row, 1, f"{coll}  ({len(items)} products)"); c.font = Font(name=F, bold=True, size=12)
    for j in range(1, 11): ws.cell(row, j).fill = cat_fill
    row += 1; put_header(row); row += 1
    for n, r in enumerate(items, 1):
        put_item(row, n, r[1], r[3], r[4]); row += 1; total += 1
    row += 1
# backups
bak = [k for k, r in fl.items() if r[1] == "BACKUP"]
c = ws.cell(row, 1, f"BACKUPS – not in the catalog ({len(bak)})"); c.font = Font(name=F, bold=True, size=12)
for j in range(1, 11): ws.cell(row, j).fill = PatternFill("solid", fgColor="FFEB9C")
row += 1; put_header(row); ws.cell(row, 3).value = "Why backup"; row += 1
for n, k in enumerate(bak, 1):
    put_item(row, n, k, fl[k][3], "—"); ws.cell(row, 3).alignment = Alignment(wrap_text=True); row += 1
for col, w in zip("ABCDEFGHIJ", [5, 19, 22, 14, 13, 10, 10, 10, 60, 52]): ws.column_dimensions[col].width = w
ws.freeze_panes = "A4"
wb.save(FN); print("catalog links", total, "backups", len(bak))
