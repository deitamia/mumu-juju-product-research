"""
Sweet Pair research round 2 - STEPS 5 + 6: combine the checks and price the candidates.

Adapted from round 1 (05_pricing/build_workbook_v2.py), without pandas/Excel.
Run from the folder 11_research_round2:   python scripts/r2_pricing.py
Input : 04_shortlist/curated_for_checks.csv, 05_image_check_log.csv,
        05_product_page_check/page_check_raw_2026-12-02.txt, 05_product_page_check/seller_feedback_seen.txt,
        02_clean/amazon_de_demand_summary.csv
Output: 06_pricing/pricing_all_candidates.csv   every candidate with its numbers and the decision
"""
import csv
import math
import os
import re
from datetime import date

# ---------------------------------------------------------------- assumptions (same model as round 1)
A = {
    "snapshot_date": date(2026, 12, 2),
    "valentine_deadline": date(2027, 2, 10),      # parcel must arrive by this date
    "max_delivery_days": 30,                      # slower than this = not usable for a Valentine launch
    "min_seller_feedback_pct": 90,
    "free_shipping_threshold_eur": 9.40,          # seen on AliExpress product pages on 2 Dec 2026 (was 9.33 in round 1)
    "shipping_below_threshold_eur": 2.00,         # ESTIMATE, not verified at checkout
    "payment_fee_pct": 0.03,                      # ESTIMATE for Stripe/PayPal
    "payment_fee_fixed_eur": 0.30,                # ESTIMATE
    "ad_cost_per_order_eur": 3.00,                # ESTIMATE
    "markup_tier1_limit": 5.0, "markup_tier1": 3.0,
    "markup_tier2_limit": 15.0, "markup_tier2": 2.5,
    "markup_tier3": 2.0,
    "min_profit_after_ads_eur": 2.50,
}
MONTH = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}

COMPLIANCE = {
    "Couple plush": "TOY: CE mark + EN 71 proof needed; age warning",
    "Keychains & charms": "Metal/jewellery-type item: ask supplier for nickel/lead/cadmium (REACH) test report",
    "Mugs & cups": "FOOD CONTACT: ask supplier for food-contact declaration (EU 1935/2004)",
    "Matching couple clothing": "TEXTILE: fibre composition label needed (EU 1007/2011)",
    "Couple jewelry": "JEWELLERY: ask supplier for nickel/lead/cadmium (REACH) test report",
    "Cozy home & gifts": "General product safety (GPSR): manufacturer + EU responsible person details needed",
    "Valentine gift sets": "General product safety (GPSR): manufacturer + EU responsible person details needed",
}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def latest_delivery(window):
    """'Dec 10 - 17' / 'Dec 16 - 24' / 'Jan 03 - 21'  ->  latest date (year rolls over after December)."""
    m = re.match(r"([A-Za-z]{3}) (\d+) - (?:([A-Za-z]{3}) )?(\d+)", window or "")
    if not m:
        return None
    mon = MONTH[m.group(3) or m.group(1)]
    year = 2026 if mon == 12 else 2027
    return date(year, mon, int(m.group(4)))


page = {}
with open("05_product_page_check/page_check_raw_2026-12-02.txt", encoding="utf-8") as f:
    for line in f.read().splitlines()[1:]:
        p = line.split("|")
        if len(p) >= 8 and p[0].isdigit():
            page[p[0]] = {"price": p[1], "supplier_sales": p[2], "total_sales": p[3], "sold_shown": p[4],
                          "shipping": p[5], "delivery": p[6], "seller": p[7]}
feedback = {}
with open("05_product_page_check/seller_feedback_seen.txt", encoding="utf-8") as f:
    for line in f.read().splitlines()[1:]:
        k, v = line.split("|")
        feedback[k] = float(v)
image = {r["item_id"]: r for r in read_csv("05_image_check_log.csv")}
amazon = {r["category"]: r for r in read_csv("02_clean/amazon_de_demand_summary.csv")}

