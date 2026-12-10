import pandas as pd, re, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import FormulaRule, CellIsRule
from openpyxl.comments import Comment

short = pd.read_csv("candidate_shortlist.csv", dtype={"item_id": str})
ali = pd.read_csv("aliexpress_supplier_clean.csv", dtype={"item_id": str})
amz = pd.read_csv("amazon_de_demand_clean.csv", dtype={"asin": str})
cols = ["item_id","price","other","welcome","free","shipcost","deliv","fb","rev","left","maxpp","unav","choice","vat","shiptext"]
pp = pd.read_csv("pp_bg.txt", sep="|", names=cols, dtype=str, keep_default_na=False)

def unavailable(r):
    return r["fb"] == "" and ("Electric Mountain Bike" in r["shiptext"] or "Car Coaster" in r["shiptext"])
pp["available_BG"] = ~pp.apply(unavailable, axis=1)

MON = {m:i for i,m in enumerate(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],1)}
def parse_window(text):
    m = re.search(r"Delivery:\s*([A-Z][a-z]{2})\.?\s*(\d{1,2})\s*-\s*(?:([A-Z][a-z]{2})\.?\s*)?(\d{1,2})", text)
    if not m: return (None, None)
    m1, d1, m2, d2 = m.group(1), int(m.group(2)), m.group(3) or m.group(1), int(m.group(4))
    y1 = 2026 if MON[m1] >= 11 else 2027
    y2 = 2026 if MON[m2] >= 11 else 2027
    return dt.date(y1, MON[m1], d1), dt.date(y2, MON[m2], d2)
pp[["deliv_earliest","deliv_latest"]] = pp["shiptext"].apply(lambda t: pd.Series(parse_window(t)))
pp["free_threshold"] = pp["shiptext"].str.contains("over €9.33")
pp = pp.merge(short, on="item_id", how="right")

wb = Workbook()
F = "Arial"
hdr_font = Font(name=F, bold=True, color="FFFFFF"); hdr_fill = PatternFill("solid", fgColor="4A3B32")
inp_fill = PatternFill("solid", fgColor="FFFF00"); blue = Font(name=F, color="0000FF"); base = Font(name=F)
thin = Side(style="thin", color="D9D9D9")

def style_header(ws, row=1):
    for c in ws[row]:
        c.font = hdr_font; c.fill = hdr_fill; c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 45

# ---------------- Sheet 1: Assumptions ----------------
asm = wb.active; asm.title = "Assumptions"
rows = [
    ("Setting", "Value", "Notes / source"),
    ("PHP per 1 EUR", 70, "Revolut live rate on 2026-11-29 showed 1 EUR = 69.84 PHP; rounded to 70."),
    ("Data collected on", dt.date(2026,11,29), "All prices and delivery dates are a snapshot of this day."),
    ("Ship-to country for price check", "Bulgaria", "Prices on AliExpress product pages, ship-to Bulgaria, currency EUR, VAT included."),
    ("Christmas delivery deadline", dt.date(2026,12,24), "Used for 'Arrives before Christmas?' (if ordered on the collection date)."),
    ("Min. seller positive feedback %", 90, "Below this = 'Review' (seller risk)."),
    ("Payment + platform fee % (estimate)", 0.05, "ESTIMATE for profit columns – replace with your real Shopify plan + payment fees."),
    ("Free-shipping threshold (EUR)", 9.33, "Many listings ship free only on orders over €9.33 (seen on product pages)."),
    ("", "", ""),
    ("How to use", "", ""),
    ("Yellow cells", "", "Your inputs: Retail price (EUR) and Your decision in the Product Tracker. Everything else is data or formulas."),
    ("Blue numbers", "", "Hardcoded settings you can change on this sheet."),
    ("Status rule", "", "FAIL = not available to Bulgaria. REVIEW = seller below min %, 'max 1 per shopper', or no delivery date shown. PASS = everything OK."),
    ("Price warning", "", "Search-page prices were 'Welcome deal' first-order prices. Use 'Cost to us (EUR)' from the product page, not the search price."),
    ("Legal reminder", "", "None of these listings are proven licensed Bubu/Dudu (Yier & Bubu) merchandise; 'Official/Genuine' in titles is a seller claim."),
]
for r in rows: asm.append(r)
style_header(asm)
for r in range(2, 9):
    asm.cell(r, 2).font = blue
asm["B3"].number_format = "yyyy-mm-dd"; asm["B5"].number_format = "yyyy-mm-dd"; asm["B7"].number_format = "0.0%"
asm["B8"].number_format = "€#,##0.00"
for r in range(10, 16): asm.cell(r,1).font = Font(name=F, bold=True)
asm["A10"].font = Font(name=F, bold=True, size=12)
asm.column_dimensions["A"].width = 36; asm.column_dimensions["B"].width = 16; asm.column_dimensions["C"].width = 110
for row in asm.iter_rows(min_row=2):
    for c in row:
        if c.font != blue and not c.font.bold: c.font = base
asm["B11"].fill = inp_fill

