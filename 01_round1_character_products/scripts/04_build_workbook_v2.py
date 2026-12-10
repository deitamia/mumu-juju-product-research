import pandas as pd, re, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.comments import Comment

short = pd.read_csv("candidate_shortlist.csv", dtype={"item_id": str})
ali = pd.read_csv("aliexpress_supplier_clean.csv", dtype={"item_id": str})
amz = pd.read_csv("amazon_de_demand_clean.csv", dtype={"asin": str})
cols = ["item_id","price","other","welcome","free","shipcost","deliv","fb","rev","left","maxpp","unav","choice","vat","shiptext"]
pp = pd.read_csv("pp_bg.txt", sep="|", names=cols, dtype=str, keep_default_na=False)
pp["available_BG"] = ~pp.apply(lambda r: r["fb"] == "" and ("Electric Mountain Bike" in r["shiptext"] or "Car Coaster" in r["shiptext"]), axis=1)
MON = {m:i for i,m in enumerate(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],1)}
def win(t):
    m = re.search(r"Delivery:\s*([A-Z][a-z]{2})\.?\s*(\d{1,2})\s*-\s*(?:([A-Z][a-z]{2})\.?\s*)?(\d{1,2})", t)
    if not m: return (None, None)
    m1, d1, m2, d2 = m.group(1), int(m.group(2)), m.group(3) or m.group(1), int(m.group(4))
    y = lambda mm: 2026 if MON[mm] >= 11 else 2027
    return dt.date(y(m1), MON[m1], d1), dt.date(y(m2), MON[m2], d2)
pp[["de","dl"]] = pp["shiptext"].apply(lambda t: pd.Series(win(t)))
pp["thr"] = pp["shiptext"].str.contains("over €9.33")
pp = pp.merge(short, on="item_id", how="right").merge(ali[["item_id","original_price_eur"]], on="item_id", how="left")
pp["candidate_score"] = pp["candidate_score"].fillna(0)

# Amazon.de benchmark: median EUR price per category (only listings that show a price)
bench = amz[amz["has_price"]].groupby("category")["price_eur"].median().round(2).to_dict()

wb = Workbook(); F = "Arial"
H = Font(name=F, bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="4A3B32")
Y = PatternFill("solid", fgColor="FFFF00"); BLUE = Font(name=F, color="0000FF"); B = Font(name=F); BOLD = Font(name=F, bold=True)
thin = Side(style="thin", color="D9D9D9")
def header(ws, row=1):
    for c in ws[row]:
        c.font = H; c.fill = HF; c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 48

# ================= Assumptions =================
A = wb.active; A.title = "Assumptions"
A.append(["Setting", "Value", "Notes / source"])
rows = [  # (label, value, fmt, note)  -> rows 2..
 ("PHP per 1 EUR", 70, "0.00", "Revolut live rate 2026-11-29: 1 EUR = 69.84 PHP, rounded."),                       #2
 ("Data collected on", dt.date(2026,11,29), "yyyy-mm-dd", "Prices/delivery are a snapshot of this day."),          #3
 ("Christmas delivery deadline", dt.date(2026,12,24), "yyyy-mm-dd", "For 'Arrives before Christmas?' if ordered on the collection date."), #4
 ("Min. seller positive feedback %", 90, "0", "Below this = REVIEW."),                                              #5
 ("Free-shipping threshold (EUR)", 9.33, "€#,##0.00", "AliExpress product pages: free shipping only on orders over €9.33 for many items."), #6
 ("Shipping we pay if order < threshold (EUR)", 2.00, "€#,##0.00", "ESTIMATE – not yet verified. Check at AliExpress checkout or in the dropshipping app."), #7
 ("Payment fee % per sale", 0.03, "0.0%", "ESTIMATE. Shopify Payments works in Bulgaria; exact Bulgarian rate not confirmed. Reference: UK Basic plan is 2% + 25p domestic, +2% for international cards."), #8
 ("Payment fee fixed per sale (EUR)", 0.30, "€#,##0.00", "ESTIMATE (see above)."),                                    #9
 ("Ad cost per order (EUR)", 3.00, "€#,##0.00", "ESTIMATE of marketing cost to win one order (CPA). Replace with real numbers once ads run."), #10
 ("Markup if cost < tier 1 limit", 3.0, '0.0"x"', "Cheap items need a bigger multiplier to cover fixed fees, shipping and ads."),   #11
 ("Tier 1 limit (EUR)", 5, "€#,##0.00", ""),                                                                           #12
 ("Markup if cost < tier 2 limit", 2.5, '0.0"x"', ""),                                                                 #13
 ("Tier 2 limit (EUR)", 15, "€#,##0.00", ""),                                                                          #14
 ("Markup if cost >= tier 2 limit", 2.0, '0.0"x"', "Expensive items: smaller multiplier keeps the price realistic."),  #15
 ("Search-price to real-cost ratio", 1.66, "0.00", "Measured on 69 products: real Bulgaria page price / search price. Used only to ESTIMATE cost of non-EU items."), #16
 ("Shopify plan per month (EUR)", 29, "€#,##0", "ESTIMATE for break-even only – check Shopify's price for Bulgaria."),  #17
 ("VAT registered?", "No", "@", "Bulgaria: mandatory VAT registration above EUR 51,130 turnover (2026). Model assumes NOT registered: no VAT added to your prices, no VAT reclaimed on costs. Not tax advice."), #18
]
for lab, val, f, note in rows:
    A.append([lab, val, note])
