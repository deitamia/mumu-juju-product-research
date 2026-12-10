"""STEP 6: draft final product list. Rules are written out per product so every decision is explainable."""
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import CellIsRule
import collections

FN = "BubuDudu_Product_Research.xlsx"
vals = load_workbook(FN, data_only=True)["Product Tracker"]
h = [c.value for c in vals[1]]; ix = {k: n for n, k in enumerate(h)}
rows = {r[ix["Item ID"]]: r for r in vals.iter_rows(min_row=2, values_only=True)}

INC, ADD, NEU, BAK, EXC = "INCLUDE", "INCLUDE – add-on/bundle only", "INCLUDE – non-EU markets only", "BACKUP", "EXCLUDE"
D = {}  # item -> (decision, role, reason)
# 1) weak sellers (< 88% positive feedback)
for i in ["ITEM-0198", "ITEM-0233", "ITEM-0255", "ITEM-0009"]:
    D[i] = (EXC, "", f"Weak seller ({rows[i][ix['Seller positive %']]}% positive) – risk of bad orders")
# 2) 'max 1 per shopper' – cannot reorder for many customers
for i in ["ITEM-0126", "ITEM-0013"]:
    D[i] = (EXC, "", "Limited to 1 per shopper at this price – we couldn't fulfil repeat orders")
# 3) duplicate designs (same product, different listing) – keep the stronger listing
dups = {"ITEM-0064": "same 'Going to Sleep' couple tee as #ITEM-0187 (kept: more sold)",
        "ITEM-0253": "same plush design as ITEM-0142 (kept: 2,000+ sold)",
        "ITEM-0190": "same plush design as ITEM-0142 but costs €4.40 more",
        "ITEM-0015": "same V3 blind box as ITEM-0246; also slow (arrives Jan 7)"}
for i, why in dups.items(): D[i] = (EXC, "", "Duplicate design – " + why)
# 4) possible duplicates: need a photo comparison -> backup
# photo check done 2026-11-30 (product pages, ship-to Bulgaria)
D["ITEM-0121"] = (EXC, "", "Photo check: same seller (Seller 26) and same acrylic keychain line as ITEM-0205 – add its designs as extra variants of that product instead")
D["ITEM-0208"] = (EXC, "", "Photo check: delivery to Bulgaria not until Jan 30 and €0.44 shipping – too slow")
D["ITEM-0247"] = (EXC, "", "Photo check: identical photos to ITEM-0239 but €4.14 more expensive – duplicate")
D["ITEM-0295"] = (EXC, "", "Photo check: same stainless cup model as ITEM-0249 (same 'BYE' variant codes) – duplicate")
# ITEM-0166 and ITEM-0345: photo check showed different sellers and different artwork -> fall through to normal rules
# re-check of non-Choice pages (2026-11-30)
D["ITEM-0363"] = (EXC, "", "Re-check: charges €0.49 shipping and arrives Jan 30 – too slow for a €1.99 item")
D["ITEM-0074"] = (EXC, "", "Final inspection 30 Nov: listing removed – page not found (404) for both Bulgaria and the Philippines")
# option-2 search results (2026-11-30, ship-to Bulgaria)
D["ITEM-0012"] = (BAK, "Clothing", "Same 'He's my Dudu / She's my Bubu' hoodie as ITEM-0170 – backup SUPPLIER: €17.43 incl. €6.64 shipping vs €21.69, but slower (Dec 12–28)")
D["ITEM-0333"] = (EXC, "", "Shipping €13.62 on a €3.63 mug, arrives Dec 25 – Jan 14 – not viable")
D["ITEM-0037"] = (EXC, "", "Shipping €13.62 makes it cost €24.21 – too expensive vs similar hoodies")
# 5) off-topic / mixed characters
D["ITEM-0317"] = (EXC, "", "Product page shows Peach & Goma cats – a different character brand")
D["ITEM-0250"] = (BAK, "Mug/cup", "Mixes Bubu & Dudu with Peach & Goma (another brand); low sales (29)")
# 6) slow delivery (after New Year) -> backup for later
D["ITEM-0206"] = (BAK, "Mug/cup", "Slow: arrives Dec 26 – Jan 11 (misses Christmas); low sales (22)")
D["ITEM-0167"] = (BAK, "Plush", "Very slow: arrives Dec 26 – Feb 6; low sales (50)")
D["ITEM-0296"] = (BAK, "Plush", "Non-EU only, €122 price, only 24 sold")
# Mia's decision 30 Nov: large non-EU plush with no confirmed market -> backup until the DSers worldwide shipping check
for i in ["ITEM-0209", "ITEM-0011", "ITEM-0130"]:
    D[i] = (BAK, "Plush", "Final inspection 30 Nov: EU blocked, Philippines shipping PHP 1,778–3,657 (≈€25–52), US excludes toys (CPC) – no confirmed market yet. Backup until the DSers worldwide shipping check (decided by Mia, 30 Nov)")

for i, r in rows.items():
    if i in D: continue
    pa = r[ix["Profit after ads (EUR)"]]; cat = r[ix["Category"]]; status = r[ix["Status"]]
    role = {"plush": "Plush", "keychain": "Keychain", "figure_ornament": "Figure", "mug_cup": "Mug/cup",
            "tshirt": "Clothing", "hoodie_sweatshirt": "Clothing", "pajamas": "Clothing"}.get(cat, "Home/other")
    if status == "NON-EU ONLY":
        D[i] = (NEU, role, "Blocked for EU; sell in non-EU markets. Cost is an ESTIMATE – verify. Toys: no US (needs CPC); PH needs toy warning." if cat in ("plush","figure_ornament")
                else "Blocked for EU; sell in non-EU markets. Cost is an ESTIMATE – verify.")
    elif isinstance(pa, (int, float)) and pa < 2:
        D[i] = (ADD, role, f"Profit after ads only €{pa:.2f} – sell in bundles or as an add-on (helps orders reach the €9.33 free-shipping level)")
    else:
        why = "Strong seller and profitable"
        if status == "REVIEW": why = "Profitable; REVIEW because the delivery date isn't shown – verify before listing"
        if r[ix["Final price (EUR)"]] and r[ix["Final price (EUR)"]] > 60: why += "; premium price – test demand"
        D[i] = (INC, role, why)