# ---------------- Sheet 2: Product Tracker ----------------
ws = wb.create_sheet("Product Tracker", 0)
headers = ["#", "Item ID", "Group", "Priority", "Rank in group", "Category", "Product title", "AliExpress link",
           "Available to Bulgaria?", "Cost to us (EUR, BG, incl. VAT)", "Search price (EUR, welcome deal)",
           "Free shipping?", "Free only over €9.33?", "Delivery earliest", "Delivery latest",
           "Days to deliver (max)", "Arrives before Christmas?", "Seller positive %", "Reviews (page)",
           "Rating", "Units sold", "Stock left (if shown)", "Max 1 per shopper?", "Christmas item?",
           "Claims 'official'?", "Candidate score", "Status", "Retail price (EUR)", "Fees (EUR)",
           "Profit per sale (EUR)", "Margin %", "Your decision", "Notes"]
ws.append(headers); style_header(ws)
order = pp.sort_values(["priority","mix_group","rank_in_group"], key=lambda c: c.map({"core":0,"backup":1}) if c.name=="priority" else c)
def num(x):
    try: return float(str(x).replace(",",""))
    except: return None
for i, (_, r) in enumerate(order.iterrows(), start=2):
    avail = bool(r["available_BG"])
    note = ""
    if not avail: note = "Product page did not open for Bulgaria (removed or not sold to the EU)."
    elif r["deliv_latest"] is None or pd.isna(r["deliv_latest"]): note = "Delivery date not shown on page – check manually."
    if str(r["item_id"]) == "ITEM-0363": note = "Very low price (€0.50) – check variant price before listing."
    vals = [i-1, r["item_id"], r["mix_group"], r["priority"], int(r["rank_in_group"]), r["category"], r["title_x"] if "title_x" in r else r["title"],
            r["product_url"], "Yes" if avail else "No",
            num(r["price"]) if avail else None, r["price_eur"],
            ("Yes" if r["free"]=="true" else "No") if avail else None,
            ("Yes" if r["free_threshold"] else "No") if avail else None,
            r["deliv_earliest"] if avail and not pd.isna(r["deliv_earliest"]) else None,
            r["deliv_latest"] if avail and not pd.isna(r["deliv_latest"]) else None,
            None, None,
            num(r["fb"]) if avail else None, num(r["rev"]) if avail else None,
            r["rating"] if not pd.isna(r["rating"]) else None, int(r["units_sold"]),
            num(r["left"]) if avail else None,
            ("Yes" if r["maxpp"]=="true" else "No") if avail else None,
            "Yes" if r["is_christmas"] else "No", "Yes" if r["claims_official"] else "No",
            r["candidate_score"], None, None, None, None, None, None, note]
    ws.append(vals)
    # formulas
    ws.cell(i, 16).value = f'=IF(O{i}="","",O{i}-Assumptions!$B$3)'
    ws.cell(i, 17).value = f'=IF(O{i}="","Unknown",IF(O{i}<=Assumptions!$B$5,"Yes","No"))'
    ws.cell(i, 27).value = (f'=IF(I{i}="No","FAIL",IF(OR(R{i}<Assumptions!$B$6,W{i}="Yes",O{i}=""),"REVIEW","PASS"))')
    ws.cell(i, 29).value = f'=IF(AB{i}="","",AB{i}*Assumptions!$B$7)'
    ws.cell(i, 30).value = f'=IF(OR(AB{i}="",J{i}=""),"",AB{i}-J{i}-AC{i})'
    ws.cell(i, 31).value = f'=IF(OR(AD{i}="",AB{i}=0),"",AD{i}/AB{i})'
    ws.cell(i, 8).hyperlink = r["product_url"]; ws.cell(i, 8).value = "Open"
    ws.cell(i, 28).fill = inp_fill; ws.cell(i, 32).fill = inp_fill
last = ws.max_row
fmt = {10:"€#,##0.00", 11:"€#,##0.00", 14:"dd mmm yyyy", 15:"dd mmm yyyy", 16:"0", 18:'0.0"%"', 19:"#,##0",
       20:"0.0", 21:"#,##0", 26:"0.0", 28:"€#,##0.00", 29:"€#,##0.00", 30:"€#,##0.00;[Red]-€#,##0.00", 31:"0.0%"}
for r in range(2, last+1):
    for c in range(1, len(headers)+1):
        cell = ws.cell(r, c); cell.font = base; cell.border = Border(bottom=thin)
        if c in fmt: cell.number_format = fmt[c]
    ws.cell(r, 8).font = Font(name=F, color="0563C1", underline="single")