for r in range(2, 2+len(rows)):
    A.cell(r,2).number_format = rows[r-2][2]; A.cell(r,2).font = BLUE; A.cell(r,2).fill = Y
    A.cell(r,1).font = B; A.cell(r,3).font = B
r0 = A.max_row + 2
notes = [
 ("How to use", ""),
 ("Yellow cells", "Inputs you can change: this whole Value column, plus 'Your price' and 'Your decision' in the Product Tracker."),
 ("Price logic", "Suggested price = cost × markup tier, rounded up to x.99. If you type 'Your price', that is used instead."),
 ("Status rule", "NON-EU ONLY = page blocked for Bulgaria/EU. REVIEW = seller below min %, 'max 1 per shopper', or no delivery date. PASS = OK."),
 ("Market rules", "See the 'Market Rules' sheet: which product types may be sold where, and why."),
 ("Legal reminder", "None of these listings are proven licensed Bubu & Dudu (Yier & Bubu) merchandise. This is a business risk, not legal advice."),
]
for i, (a, c) in enumerate(notes):
    A.cell(r0+i, 1, a).font = BOLD if i else Font(name=F, bold=True, size=12); A.cell(r0+i, 3, c).font = B
A.column_dimensions["A"].width = 42; A.column_dimensions["B"].width = 14; A.column_dimensions["C"].width = 120
header(A)
AS = lambda r: f"Assumptions!$B${r}"

# ================= Market Rules =================
M = wb.create_sheet("Market Rules")
M.append(["Market", "Product types", "Can we sell?", "Rule / protocol to follow", "Source"])
mr = [
 ("EU (incl. Bulgaria)", "Items whose AliExpress page is blocked for Bulgaria (mostly plush toys)", "NO",
  "Exclude these products from the EU market in Shopify (Settings > Markets > exclude product). AliExpress blocks them for the EU; toys sold in the EU must meet EU toy-safety rules (CE). ", "AliExpress product pages (2026-11-29); UK/EU toy safety enforcement on AliExpress plush toys"),
 ("EU (incl. Bulgaria)", "All other items", "YES",
  "Sell normally. Later step (business setup): check EU product-safety duties for an EU seller (GPSR) before launch.", ""),
 ("United States", "Toys for children 12 and under (plush, toy figures)", "NO – unless the supplier gives a CPSC test report",
  "The importer must issue a Children's Product Certificate (CPC) based on third-party lab tests; from 8 July 2026 certificates are e-filed with US Customs. We cannot issue one without test reports.", "cpsc.gov – Children's Product Certificate; eBay CPSC guidance"),
 ("United States", "Other items (keychains, mugs, clothing, home)", "CHECK before launch",
  "Some general products need a General Certificate of Conformity (GCC). US de minimis duty-free entry is suspended for all countries, so every parcel pays import duties – adds cost or delays.", "CBP / Federal Register June 2026; cpsc.gov"),
 ("Philippines", "Toys (plush, toy figures)", "YES – with cautionary statement",
  "RA 10620 Toy and Game Safety Labeling Act: toys sold in PH need safety labels; imported toys shipped directly to consumers are allowed if accompanying materials carry the cautionary statement. Add age/warning text on the product page and ask the supplier for an insert.", "RA 10620 and its IRR (2019)"),
 ("Philippines", "Other items", "YES", "Sell normally.", ""),
 ("Other countries", "All", "CHECK per country",
  "Use the dropshipping app (DSers/CJ) to see which countries each supplier ships to; exclude products from markets where they can't ship or are restricted.", ""),
]
for r in mr: M.append(list(r))
header(M)
for row in M.iter_rows(min_row=2):
    for c in row: c.font = B; c.alignment = Alignment(wrap_text=True, vertical="top")
