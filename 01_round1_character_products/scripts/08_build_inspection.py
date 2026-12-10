"""Final inspection (30 Nov 2026): product-by-product check + supplier summary."""
import re, collections
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import CellIsRule
FN = "BubuDudu_Product_Research.xlsx"; PHP = 70.0
rows = [l.rstrip("\n").split("|") for l in open("final_inspection_raw.txt", encoding="utf-8") if l.strip()]
v = load_workbook(FN, data_only=True)
tr = v["Product Tracker"]; th = [c.value for c in tr[1]]; T = {r[th.index("Item ID")]: r for r in tr.iter_rows(min_row=2, values_only=True)}
cat = {r[0]: r for r in v["Final List (draft)"].iter_rows(min_row=2, max_col=4, values_only=True) if r[0]}
RED = ["damaged", "crushed", "poor packaging", "poor quality", "poor attachment", "mismatched", "smaller than expected",
       "thin magnet", "faded", "no packaging", "visible glue", "inaccurate", "incomplete delivery", "undelivered",
       "runs small", "small sizing", "fragile", "poor durability", "misleading", "poor print", "damaged box", "small size", "very tiny"]
def tags(s):
    return [(m.group(1).strip(), int(m.group(2))) for m in re.finditer(r"\)?([a-zA-Z][a-zA-Z \-']+?) \((\d+)\)", s)]
recs = []
FIX_TAGS = ["damaged", "crushed", "poor packaging", "no packaging", "damaged box", "runs small", "small sizing"]
for p in rows:
    mk, iid, live, price, ship, deliv, store, stype, fb, fol, nrev, left, maxpp, choice, tg = (p + [""] * 15)[:15]
    t = T.get(iid); title = t[th.index("Product title")] if t else ""
    fix, watch, info, actions = [], [], [], []
    if live != "true":
        fix.append("Listing removed (404)")
    else:
        tl = tags(tg)
        red = [(a, n) for a, n in tl if any(k in a.lower() for k in RED)]
        for a, n in red:
            (fix if any(k in a.lower() for k in FIX_TAGS) else watch).append(f"reviews: '{a}' ({n})")
        if any("small" in a.lower() for a, _ in red) and t and t[th.index("Category")] in ("tshirt", "hoodie_sweatshirt"):
            actions.append("size chart note: 'runs small – order one size up'")
        if any(k in a.lower() for a, _ in red for k in ("crushed", "packaging", "damaged")):
            actions.append("ask supplier for extra packaging protection (DSers order note)")
        try:
            if float(fb) < 91: watch.append(f"seller only {fb}% positive")
        except: pass
        try:
            if not nrev or int(nrev.replace(",", "")) < 10: watch.append(f"few reviews ({nrev or 0})")
        except: pass
        try:
            if int(fol.replace(",", "")) < 50: info.append(f"small store ({fol} followers)")
        except: pass
        if maxpp == "true": info.append("current price is a limited promo (max per shopper)")
        if ship in ("CANNOT SHIP", "NO SHIPPING SHOWN"):
            fix.append(f"Philippines: {ship.lower()}"); actions.append("set EU-only in Shopify Markets")
        try:
            if mk == "PH" and float(ship.replace(",", "")) > 1000:
                fix.append(f"Philippines shipping PHP {float(ship.replace(',', '')):,.0f} (≈€{float(ship.replace(',', ''))/PHP:.0f})")
                actions.append("don't sell to the Philippines; check other countries in DSers")
        except: pass
        if "Jan" in deliv:
            fix.append(f"arrives after Christmas ({deliv})"); actions.append("show 'ships after Christmas' on the product page")
    if live != "true": action = "REMOVE"
    elif fix: action = "FIX BEFORE LISTING"
    elif watch: action = "WATCH"
    else: action = "KEEP"
    pe = float(price.replace(",", "")) / (PHP if mk == "PH" else 1) if price else None
    se = (float(ship.replace(",", "")) / (PHP if mk == "PH" else 1)) if re.fullmatch(r"[\d.,]+", ship or "") else None
    flags = "; ".join(["MUST FIX: " + x for x in fix] + ["WATCH: " + x for x in watch] + ["info: " + x for x in info])
    recs.append([iid, cat.get(iid, ("", "", ""))[2] if cat.get(iid) else "", "Bulgaria (EU)" if mk == "BG" else "Philippines", live == "true",
                 round(pe, 2) if pe else None, se if se is not None else ("free" if ship.startswith("free") else ship),
                 deliv, store, fb and float(fb), fol, nrev and int(nrev.replace(",", "")), action, flags, "; ".join(actions), title])
# merge the extra Philippines check of EU items into their Bulgaria row (one row per product)
by = {}
for r in recs:
    if r[0] in by and r[2] == "Philippines":
        base = by[r[0]]
        extra = [f for f in r[12].split("; ") if "Philippines" in f] or ["info: Philippines ships OK"]
        base[12] = "; ".join([x for x in [base[12]] + extra if x])
        base[13] = "; ".join([x for x in [base[13]] + [a for a in r[13].split("; ") if a] if x])
        if any(f.startswith("MUST FIX") for f in extra) and base[11] in ("KEEP", "WATCH"): base[11] = "FIX BEFORE LISTING"
        base[2] = "Bulgaria + Philippines"
    else:
        by[r[0]] = r