widths = [5,19,12,9,7,15,55,8,10,12,12,9,10,12,12,9,11,9,8,7,9,8,9,9,9,9,10,10,9,10,9,14,45]
for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "H2"
tab = Table(displayName="ProductTracker", ref=f"A1:{get_column_letter(len(headers))}{last}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
ws.add_table(tab)
green = PatternFill("solid", fgColor="C6EFCE"); amber = PatternFill("solid", fgColor="FFEB9C"); red = PatternFill("solid", fgColor="FFC7CE")
rng = f"AA2:AA{last}"
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"PASS"'], fill=green))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"REVIEW"'], fill=amber))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"FAIL"'], fill=red))
ws.conditional_formatting.add(f"I2:I{last}", CellIsRule(operator="equal", formula=['"No"'], fill=red))
ws["J1"].comment = Comment("Price on the AliExpress product page with ship-to Bulgaria, EUR, VAT included, default variant, not signed in. Collected 2026-11-29.", "Claude")
ws["K1"].comment = Comment("Price from the search results page (PHP converted at 70). Mostly first-order 'welcome deal' prices – NOT what we will pay.", "Claude")
ws["AB1"].comment = Comment("YOUR INPUT: the price you plan to sell at on your store.", "Claude")
ws["AF1"].comment = Comment("YOUR INPUT: e.g. Keep / Drop / Maybe", "Claude")

# ---------------- Sheet 3: Summary ----------------
sm = wb.create_sheet("Summary", 1)
sm.append(["Group", "Store target", "Candidates", "Available to BG", "PASS", "REVIEW", "FAIL", "Avg cost to us (EUR)", "Enough PASS for target?"])
style_header(sm)
targets = {"plush":19,"keychain":14,"figure_ornament":6,"mug_cup":5,"clothing":6,"home_other":5}
T = "'Product Tracker'!"
for j, (g, t) in enumerate(targets.items(), start=2):
    sm.append([g, t,
               f'=COUNTIFS({T}$C$2:$C${last},A{j})',
               f'=COUNTIFS({T}$C$2:$C${last},A{j},{T}$I$2:$I${last},"Yes")',
               f'=COUNTIFS({T}$C$2:$C${last},A{j},{T}$AA$2:$AA${last},"PASS")',
               f'=COUNTIFS({T}$C$2:$C${last},A{j},{T}$AA$2:$AA${last},"REVIEW")',
               f'=COUNTIFS({T}$C$2:$C${last},A{j},{T}$AA$2:$AA${last},"FAIL")',
               f'=IFERROR(AVERAGEIFS({T}$J$2:$J${last},{T}$C$2:$C${last},A{j}),"")',
               f'=IF(E{j}>=B{j},"Yes","Short by "&(B{j}-E{j}))'])
tot = sm.max_row + 1
sm.append(["TOTAL", f"=SUM(B2:B{tot-1})", f"=SUM(C2:C{tot-1})", f"=SUM(D2:D{tot-1})", f"=SUM(E2:E{tot-1})",
           f"=SUM(F2:F{tot-1})", f"=SUM(G2:G{tot-1})", f'=IFERROR(AVERAGE({T}$J$2:$J${last}),"")',
           f'=IF(E{tot}+F{tot}>=B{tot},"Yes, incl. REVIEW items","Short")'])
for c in sm[tot]: c.font = Font(name=F, bold=True)
sm.append([])
sm.append(["Key checks", "Value"])
k = sm.max_row
for c in sm[k]: c.font = Font(name=F, bold=True)
sm.append(["Arrives before Christmas (Yes)", f'=COUNTIF({T}$Q$2:$Q${last},"Yes")'])
sm.append(["Avg search price (EUR) of available items", f'=IFERROR(AVERAGEIFS({T}$K$2:$K${last},{T}$I$2:$I${last},"Yes"),"")'])
sm.append(["Avg real cost to us (EUR) of same items", f'=IFERROR(AVERAGEIFS({T}$J$2:$J${last},{T}$I$2:$I${last},"Yes",{T}$K$2:$K${last},">0"),"")'])
sm.append(["Real cost vs search price (x)", f"=IFERROR(B{k+3}/B{k+2},\"\")"])
for r in range(2, sm.max_row+1):
    for c in sm[r]:
        if not c.font.bold: c.font = base
    sm.cell(r, 8).number_format = "€#,##0.00"
sm[f"B{k+2}"].number_format = "€#,##0.00"; sm[f"B{k+3}"].number_format = "€#,##0.00"; sm[f"B{k+4}"].number_format = '0.00"x"'
for col, w in zip("ABCDEFGHI", [42,12,12,14,8,9,8,18,24]): sm.column_dimensions[col].width = w

# ---------------- Sheet 4/5: raw-ish data ----------------
def df_sheet(name, df, money_cols=()):
    s = wb.create_sheet(name)
    s.append(list(df.columns)); style_header(s)
    for row in df.itertuples(index=False):
        s.append([None if (isinstance(v, float) and pd.isna(v)) else v for v in row])
    for r in s.iter_rows(min_row=2):
        for c in r: c.font = base
    for i, c in enumerate(df.columns, 1):
        s.column_dimensions[get_column_letter(i)].width = 60 if c == "title" else 14
    s.freeze_panes = "B2"
    s.auto_filter.ref = s.dimensions
    return s
df_sheet("AliExpress all (clean)", ali)
df_sheet("Amazon.de competitors", amz)

wb.save("BubuDudu_Product_Research.xlsx")
print("rows", last-1)