for col, w in zip("ABCDE", [20, 34, 22, 90, 40]): M.column_dimensions[col].width = w

# ================= Product Tracker =================
ws = wb.create_sheet("Product Tracker", 0)
hdr = ["#","Item ID","Group","Priority","Rank in group","Category","Product title","AliExpress link",
 "Available to Bulgaria/EU?","Cost to us (EUR)","Cost basis","Search price (EUR, welcome deal)","Free shipping?",
 "Free only over €9.33?","Delivery earliest (BG)","Delivery latest (BG)","Days to deliver (max)","Arrives before Christmas?",
 "Seller positive %","Reviews (page)","Rating","Units sold","Stock left (if shown)","Max 1 per shopper?","Christmas item?",
 "Claims 'official'?","Candidate score","Status",
 "Sell in EU?","Sell in US?","Sell in Philippines?","Other countries",
 "Amazon.de benchmark (EUR, category median)","Suggested price (EUR)","Your price (EUR)","Final price (EUR)","Price vs Amazon",
 "Fixed shipping fee (EUR)","Shipping we pay (EUR)","Payment fees (EUR)","Profit before ads (EUR)","Margin before ads","Ad cost per order (EUR)",
 "Profit after ads (EUR)","Your decision","Notes"]
ws.append(hdr); header(ws)
C = {h:i+1 for i,h in enumerate(hdr)}; col = lambda h: L(C[h])
def num(x):
    try: return float(str(x).replace(",",""))
    except: return None
