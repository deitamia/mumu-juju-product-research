"""Mumu & Juju: turn the AliExpress delivery lines read on 3 Dec 2026 into days per product and country.

Input : ../raw/aliexpress_<CC>*_2026-12-03.txt   lines "item id;country;text of the delivery box"
        ../raw/products_and_zones_2026-12-03.txt  (line starting "JSON " = published products)
Output: ../delivery_by_country_2026-12-03.csv and a summary on screen.
Days are counted from the day the pages were read (3 Dec 2026) to the dates AliExpress shows.
"""
import csv, glob, json, os, re, statistics, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
READ = date(2026, 12, 3)
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}

products = {}
for line in open(os.path.join(HERE, "..", "raw", "products_and_zones_2026-12-03.txt"), encoding="utf-8"):
    if line.startswith("JSON "):
        for p in json.loads(line[5:]):
            products[p["item"]] = p


def days(text):
    m = re.search(r"Delivery: (\w{3}) (\d{1,2})(?: - (?:(\w{3}) )?(\d{1,2}))?", text)
    if not m:
        return None, None
    m1, d1, m2, d2 = m.group(1), int(m.group(2)), m.group(3) or m.group(1), int(m.group(4) or m.group(2))

    def to_days(mon, day):
        y = READ.year + (1 if MON[mon] < READ.month else 0)
        return (date(y, MON[mon], day) - READ).days

    return to_days(m1, d1), to_days(m2, d2)


rows = {}
for f in sorted(glob.glob(os.path.join(HERE, "..", "raw", "aliexpress_*_2026-12-03.txt"))):
    for line in open(f, encoding="utf-8", errors="replace"):
        parts = line.rstrip("\n").split(";", 2)
        if len(parts) < 3 or parts[0] not in products:
            continue
        item, cc, text = parts
        lo, hi = days(text)
        ship = re.search(r"((?:Standard: |Express: )?Free shipping[^|]*|(?:Standard|Express|Shipping): ?[^|]*)", text)
        rows[(item, cc)] = {
            "sku": products[item]["sku"], "category": products[item]["cat"].replace("&amp;", "&"),
            "shop_price_eur": products[item]["price"], "country": cc,
            "available": "yes" if lo is not None else "no",
            "days_min": lo if lo is not None else "", "days_max": hi if hi is not None else "",
            "aliexpress_shipping": ship.group(1).strip() if ship else "",
            "aliexpress_text": re.sub(r"\s+", " ", text).strip()[:200], "aliexpress_item": item,
        }

out = os.path.join(HERE, "..", "delivery_by_country_2026-12-03.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=list(next(iter(rows.values())).keys()))
    w.writeheader()
    for k in sorted(rows, key=lambda k: (k[1], rows[k]["sku"])):
        w.writerow(rows[k])

for cc in sorted({k[1] for k in rows}):
    r = [v for k, v in rows.items() if k[1] == cc]
    ok = [v for v in r if v["available"] == "yes"]
    his = sorted(v["days_max"] for v in ok)
    los = sorted(v["days_min"] for v in ok)
    print(f"\n== {cc}: {len(r)} read, {len(ok)} deliverable, {len(r) - len(ok)} not")
    if ok:
        print(f"   first date: {los[0]}-{los[-1]} days (median {statistics.median(los)}); "
              f"last date: {his[0]}-{his[-1]} days (median {statistics.median(his)}); "
              f"90% of products by day {his[int(len(his) * 0.9) - 1]}")
        ships = {}
        for v in ok:
            key = re.sub(r"[\d.,]+", "N", v["aliexpress_shipping"])
            ships[key] = ships.get(key, 0) + 1
        print("   shipping wording:", ships)
        slow = [f'{v["sku"]} {v["days_min"]}-{v["days_max"]}' for v in ok if v["days_max"] >= his[int(len(his) * 0.9) - 1] + 1]
        print("   slowest:", ", ".join(slow))
    print("   not deliverable:", ", ".join(f'{v["sku"]} ({v["category"]})' for v in r if v["available"] == "no"))
    if "-v" in sys.argv:
        for v in ok:
            print("  ", v["sku"], v["days_min"], v["days_max"], v["aliexpress_shipping"])