recs = list(by.values())
BK3 = {"ITEM-0209", "ITEM-0011", "ITEM-0130"}  # Mia 30 Nov: moved to backup
for r in recs:
    if r[0] in BK3:
        r[11] = "MOVED TO BACKUP"; r[13] = "Decided by Mia 30 Nov: backup until the DSers worldwide check finds a market with affordable shipping"
wb = load_workbook(FN)
for n in ("Final Inspection", "Suppliers"):
    if n in wb.sheetnames: del wb[n]
ws = wb.create_sheet("Final Inspection", 1)
F = "Arial"; B = Font(name=F)
ws["A1"] = "Final inspection of the catalog – product pages re-checked on 30 Nov 2026 (EU items with ship-to Bulgaria, non-EU items with ship-to Philippines)"; ws["A1"].font = Font(name=F, bold=True, size=12)
hdr = ["Item ID", "Collection role", "Checked for", "Listing live?", "Price now (EUR)", "Shipping (EUR)", "Delivery window", "Store",
       "Store positive %", "Store followers", "Reviews", "Recommended action", "Flags found", "Fix / next action", "AliExpress title"]
ws.append([]); ws.append(hdr)
for c in ws[3]:
    c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="4A3B32"); c.alignment = Alignment(wrap_text=True, vertical="center")
order = {"REMOVE": 0, "MOVED TO BACKUP": 1, "FIX BEFORE LISTING": 2, "WATCH": 3, "KEEP": 4}
for r in sorted(recs, key=lambda r: (order[r[11]], r[1])): ws.append(r)
last = ws.max_row
thin = Side(style="thin", color="D9D9D9")
for rr in range(4, last + 1):
    for c in range(1, len(hdr) + 1):
        cell = ws.cell(rr, c); cell.font = B; cell.border = Border(bottom=thin); cell.alignment = Alignment(vertical="top", wrap_text=c in (13, 14, 15))
    ws.cell(rr, 5).number_format = "€#,##0.00"; ws.cell(rr, 9).number_format = '0.0"%"'
    if isinstance(ws.cell(rr, 6).value, float): ws.cell(rr, 6).number_format = "€#,##0.00"
for c, w in zip(range(1, 16), [19, 12, 13, 8, 10, 10, 18, 26, 9, 9, 8, 15, 55, 40, 50]): ws.column_dimensions[L(c)].width = w
ws.freeze_panes = "B4"
t = Table(displayName="FinalInspection", ref=f"A3:{L(len(hdr))}{last}"); t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t)
for k, col in {"REMOVE": "FFC7CE", "MOVED TO BACKUP": "D9D9D9", "FIX BEFORE LISTING": "F8CBAD", "WATCH": "FFEB9C", "KEEP": "C6EFCE"}.items():
    ws.conditional_formatting.add(f"L4:L{last}", CellIsRule(operator="equal", formula=[f'"{k}"'], fill=PatternFill("solid", fgColor=col)))
# ---- Suppliers sheet
S = wb.create_sheet("Suppliers", 2)
S["A1"] = "Suppliers (AliExpress stores) used by the catalog – all are resellers ('Trader'), none is a factory"; S["A1"].font = Font(name=F, bold=True, size=12)
sh = ["Store", "Products in catalog", "Store positive %", "Followers", "Risk level", "Why", "Item IDs"]
S.append([]); S.append(sh)
for c in S[3]:
    c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="4A3B32"); c.alignment = Alignment(wrap_text=True)
g = collections.defaultdict(list)
for r in recs:
    if r[3] and r[11] != "MOVED TO BACKUP": g[r[7].replace(" Store Store", " Store")].append(r)
srows = []
for st, items in g.items():
    fbv = items[0][8]; fol = items[0][9]
    try: foln = int(str(fol).replace(",", ""))
    except: foln = None
    why = []
    if fbv and fbv < 91: why.append(f"positive feedback only {fbv}%")
    if foln is not None and foln < 50: why.append(f"very small store ({foln} followers)")
    if len(items) >= 5: why.append(f"{len(items)} products depend on this one store")
    risk = "HIGH" if (fbv and fbv < 91 and len(items) >= 3) else ("MEDIUM" if why else "LOW")
    if risk == "HIGH": why.append("DECISION (Mia, 30 Nov): keep and watch – replace if complaints or feedback drop below 90%")
    srows.append([st, len(items), fbv, fol, risk, "; ".join(why) or "OK", ", ".join(r[0] for r in items)])
for r in sorted(srows, key=lambda r: ({"HIGH": 0, "MEDIUM": 1, "LOW": 2}[r[4]], -r[1])): S.append(r)
for rr in range(4, S.max_row + 1):
    for c in range(1, 8):
        cell = S.cell(rr, c); cell.font = B; cell.alignment = Alignment(vertical="top", wrap_text=c in (6, 7))
    S.cell(rr, 3).number_format = '0.0"%"'
for col, w in zip("ABCDEFG", [32, 10, 10, 10, 10, 45, 60]): S.column_dimensions[col].width = w
for k, col in {"HIGH": "FFC7CE", "MEDIUM": "FFEB9C", "LOW": "C6EFCE"}.items():
    S.conditional_formatting.add(f"E4:E{S.max_row}", CellIsRule(operator="equal", formula=[f'"{k}"'], fill=PatternFill("solid", fgColor=col)))
wb.save(FN)
cnt = collections.Counter(r[11] for r in recs); print(cnt, "stores", len(srows), collections.Counter(r[4] for r in srows))
for r in sorted(srows, key=lambda r: -r[1])[:6]: print(r[:6])