order = pp.sort_values(["priority","mix_group","rank_in_group"], key=lambda c: c.map({"core":0,"backup":1,"new":2}) if c.name=="priority" else c)
for i, (_, r) in enumerate(order.iterrows(), start=2):
    av = bool(r["available_BG"])
    if av:
        cost, basis = num(r["price"]), "BG product page (VAT incl.)"
    else:
        op = r["original_price_eur"]
        cost = round(op, 2) if pd.notna(op) else None
        basis = "ESTIMATE: regular (non-deal) price – verify with ship-to Philippines" if cost else "ESTIMATE: search price × ratio – verify"
    note = "" if av else "Blocked for Bulgaria/EU – sell only in non-EU markets (see Market Rules)."
    if av and (pd.isna(r["dl"]) or r["dl"] is None): note = "Delivery date not shown – check manually."
    if r["item_id"] == "ITEM-0363": note = "Very low price (€0.50) – check variant price before listing."
    vals = {
     "#": i-1, "Item ID": r["item_id"], "Group": r["mix_group"], "Priority": r["priority"], "Rank in group": int(r["rank_in_group"]),
     "Category": r["category"], "Product title": r["title"], "AliExpress link": "Open",
     "Available to Bulgaria/EU?": "Yes" if av else "No", "Cost to us (EUR)": cost, "Cost basis": basis,
     "Search price (EUR, welcome deal)": r["price_eur"],
     "Free shipping?": ("Yes" if r["free"]=="true" else "No") if av else None,
     "Free only over €9.33?": ("Yes" if r["thr"] else "No") if av else "Yes",
     "Delivery earliest (BG)": r["de"] if av and pd.notna(r["de"]) else None,
     "Delivery latest (BG)": r["dl"] if av and pd.notna(r["dl"]) else None,
     "Seller positive %": num(r["fb"]) if av else None, "Reviews (page)": num(r["rev"]) if av else None,
     "Rating": r["rating"] if pd.notna(r["rating"]) else None, "Units sold": int(r["units_sold"]),
     "Stock left (if shown)": num(r["left"]) if av else None,
     "Max 1 per shopper?": ("Yes" if r["maxpp"]=="true" else "No") if av else None,
     "Christmas item?": "Yes" if r["is_christmas"] else "No", "Claims 'official'?": "Yes" if r["claims_official"] else "No",
     "Candidate score": r["candidate_score"],
     "Amazon.de benchmark (EUR, category median)": bench.get(r["category"]),
     "Fixed shipping fee (EUR)": num(r["shipcost"]) if av and str(r["shipcost"]).strip() not in ("","nan") else None,
     "Notes": note}
    for h, v in vals.items(): ws.cell(i, C[h], v)
    if vals["Cost to us (EUR)"] is None:
        ws.cell(i, C["Cost to us (EUR)"]).value = f"=ROUND({col('Search price (EUR, welcome deal)')}{i}*{AS(16)},2)"
    ws.cell(i, C["AliExpress link"]).hyperlink = r["product_url"]
    I, J, F_, Mx, O, P = (f"{col(h)}{i}" for h in ["Available to Bulgaria/EU?","Cost to us (EUR)","Category","Max 1 per shopper?","Delivery latest (BG)","Seller positive %"])
    ws.cell(i, C["Days to deliver (max)"]).value = f'=IF({O}="","",{O}-{AS(3)})'
    ws.cell(i, C["Arrives before Christmas?"]).value = f'=IF({O}="","Unknown",IF({O}<={AS(4)},"Yes","No"))'
    ws.cell(i, C["Status"]).value = f'=IF({I}="No","NON-EU ONLY",IF(OR({P}<{AS(5)},{Mx}="Yes",{O}=""),"REVIEW","PASS"))'
    toy = f'OR({F_}="plush",{F_}="figure_ornament")'
    ws.cell(i, C["Sell in EU?"]).value = f'=IF({I}="No","No – blocked for EU","Yes")'
    ws.cell(i, C["Sell in US?"]).value = f'=IF({toy},"No – needs CPC test report","Check: CPSC cert + import duties")'
    ws.cell(i, C["Sell in Philippines?"]).value = f'=IF({toy},"Yes – add toy safety warning","Yes")'
    ws.cell(i, C["Other countries"]).value = "Check in dropshipping app"
    sug, yp, fin = (f"{col(h)}{i}" for h in ["Suggested price (EUR)","Your price (EUR)","Final price (EUR)"])
    fxs = f"{col('Fixed shipping fee (EUR)')}{i}"
    base = f"({J}+IF({fxs}<>\"\",{fxs},0))"
    ws.cell(i, C["Suggested price (EUR)"]).value = (f'=IF({J}="","",ROUNDUP({base}*IF({base}<{AS(12)},{AS(11)},IF({base}<{AS(14)},{AS(13)},{AS(15)})),0)-0.01)')
    ws.cell(i, C["Final price (EUR)"]).value = f'=IF({yp}<>"",{yp},{sug})'
    bm = f"{col('Amazon.de benchmark (EUR, category median)')}{i}"
    ws.cell(i, C["Price vs Amazon"]).value = f'=IF(OR({bm}="",{fin}=""),"No benchmark",IF({fin}<={bm},"At or below Amazon","Above Amazon"))'
    thr = f"{col('Free only over €9.33?')}{i}"
    fx = f"{col('Fixed shipping fee (EUR)')}{i}"
    ws.cell(i, C["Shipping we pay (EUR)"]).value = f'=IF({J}="","",IF({fx}<>"",{fx},IF(AND({thr}="Yes",{J}<{AS(6)}),{AS(7)},0)))'
    ws.cell(i, C["Payment fees (EUR)"]).value = f'=IF({fin}="","",ROUND({fin}*{AS(8)}+{AS(9)},2))'
    sh, fee, pb = (f"{col(h)}{i}" for h in ["Shipping we pay (EUR)","Payment fees (EUR)","Profit before ads (EUR)"])
    ws.cell(i, C["Profit before ads (EUR)"]).value = f'=IF({fin}="","",{fin}-{J}-{sh}-{fee})'
    ws.cell(i, C["Margin before ads"]).value = f'=IF(OR({pb}="",{fin}=0),"",{pb}/{fin})'
    ws.cell(i, C["Ad cost per order (EUR)"]).value = f"={AS(10)}"
    ws.cell(i, C["Profit after ads (EUR)"]).value = f'=IF({pb}="","",{pb}-{col("Ad cost per order (EUR)")}{i})'
    for h in ["Your price (EUR)","Your decision"]: ws.cell(i, C[h]).fill = Y
