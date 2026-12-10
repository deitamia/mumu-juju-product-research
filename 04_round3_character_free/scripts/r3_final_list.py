"""
Sweet Pair research round 3 - pricing + final list.

Input : 04_shortlist/curated_for_checks.csv            (104 hand-picked candidates + 1 photo frame)
        05_product_page_check/page_check_raw_2026-12-02.json   (what each product page showed on 2 Dec 2026)
Output: SweetPair_Round3_Final_List.csv, SweetPair_Round3_Dropped.csv, 06_pricing/pricing_all_candidates.csv

Pricing model = round 2 (11_research_round2/scripts/r2_pricing.py):
  markup x3 below 5 EUR, x2.5 below 15 EUR, x2 above; rounded up to x.99
  free AliExpress shipping only from 9.43 EUR (seen on the pages on 2 Dec); below that 2.00 EUR (estimate)
  payment fee 3% + 0.30 EUR (estimate); ad cost 3.00 EUR per order (estimate)
  keep only profit after ads >= 2.50 EUR and delivery to Bulgaria within 30 days
  jewellery floor price 14.99 EUR (round-2 analyst adjustment)
Round-3 change agreed with Mia: keychains are ADD-ON items - sold without their own ad budget,
  so they are kept when the profit BEFORE ads is at least 2.50 EUR (flagged in the note column).

Run from 13_research_round3:   python scripts/r3_final_list.py
"""
import csv, json, math, re

FREE_FROM, SHIP_EST, AD, FLOOR = 9.43, 2.00, 3.00, 2.50

# item-id suffix -> (our title, our short description). Own wording, no supplier text, no brand or character names.
KEEP = {
    # category: {item-id suffix: (store_title, short_description)}
    # The shop titles and descriptions are left out of this public copy,
    # so that no shop product can be matched to its supplier cost.
}
# reasons for candidates that were checked but not kept (image check and hand review)
WHY = {
 "492403": "Same bear as another kept product from the same seller", "478046": "Same design as R2-P26 already in the shop",
 "375598": "Image check: fries-box charm looks like a fast-food brand's packaging", "533860": "Image check: dog pair looks like known cartoon characters",
 "082242": "Image check: food characters with faces, possible designer characters", "679026": "Product page says custom / personalised",
 "414864": "Same glass mug as the [shop product]", "543186": "Image check: small cartoon rabbit shown on the product photo",
 "959699": "Image check: pattern copies a famous cartoon character's shorts", "754197": "No product photo to check",
 "553820": "Image check: cartoon couple drawings of unknown origin", "416741": "Heated mug set (electrical) - out of scope",
 "349977": "Image check: printed artwork could not be verified", "686085": "Personalised with names",
 "842649": "No product photo captured", "900980": "Reserve: enough slippers already", "326439": "Reserve: enough slippers already",
 "855414": "Seller's own shipping 14.50 EUR, delivery Jan 04 - 22",
}
SHIP_SEEN = {"293301": "free, Dec 17 - Jan 03", "035384": "11.94 EUR, Jan 04 - 22", "316544": "5.91 EUR, Jan 04 - 22",
             "825768": "free, Feb 02", "847929": "free, Feb 02", "635606": "7.85 EUR, Dec 17 - Jan 03",
             "113845": "free, Dec 16 - Jan 04", "435200": "free, Jan 04 - 22"}
TOY = {"786902", "900177", "114490", "505192"}
FLAGS = {
 "Plush": "Toy: CE + EN 71 proof and age warning needed",
 "Keychains & Charms": "General product safety (GPSR); metal items: nickel release",
 "Mugs & Cups": "Food contact declaration needed",
 "Couple Clothing": "Textile fibre label needed",
 "Couple Jewelry": "Nickel / lead / cadmium test report needed",
 "Home & Gifts": "General product safety (GPSR); textiles: fibre label",
 "Valentine's Gifts": "General product safety (GPSR); jewellery items: metal test report",
 "Christmas Gifts": "General product safety (GPSR); textiles: fibre label; earrings: metal test report",
 "Couple Figurines & Keepsakes": "General product safety (GPSR); decorative, not a toy",
}

pc = json.load(open("05_product_page_check/page_check_raw_2026-12-02.json", encoding="utf-8"))
cur = {r["item_id"]: r for r in csv.DictReader(open("04_shortlist/curated_for_checks.csv", encoding="utf-8-sig"))}
cur.setdefault("ITEM-0304", {"category": "Couple Figurines & Keepsakes", "item_id": "ITEM-0304", "units_sold": "181",
                                    "rating": "4.8", "search_price": "7.41", "title": "[supplier title removed]"})
suffix_of = {}
for cat, d in KEEP.items():
    for suf in d:
        suffix_of[suf] = cat


def num(s):
    try:
        return float(re.sub(r"[^\d.]", "", s))
    except ValueError:
        return None


