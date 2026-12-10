"""
Sweet Pair research round 2 - STEP 7: final list, import file and QA.

Run from the folder 11_research_round2:   python scripts/r2_final_list.py
Input : 06_pricing/pricing_all_candidates.csv, 03_ip_filter_log.csv
Output: SweetPair_Round2_Final_List.csv      the products to sell, with all numbers
        SweetPair_Round2_Dropped.csv         every checked candidate that was dropped, and why
        sweetpair_round2_import.csv          one row per product for the website import
(CSV only: Mia chose not to install the Excel library, so there is no .xlsx with formulas.)
"""
import csv
import re
import sys

STORE_CATEGORY = {
    "Couple plush": "Plush",
    "Keychains & charms": "Keychains & Charms",
    "Mugs & cups": "Mugs & Cups",
    "Matching couple clothing": "Couple Clothing",
    "Couple jewelry": "Couple Jewelry",
    "Cozy home & gifts": "Home & Gifts",
    "Valentine gift sets": "Valentine's Gifts",
}

# Our own titles and short descriptions (written by the analyst from the product photo and type;
# never the supplier title). check_no -> (store_title, short_description)
TEXT = {
    # check_no: (store_title, short_description)
    # The 50 shop titles and descriptions are left out of this public copy,
    # so that no shop product can be matched to its supplier cost.
}

# Same blocked list as the title-level IP filter (step 3), run again on OUR texts.
src = open("scripts/r2_filter_shortlist.py", encoding="utf-8").read().split("raw_by_id = {}")[0]
ns = {}
exec(src, ns)
IP_RE = ns["IP_RE"]


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


allc = read_csv("06_pricing/pricing_all_candidates.csv")
keep = [r for r in allc if r["decision"] == "KEEP"]
problems = []

final, imp = [], []
for i, r in enumerate(keep, 1):
    n = int(r["check_no"])
    if n not in TEXT:
        problems.append("No title written for check_no %d" % n)
        continue
    title, desc = TEXT[n]
    sku = "SP2-%03d" % i
    toy = "Yes" if r["category"] == "Couple plush" else "No"
    final.append(dict(r, sku=sku, store_category=STORE_CATEGORY[r["category"]], store_title=title, short_description=desc,
                      toy_warning_needed=toy,
                      sell_eu="Yes (delivery to Bulgaria checked 2 Dec 2026; other EU countries assumed)",
                      sell_us="No - toy needs a CPC test report" if toy == "Yes" else "Not checked in round 2",
                      sell_ph="Not checked in round 2"))
    imp.append({
        "sku": sku, "category": STORE_CATEGORY[r["category"]], "store_title": title,
        "regular_price_eur": r["regular_price_eur"], "supplier_cost_eur": r["supplier_cost_eur"], "shipping_eur": r["shipping_eur"],
        "profit_after_ads_eur": r["profit_after_ads_eur"], "aliexpress_item_id": r["item_id"], "aliexpress_url": r["aliexpress_url"],
        "sell_eu": "Yes", "sell_us": "No" if toy == "Yes" else "Check", "sell_ph": "Check",
        "toy_warning_needed": toy, "compliance_flags": r["compliance_flags"], "arrives_by_valentines": r["arrives_by_valentines"],
        "short_description": desc,
    })

# ---------------------------------------------------------------- QA
for x in imp:
    for field in ("store_title", "short_description"):
        for reason, rx in IP_RE:
            m = rx.search(x[field])
            if m:
                problems.append("%s %s contains blocked text '%s' (%s)" % (x["sku"], field, m.group(0), reason))
titles = [x["store_title"] for x in imp]
ids = [x["aliexpress_item_id"] for x in imp]
if len(set(titles)) != len(titles):
    problems.append("Duplicate store titles")
if len(set(ids)) != len(ids):
    problems.append("Duplicate AliExpress item IDs")
for x in imp:
    if not re.match(r"^https://www\.aliexpress\.com/item/\d+\.html$", x["aliexpress_url"]):
        problems.append("%s has a malformed URL" % x["sku"])
    if float(x["profit_after_ads_eur"]) < 2.5:
        problems.append("%s profit below 2.50" % x["sku"])

fcols = ["sku", "store_category", "store_title", "short_description", "regular_price_eur", "price_note", "supplier_cost_eur", "shipping_eur",
         "shipping_basis", "payment_fees_eur", "profit_before_ads_eur", "profit_after_ads_eur", "markup", "amazon_de_median_eur",
         "amazon_de_p75_eur", "vs_amazon", "delivery_window_seen", "delivery_days_max", "order_by_for_valentines", "arrives_by_valentines",
         "seller", "seller_feedback_pct", "units_sold_search", "rating", "bar_note", "toy_warning_needed", "compliance_flags",
         "sell_eu", "sell_us", "sell_ph", "image_check", "item_id", "aliexpress_url", "supplier_title"]
with open("SweetPair_Round2_Final_List.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fcols, extrasaction="ignore")
    w.writeheader()
    w.writerows(final)
with open("sweetpair_round2_import.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(imp[0].keys()))
    w.writeheader()
    w.writerows(imp)
dropped = [r for r in allc if r["decision"] == "DROP"]
for r in dropped:
    only_profit = "Profit" in r["drop_reasons"] and "Image" not in r["drop_reasons"] and "slow" not in r["drop_reasons"] and "feedback" not in r["drop_reasons"]
    r["could_work_as_addon"] = "Yes: profit before ads is %s EUR; fails only because of the 3.00 EUR ad cost" % r["profit_before_ads_eur"] if only_profit else ""
dcols = ["check_no", "category", "drop_reasons", "could_work_as_addon", "supplier_title", "supplier_cost_eur", "shipping_eur", "regular_price_eur",
         "profit_before_ads_eur", "profit_after_ads_eur", "delivery_window_seen", "seller", "seller_feedback_pct", "item_id", "aliexpress_url"]
with open("SweetPair_Round2_Dropped.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=dcols, extrasaction="ignore")
    w.writeheader()
    w.writerows(dropped)

from collections import Counter
print("Final products:", len(imp), dict(Counter(x["category"] for x in imp)))
prices = [float(x["regular_price_eur"]) for x in imp]
profits = [float(x["profit_after_ads_eur"]) for x in imp]
print("Price range %.2f - %.2f EUR | profit after ads %.2f - %.2f EUR (average %.2f)" % (min(prices), max(prices), min(profits), max(profits), sum(profits) / len(profits)))
print("Above Amazon.de upper range:", sum(1 for r in final if r["vs_amazon"].startswith("above")), "of", len(final))
print("Dropped after checks:", len(dropped), "| add-on candidates:", sum(1 for r in dropped if r["could_work_as_addon"]))
print("QA problems:", problems if problems else "none")
print("NOTE: fewer than 55 products" if len(imp) < 55 else "55+ reached")
sys.exit(1 if problems else 0)