assert len(D) == len(rows) == 91

wb = load_workbook(FN)
if "Final List (draft)" in wb.sheetnames: del wb["Final List (draft)"]
ws = wb.create_sheet("Final List (draft)", 1)
F = "Arial"; B = Font(name=F); BOLD = Font(name=F, bold=True)
hdr = ["Item ID", "Suggested decision", "Role", "Why", "Product title", "Category", "Sell in EU?", "Price (EUR)",
       "Cost (EUR)", "Profit after ads (EUR)", "Units sold", "Rating", "Arrives before Christmas?", "Your final decision"]
ws.append(hdr)
for c in ws[1]:
    c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="4A3B32")
    c.alignment = Alignment(wrap_text=True, vertical="center")
ws.row_dimensions[1].height = 40
rank = {INC: 0, ADD: 1, NEU: 2, BAK: 3, EXC: 4}
order = sorted(D, key=lambda i: (rank[D[i][0]], D[i][1], -(rows[i][ix["Units sold"]] or 0)))
T = "'Product Tracker'!"; last_t = vals.max_row
def lk(colname, r):
    c = L(ix[colname] + 1)
    return f'=IFERROR(INDEX({T}${c}$2:${c}${last_t},MATCH($A{r},{T}$B$2:$B${last_t},0)),"")'
for n, i in enumerate(order, start=2):
    dec, role, why = D[i]
    ws.append([i, dec, role, why])
    for col_i, name in enumerate(["Product title", "Category", "Sell in EU?", "Final price (EUR)", "Cost to us (EUR)",
                                  "Profit after ads (EUR)", "Units sold", "Rating", "Arrives before Christmas?"], start=5):
        ws.cell(n, col_i).value = lk(name, n)
    ws.cell(n, 14).fill = PatternFill("solid", fgColor="FFFF00")
last = ws.max_row
thin = Side(style="thin", color="D9D9D9")
for r in range(2, last + 1):
    for c in range(1, len(hdr) + 1):
        cell = ws.cell(r, c); cell.font = B; cell.border = Border(bottom=thin); cell.alignment = Alignment(vertical="top", wrap_text=(c in (4, 5)))
    for c in (8, 9): ws.cell(r, c).number_format = "€#,##0.00"
    ws.cell(r, 10).number_format = "€#,##0.00;[Red]-€#,##0.00"; ws.cell(r, 11).number_format = "#,##0"; ws.cell(r, 12).number_format = "0.0"
for c, w in zip(range(1, 15), [19, 26, 11, 60, 50, 15, 16, 10, 10, 12, 9, 7, 12, 16]): ws.column_dimensions[L(c)].width = w
ws.freeze_panes = "C2"
t = Table(displayName="FinalList", ref=f"A1:{L(len(hdr))}{last}"); t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t)
fills = {INC: "C6EFCE", ADD: "E2EFDA", NEU: "DDEBF7", BAK: "FFEB9C", EXC: "FFC7CE"}
for k, f in fills.items():
    ws.conditional_formatting.add(f"B2:B{last}", CellIsRule(operator="equal", formula=[f'"{k}"'], fill=PatternFill("solid", fgColor=f)))

# summary block to the right
sc = 16
ws.cell(1, sc, "Count by role & decision").font = BOLD
roles = ["Plush", "Keychain", "Figure", "Mug/cup", "Clothing", "Home/other"]
target = {"Plush": 19, "Keychain": 14, "Figure": 6, "Mug/cup": 5, "Clothing": 6, "Home/other": 5}
heads = ["Role", "Target", INC, ADD, "EU store total", NEU, "Worldwide total", BAK]
for j, hh in enumerate(heads): 
    c = ws.cell(2, sc + j, hh); c.font = BOLD; c.alignment = Alignment(wrap_text=True)
for k, role in enumerate(roles, start=3):
    ws.cell(k, sc, role); ws.cell(k, sc + 1, target[role])
    for j, dec in [(2, INC), (3, ADD), (5, NEU), (7, BAK)]:
        ws.cell(k, sc + j, f'=COUNTIFS($C$2:$C${last},{L(sc)}{k},$B$2:$B${last},"{dec}")')
    ws.cell(k, sc + 4, f"={L(sc+2)}{k}+{L(sc+3)}{k}")
    ws.cell(k, sc + 6, f"={L(sc+4)}{k}+{L(sc+5)}{k}")
tk = 3 + len(roles)
ws.cell(tk, sc, "TOTAL").font = BOLD
for j in range(1, 8):
    ws.cell(tk, sc + j, f"=SUM({L(sc+j)}3:{L(sc+j)}{tk-1})").font = BOLD
ws.cell(tk + 1, sc, "Excluded"); ws.cell(tk + 1, sc + 1, f'=COUNTIF($B$2:$B${last},"{EXC}")')
for j, w in enumerate([12, 8, 10, 14, 10, 14, 11, 9]): ws.column_dimensions[L(sc + j)].width = w
ws.row_dimensions[2].height = 45
wb.save(FN)
print(collections.Counter(d[0] for d in D.values()))