rows, dropped = [], []
for item_id, c in cur.items():
    suf, v = item_id[-6:], pc.get(item_id, {})
    b = v.get("b", "")
    search_price = num(c["search_price"])
    cost = num(v.get("px", "").split("/")[0]) if v.get("px") else None
    if cost is None:
        m = re.search(r"([\d.]+)\|\|\|", b) or re.search(r"\|([\d.]+)\|", b)
        cost = float(m.group(1)) if m else None
        if cost is None or (search_price and cost < 0.5 * search_price):
            cost = search_price                      # page price not readable: search-card price used
    free_line = "ree shipping" in b
    m = re.search(r"([A-Z][a-z]{2}) (\d{1,2}) - (?:[A-Z][a-z]{2} )?(\d{1,2})", b) or re.search(r"(e)c (\d{1,2}) - (\d{1,2})", b)
    window = ("Dec %s - %s" % (m.group(2), m.group(3))) if m else ""
    days = int(m.group(3)) - 2 if m else None        # checked on 2 Dec 2026, all windows end in December
    seller = ""
    for part in b.split("|"):
        if re.search(r"store|Store|Shop", part):
            seller = part.split(", processed")[0].strip()
    base = dict(item_id=item_id, product_url="https://www.aliexpress.com/item/%s.html" % item_id, supplier_title=c["title"],
                units_sold=c["units_sold"], rating=v.get("r") or c["rating"], seller=seller, supplier_cost_eur=cost,
                delivery_window_seen=window, delivery_days_max=days if days is not None else "",
                store_category=suffix_of.get(suf, c["category"]))
    if not free_line or not window:
        dropped.append(dict(base, reason="Independent seller: " + ("shipping/delivery seen: " + SHIP_SEEN[suf] if suf in SHIP_SEEN else
                            WHY.get(suf, "own shipping, delivery time not shown in the standard place (the ones re-read were 32-62 days)"))))
        continue
    if suf not in suffix_of:
        dropped.append(dict(base, reason=WHY.get(suf, "Not selected in the hand review")))
        continue
    cat = suffix_of[suf]
    ship = 0.0 if cost >= FREE_FROM else SHIP_EST
    tier = 3.0 if cost < 5 else (2.5 if cost < 15 else 2.0)
    price = math.ceil(cost * tier) - 0.01
    if cat == "Couple Jewelry" or (cat == "Valentine's Gifts" and "ecklace" in KEEP[cat][suf][0]):
        price = max(price, 14.99)
    fee = round(price * 0.03 + 0.30, 2)
    before_ads = round(price - cost - ship - fee, 2)
    after_ads = round(before_ads - AD, 2)
    addon = cat == "Keychains & Charms"
    row = dict(base, store_title=KEEP[cat][suf][0], short_description=KEEP[cat][suf][1], shipping_eur=ship,
               shipping_basis="free from %.2f EUR (seen on page)" % FREE_FROM if ship == 0 else "estimate below the free-shipping line",
               regular_price_eur="%.2f" % price, payment_fee_eur=fee, profit_before_ads_eur=before_ads, profit_after_ads_eur=after_ads,
               toy_warning_needed="Yes" if suf in TOY else "No", compliance_flags=FLAGS[cat],
               sell_us="No" if suf in TOY else "Not checked", sell_ph="Not checked",
               note="Add-on item: no own ad budget, kept on profit before ads" if addon else "")
    if days > 30:
        dropped.append(dict(base, reason="Delivery over 30 days"))
    elif (before_ads if addon else after_ads) < FLOOR:
        dropped.append(dict(base, reason="Profit %s ads %.2f EUR is under the 2.50 floor" % ("before" if addon else "after", before_ads if addon else after_ads)))
    else:
        rows.append(row)

order = list(KEEP)
rows.sort(key=lambda r: (order.index(r["store_category"]), -float(r["profit_after_ads_eur"])))
for i, r in enumerate(rows, 1):
    r["sku"] = "SP3-%03d" % i
cols = ["sku", "store_category", "store_title", "short_description", "regular_price_eur", "supplier_cost_eur", "shipping_eur", "shipping_basis",
        "payment_fee_eur", "profit_before_ads_eur", "profit_after_ads_eur", "delivery_window_seen", "delivery_days_max", "seller", "units_sold", "rating",
        "toy_warning_needed", "compliance_flags", "sell_us", "sell_ph", "note", "item_id", "product_url", "supplier_title"]
with open("SweetPair_Round3_Final_List.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
with open("SweetPair_Round3_Dropped.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["store_category", "reason", "supplier_cost_eur", "units_sold", "rating", "seller", "delivery_window_seen", "item_id", "product_url", "supplier_title"], extrasaction="ignore")
    w.writeheader()
    w.writerows(dropped)
with open("AliExpress_links_round3.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(r["product_url"] for r in rows) + "\n")

from collections import Counter
print("FINAL %d | dropped %d" % (len(rows), len(dropped)))
for cat in order:
    rs = [r for r in rows if r["store_category"] == cat]
    print("\n%s: %d" % (cat, len(rs)))
    for r in rs:
        print("  %s %-40s cost %6.2f price %6s profit %6.2f  %s %sd  %s sold %s" % (r["sku"], r["store_title"][:40], r["supplier_cost_eur"], r["regular_price_eur"],
              r["profit_after_ads_eur"], r["delivery_window_seen"], r["delivery_days_max"], r["rating"], r["units_sold"]))
print("\nDropped for profit/delivery among selected:")
for d in dropped:
    if d["reason"].startswith(("Profit", "Delivery")):
        print("  ", d["store_category"][:10], d["item_id"][-6:], d["reason"])