out = []
for c in read_csv("04_shortlist/curated_for_checks.csv"):
    iid, cat = c["item_id"], c["category"]
    row = {"check_no": c["check_no"], "category": cat, "item_id": iid, "supplier_title": c["title"],
           "units_sold_search": c["units_sold"], "rating": c["rating"], "bar_note": c["bar_note"],
           "aliexpress_url": c["product_url"], "image_check": image[iid]["decision"], "image_reason": image[iid]["reason"]}
    reasons = []
    if image[iid]["decision"] == "DROP":
        reasons.append("Image check: " + image[iid]["reason"])
    pg = page.get(iid)
    if pg:
        cost = float(pg["price"])
        independent = "(independent)" in pg["seller"]
        m = re.search(r"€([\d.]+)", pg["shipping"])
        fixed_ship = float(m.group(1)) if m else 0.0
        if independent:
            ship, ship_basis = fixed_ship, "seller's own shipping, read from the product page"
        elif cost >= A["free_shipping_threshold_eur"]:
            ship, ship_basis = 0.0, "free: item price is over the 9.40 EUR threshold"
        else:
            ship, ship_basis = A["shipping_below_threshold_eur"], "ESTIMATE 2.00: item is under the 9.40 EUR free-shipping threshold"
        latest = latest_delivery(pg["delivery"])
        days = (latest - A["snapshot_date"]).days if latest else None
        base = cost + (fixed_ship if independent else 0)
        tier = A["markup_tier1"] if base < A["markup_tier1_limit"] else A["markup_tier2"] if base < A["markup_tier2_limit"] else A["markup_tier3"]
        price = math.ceil(base * tier) - 0.01
        price_note = "cost x markup tier, rounded up to .99"
        # ANALYST ADJUSTMENT (not in the round-1 model): matching jewellery pairs cost 2-5 EUR, so cost x 3 gives
        # 6-12 EUR, which cannot carry the 3 EUR ad cost. German shoppers pay a median of 14.92 EUR for partner
        # bracelets/necklaces on Amazon.de, so jewellery is priced at that level instead. Mia to confirm.
        if cat == "Couple jewelry" and price < 14.99:
            price = 14.99
            price_note = "ADJUSTED to the Amazon.de category median (14.92) because cost x 3 could not cover the ad cost"
        row["price_note"] = price_note
        fees =round(price * A["payment_fee_pct"] + A["payment_fee_fixed_eur"], 2)
        profit_before = round(price - cost - ship - fees, 2)
        profit_after = round(profit_before - A["ad_cost_per_order_eur"], 2)
        am = amazon.get(cat, {})
        fb = feedback.get(iid)
        row.update({
            "seller": pg["seller"], "seller_feedback_pct": fb if fb is not None else "not collected",
            "supplier_cost_eur": cost, "shipping_eur": ship, "shipping_basis": ship_basis,
            "delivery_window_seen": pg["delivery"], "delivery_days_max": days,
            "order_by_for_valentines": "" if days is None else (A["valentine_deadline"].toordinal() - days),
            "markup": tier, "regular_price_eur": price, "payment_fees_eur": fees,
            "profit_before_ads_eur": profit_before, "profit_after_ads_eur": profit_after,
            "amazon_de_median_eur": am.get("price_median_eur", ""), "amazon_de_p75_eur": am.get("price_p75_eur", ""),
            "vs_amazon": "" if not am else ("above Amazon.de upper range" if price > float(am["price_p75_eur"]) else "within Amazon.de range"),
            "compliance_flags": COMPLIANCE[cat],
        })
        if days is not None:
            d = date.fromordinal(row["order_by_for_valentines"])
            row["order_by_for_valentines"] = d.isoformat()
            row["arrives_by_valentines"] = "Yes if ordered by %s" % d.strftime("%d %b %Y") if days <= A["max_delivery_days"] else "No (up to %d days)" % days
        if days is None:
            reasons.append("No delivery date shown for Bulgaria")
        elif days > A["max_delivery_days"]:
            reasons.append("Too slow: up to %d days to Bulgaria" % days)
        if fb is not None and fb < A["min_seller_feedback_pct"]:
            reasons.append("Seller feedback %.1f%% is under 90%%" % fb)
        if profit_after < A["min_profit_after_ads_eur"]:
            reasons.append("Profit after ads %.2f EUR is under 2.50" % profit_after)
    else:
        if image[iid]["decision"] != "DROP":
            reasons.append("Product page not checked")
    row["decision"] = "DROP" if reasons else "KEEP"
    row["drop_reasons"] = "; ".join(reasons)
    out.append(row)

os.makedirs("06_pricing", exist_ok=True)
cols = ["check_no", "decision", "drop_reasons", "category", "item_id", "supplier_title", "seller", "seller_feedback_pct",
        "units_sold_search", "rating", "bar_note", "supplier_cost_eur", "shipping_eur", "shipping_basis",
        "delivery_window_seen", "delivery_days_max", "order_by_for_valentines", "arrives_by_valentines",
        "markup", "regular_price_eur", "price_note", "payment_fees_eur", "profit_before_ads_eur", "profit_after_ads_eur",
        "amazon_de_median_eur", "amazon_de_p75_eur", "vs_amazon", "compliance_flags", "image_check", "image_reason", "aliexpress_url"]
with open("06_pricing/pricing_all_candidates.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(out)

keep = [r for r in out if r["decision"] == "KEEP"]
print("Candidates: %d | KEEP: %d | DROP: %d" % (len(out), len(keep), len(out) - len(keep)))
from collections import Counter
print("KEEP per category:", dict(Counter(r["category"] for r in keep)))
print("DROP reasons:", Counter(re.sub(r"[\d.]+", "N", r["drop_reasons"].split(";")[0])[:38] for r in out if r["decision"] == "DROP").most_common())
for r in keep:
    print("%s|%s|cost %.2f|ship %.2f|price %.2f|profit %.2f|%sd|%s" % (r["check_no"], r["category"][:8], r["supplier_cost_eur"], r["shipping_eur"],
          r["regular_price_eur"], r["profit_after_ads_eur"], r["delivery_days_max"], r["vs_amazon"][:6]))