last = ws.max_row
money = ["Fixed shipping fee (EUR)","Cost to us (EUR)","Search price (EUR, welcome deal)","Amazon.de benchmark (EUR, category median)","Suggested price (EUR)","Your price (EUR)","Final price (EUR)","Shipping we pay (EUR)","Payment fees (EUR)","Ad cost per order (EUR)"]
fmts = {h:"€#,##0.00" for h in money}
fmts.update({"Profit before ads (EUR)":"€#,##0.00;[Red]-€#,##0.00","Profit after ads (EUR)":"€#,##0.00;[Red]-€#,##0.00",
             "Margin before ads":"0.0%","Delivery earliest (BG)":"dd mmm yyyy","Delivery latest (BG)":"dd mmm yyyy",
             "Days to deliver (max)":"0","Seller positive %":'0.0"%"',"Reviews (page)":"#,##0","Units sold":"#,##0","Rating":"0.0","Candidate score":"0.0"})
for rr in range(2, last+1):
    for h, cidx in C.items():
        c = ws.cell(rr, cidx); c.font = B; c.border = Border(bottom=thin)
        if h in fmts: c.number_format = fmts[h]
    ws.cell(rr, C["AliExpress link"]).font = Font(name=F, color="0563C1", underline="single")
widths = {"#":5,"Item ID":19,"Group":12,"Priority":9,"Rank in group":7,"Category":15,"Product title":50,"AliExpress link":8,
 "Cost basis":24,"Notes":45,"Sell in US?":22,"Sell in Philippines?":20,"Sell in EU?":16,"Other countries":16,"Price vs Amazon":16,"Status":12,"Your decision":14}
for h, cidx in C.items(): ws.column_dimensions[L(cidx)].width = widths.get(h, 11)
ws.freeze_panes = "H2"
t = Table(displayName="ProductTracker", ref=f"A1:{L(len(hdr))}{last}"); t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
ws.add_table(t)
g = PatternFill("solid", fgColor="C6EFCE"); a = PatternFill("solid", fgColor="FFEB9C"); rd = PatternFill("solid", fgColor="FFC7CE"); bl = PatternFill("solid", fgColor="DDEBF7")
st = f"{col('Status')}2:{col('Status')}{last}"
ws.conditional_formatting.add(st, CellIsRule(operator="equal", formula=['"PASS"'], fill=g))
ws.conditional_formatting.add(st, CellIsRule(operator="equal", formula=['"REVIEW"'], fill=a))
ws.conditional_formatting.add(st, CellIsRule(operator="equal", formula=['"NON-EU ONLY"'], fill=bl))
pa = f"{col('Profit after ads (EUR)')}2:{col('Profit after ads (EUR)')}{last}"
ws.conditional_formatting.add(pa, CellIsRule(operator="lessThan", formula=["0"], fill=rd))
ws.conditional_formatting.add(pa, CellIsRule(operator="greaterThanOrEqual", formula=["0"], fill=g))
for h, txt in {"Cost to us (EUR)":"Product page price with ship-to Bulgaria, EUR, VAT incl. (2026-11-29). For NON-EU ONLY items this is an ESTIMATE – see Cost basis.",
               "Search price (EUR, welcome deal)":"From search results: mostly first-order welcome-deal prices. NOT what we pay.",
               "Suggested price (EUR)":"(Cost + any fixed shipping fee) × markup tier (Assumptions), rounded up to .99.",
               "Your price (EUR)":"YOUR INPUT: type a price to override the suggestion.",
               "Ad cost per order (EUR)":"ESTIMATE from Assumptions B10.",
               "Your decision":"YOUR INPUT: Keep / Drop / Maybe"}.items():
    ws.cell(1, C[h]).comment = Comment(txt, "Claude")

