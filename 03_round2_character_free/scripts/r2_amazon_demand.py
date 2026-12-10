"""
Sweet Pair research round 2 - Amazon.de demand picture (what German customers already pay).

Run from the folder 11_research_round2:   python scripts/r2_amazon_demand.py
Input : 01_raw/amazon_de_demand_raw.csv   (delivery set to Berlin 10115, prices in EUR incl. VAT)
Output: 02_clean/amazon_de_demand_clean.csv
        02_clean/amazon_de_demand_summary.csv   one row per category: price range + demand signals
"""
import csv
import os
import re
import statistics

TYPES = [
    ("Keychains & charms", r"key ?chain|key ?ring|schl[uü]sselanh[aä]nger"),
    ("Mugs & cups", r"\bmugs?\b|\bcups?\b|tasse|becher|tumbler"),
    ("Matching couple clothing", r"hoodie|sweatshirt|pullover|jumper|pajama|pyjama|schlafanzug|nightwear|\bsocks?\b|socken|t-?shirt|sweater|onesie|bathrobe|bademantel"),
    ("Couple jewelry", r"bracelet|armband|necklace|kette\b|halskette|\brings?\b|pendant|anh[aä]nger\b|bangle"),
    ("Couple plush", r"plush|pl[uü]sch|kuscheltier|stuffed|teddy|soft toy"),
    ("Cozy home & gifts", r"pillow|kissen|cushion|blanket|decke\b|kuscheldecke|slippers?|figurine|figur\b|statue|sculpture|ornament|photo frame|bilderrahmen|decor|deko|candle holder|coaster|puzzle"),
    ("Valentine gift sets", r"gift box|gift set|geschenkset|geschenkbox|gift basket|geschenkkorb|rose bear|rosenb[aä]r"),
]
TYPES = [(c, re.compile(rx, re.I)) for c, rx in TYPES]
PERSONALISED = re.compile(r"personali[sz]ed|personalisiert|custom|engrav|gravur|with name|mit namen|photo gift|foto", re.I)


def num(s):
    s = (s or "").strip()
    if not s:
        return None
    s = s.replace(",", "") if re.search(r"\.\d{2}$", s) else s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def bought(s):
    m = re.match(r"([\d.,]+)\s*([kK]?)", (s or "").strip())
    if not m or not m.group(1).strip(".,"):
        return 0
    n = float(m.group(1).replace(",", "."))
    return int(n * 1000) if m.group(2) else int(n)


def reviews(s):
    m = re.search(r"([\d.,]+)", s or "")
    return int(m.group(1).replace(",", "").replace(".", "")) if m else 0


with open("01_raw/amazon_de_demand_raw.csv", encoding="utf-8-sig", newline="") as f:
    raw = list(csv.DictReader(f))

clean, books, no_price = [], 0, 0
for r in raw:
    if re.match(r"^\d{9}[\dX]$", r["asin"]):       # ISBN-style ASIN = a book
        books += 1
        continue
    price = num(r["price"])
    if price is None:
        no_price += 1
        continue
    cat = next((c for c, rx in TYPES if rx.search(r["title"])), "Other")
    clean.append({
        "category": cat, "asin": r["asin"], "price_eur": price, "rating": num(r["rating"]),
        "review_count": reviews(r["review_count"]), "bought_past_month_min": bought(r["bought_past_month"]),
        "sponsored": r["sponsored"], "personalised": "Y" if PERSONALISED.search(r["title"]) else "N",
        "search_queries": r["search_queries"], "title": r["title"], "product_url": r["product_url"],
        "collected_on": r["collected_on"],
    })

os.makedirs("02_clean", exist_ok=True)
with open("02_clean/amazon_de_demand_clean.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(clean[0].keys()))
    w.writeheader()
    w.writerows(clean)

rows = []
print("Amazon.de: %d results seen, %d books removed, %d without a price, %d kept" % (len(raw), books, no_price, len(clean)))
for cat in [c for c, _ in TYPES] + ["Other"]:
    items = [c for c in clean if c["category"] == cat]
    if not items:
        continue
    prices = sorted(c["price_eur"] for c in items)
    q = statistics.quantiles(prices, n=4) if len(prices) >= 4 else [prices[0], statistics.median(prices), prices[-1]]
    with_badge = [c for c in items if c["bought_past_month_min"] > 0]
    row = {
        "category": cat, "listings": len(items),
        "price_p25_eur": round(q[0], 2), "price_median_eur": round(q[1], 2), "price_p75_eur": round(q[2], 2),
        "listings_with_bought_badge": len(with_badge),
        "bought_past_month_min_total": sum(c["bought_past_month_min"] for c in with_badge),
        "median_price_of_badged_eur": round(statistics.median([c["price_eur"] for c in with_badge]), 2) if with_badge else "",
        "share_personalised_pct": round(100 * sum(1 for c in items if c["personalised"] == "Y") / len(items)),
    }
    rows.append(row)
    print("%-26s n=%3d  price p25/median/p75 = %6.2f / %6.2f / %6.2f  | badge on %3d listings, >= %6d bought/month | personalised %d%%"
          % (cat, row["listings"], row["price_p25_eur"], row["price_median_eur"], row["price_p75_eur"],
             row["listings_with_bought_badge"], row["bought_past_month_min_total"], row["share_personalised_pct"]))

with open("02_clean/amazon_de_demand_summary.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