# ================= Summary =================
S = wb.create_sheet("Summary", 1)
S.append(["Group","Store target","Candidates","PASS","REVIEW","NON-EU ONLY","Sellable (PASS+REVIEW+NON-EU)","Avg cost (EUR)","Avg final price (EUR)","Avg profit before ads (EUR)","Avg profit after ads (EUR)","Products profitable after ads"])
header(S)
T = "'Product Tracker'!"; rg = lambda h: f"{T}${col(h)}$2:${col(h)}${last}"
targets = {"plush":19,"keychain":14,"figure_ornament":6,"mug_cup":5,"clothing":6,"home_other":5}
for j, (gname, tg) in enumerate(targets.items(), start=2):
    S.append([gname, tg,
      f'=COUNTIFS({rg("Group")},A{j})',
      f'=COUNTIFS({rg("Group")},A{j},{rg("Status")},"PASS")',
      f'=COUNTIFS({rg("Group")},A{j},{rg("Status")},"REVIEW")',
      f'=COUNTIFS({rg("Group")},A{j},{rg("Status")},"NON-EU ONLY")',
      f"=D{j}+E{j}+F{j}",
      f'=IFERROR(AVERAGEIFS({rg("Cost to us (EUR)")},{rg("Group")},A{j}),"")',
      f'=IFERROR(AVERAGEIFS({rg("Final price (EUR)")},{rg("Group")},A{j}),"")',
      f'=IFERROR(AVERAGEIFS({rg("Profit before ads (EUR)")},{rg("Group")},A{j}),"")',
      f'=IFERROR(AVERAGEIFS({rg("Profit after ads (EUR)")},{rg("Group")},A{j}),"")',
      f'=COUNTIFS({rg("Group")},A{j},{rg("Profit after ads (EUR)")},">0")'])
tot = S.max_row + 1
S.append(["TOTAL"] + [f"=SUM({L(c)}2:{L(c)}{tot-1})" for c in range(2, 8)] +
         [f'=IFERROR(AVERAGE({rg("Cost to us (EUR)")}),"")', f'=IFERROR(AVERAGE({rg("Final price (EUR)")}),"")',
          f'=IFERROR(AVERAGE({rg("Profit before ads (EUR)")}),"")', f'=IFERROR(AVERAGE({rg("Profit after ads (EUR)")}),"")',
          f"=SUM(L2:L{tot-1})"])
for c in S[tot]: c.font = BOLD
S.append([]); S.append(["Break-even & checks", "Value"]); k = S.max_row
for c in S[k]: c.font = BOLD
S.append(["Orders per month to cover the Shopify plan (at avg profit after ads)", f'=IFERROR(ROUNDUP({AS(17)}/K{tot},0),"")'])
S.append(["Products arriving before Christmas (Yes)", f'=COUNTIF({rg("Arrives before Christmas?")},"Yes")'])
S.append(["Products priced above Amazon.de benchmark", f'=COUNTIF({rg("Price vs Amazon")},"Above Amazon")'])
S.append(["Products that need a toy warning for the Philippines", f'=COUNTIF({rg("Sell in Philippines?")},"Yes – add toy safety warning")'])
for r in range(2, S.max_row+1):
    for c in S[r]:
        if not c.font.bold: c.font = B
    for cc in "HIJK": S[f"{cc}{r}"].number_format = "€#,##0.00;[Red]-€#,##0.00"
for cc, w in zip("ABCDEFGHIJKL", [62,10,11,8,9,11,16,11,13,15,15,15]): S.column_dimensions[cc].width = w

# ================= data sheets =================
def data_sheet(name, df):
    s = wb.create_sheet(name); s.append(list(df.columns)); header(s)
    for row in df.itertuples(index=False):
        s.append([None if (isinstance(v, float) and pd.isna(v)) else v for v in row])
    for row in s.iter_rows(min_row=2):
        for c in row: c.font = B
    for i2, cname in enumerate(df.columns, 1): s.column_dimensions[L(i2)].width = 60 if cname == "title" else 14
    s.freeze_panes = "B2"; s.auto_filter.ref = s.dimensions
data_sheet("AliExpress all (clean)", ali); data_sheet("Amazon.de competitors", amz)
wb.move_sheet("Assumptions", offset=-(len(wb.sheetnames)-3))
wb.save("BubuDudu_Product_Research.xlsx"); print("rows", last-1, "bench", bench)
