"""
Sweet Pair research round 3 - IP filter first, then scope, relevance, de-duplication and longlist.

Same method as round 2 (11_research_round2/scripts/r2_filter_shortlist.py); the name and scope rules are
loaded from that script so both rounds use identical lists, plus a few round-3 additions below.
Improvements over round 2:
  - searches were collected in AliExpress "best match" order only (round 2 showed "sort by orders" is mostly noise)
  - the search term a listing was found with decides its category, then the title must confirm the product type
  - products already in the shop (round 2) and round-2 rejects are excluded up front
  - nine store categories, 10 new products wanted in each

Run from 13_research_round3:   python scripts/r3_filter_shortlist.py
"""
import csv, json, math, os, re
from collections import Counter, defaultdict

R2 = "../11_research_round2/"
src = open(R2 + "scripts/r2_filter_shortlist.py", encoding="utf-8").read()
# IP_RE, SCOPE_RE, CORE, STRONG, WEAK, NOT_PLUSH, design_key, sold_number, to_float
exec(src[src.index("IP_TERMS = ["):src.index("raw_by_id = {}")])

IP_RE += [(r, re.compile(x, re.I)) for r, x in [
    ("Film / TV seen in round 3", r"grinch|rudolph|frosty the|elf on the shelf|nightmare before|jack (and|&) sally|skellington|corpse bride|home alone|\bolaf\b|shrek|wall-?e\b|lady and the tramp|carl (and|&) ellie|\bup movie|harley quinn|addams|wednesday|beetlejuice|ghostface|\bbarbie\b|\bken\b|titanic|twilight|star trek|hunger games|bridgerton|friends tv|the office"),
    ("Figurine / gift brands", r"willow ?tree|precious moments|lladr[oó]|\bnao\b|hummel|jim shore|funko|\bpop!|nendoroid|sylvanian|calico critters|royal doulton|yankee candle|stanley\b|starbucks|yeti\b"),
    ("Sports / fashion brands", r"\bpuma\b|under armour|north face|champion\b|levis|lacoste|converse|vans\b|new balance|carhartt|stussy|off-?white|moncler|casio|\bapple\b"),
    ("Names caught in the round-3 hand review", r"shin[- ]?chan|katseye|magic the gathering|needy girl|love and deepspace|sylus|zayne|rafayel|sugarbunnies|xiaomi|\bditto\b|happy socks|obsession bear|tarot|impish expression|tour t-?shirt"),
]]
SCOPE_RE += [(r, re.compile(x, re.I)) for r, x in [
    ("Adult / underwear", r"lovemaking|passion pillow|spicy|risky couples|middle finger|underwear|panties|boxer|thong|\bbra\b|condom|bdsm|kink|bedroom game|dirty|drinking game|shot glass"),
    ("Wedding supply / bulk", r"bridesmaid|bachelorette|display stands?|ceiling drapes|backdrop|\d+ ?pieces|invitation|confetti|balloon|banner|party favor|favors\b|napkin|table number|guest book|ring pillow|cake stand"),
    ("Phone-specific fit", r"for iphone|for samsung|for xiaomi|for redmi|for huawei|for pixel|airpods|watch band|watch strap"),
    ("Watch / battery", r"\bwatch(es)?\b|quartz|smart ?band"),
]]

TERM_CAT = {}
for cat, terms in {
    "Couple Figurines & Keepsakes": "lovers figurine resin wedding gift|kissing couple statue|love birds swan couple ornament|abstract couple statue home decor|couple figurine|lovers statue|wedding cake topper couple|couple sculpture resin|hugging couple ornament|couple music box|couple photo frame|wooden heart keepsake",
    "Plush": "wedding bears plush bride groom|love plush pillow couple|teddy bear with heart love|valentine plush toy heart|kissing plush couple doll|couple plush toy|hugging bears plush|wedding teddy bear pair|bunny plush couple|magnetic plush couple|heart plush bear",
    "Keychains & Charms": "couple keychain|matching keychain couple|magnetic heart keychain|puzzle keychain couple|couple keyring stainless steel|long distance keychain|couple keychain set leather|couple plush keychain pair",
    "Mugs & Cups": "lovers mug ceramic gift|wedding mug set couple|couple coffee cup lovers|couple mug set|his and hers mugs|mr mrs mug|couple cup ceramic set|couple tumbler set|kissing mugs",
    "Couple Clothing": "couple hoodie|matching couple pajamas|couple t shirt|couple shorts matching|couple swimwear matching|couple socks|couple sweater matching|couple bathrobe|couple cap matching",
    "Couple Jewelry": "couple bracelet|couple necklace|couple rings|magnetic couple bracelet|matching heart necklace couple|promise ring set couple|couple bracelet stainless steel set|couple necklace pendant set 2pcs",
    "Home & Gifts": "couple pillowcase|couple blanket|couple slippers|couple apron|couple towel set|couple phone cases matching|couple passport holder|couple umbrella",
    "Valentine's Gifts": "valentine gift box|anniversary gift for wife|romantic gift for girlfriend|artificial rose gift box|valentine gift for her|valentine gift for him|anniversary gift couple|gift box for girlfriend|rose bear gift|couple card game|love coupons couple",
    "Christmas Gifts": "christmas couple sweater|christmas couple pajamas|christmas ornament couple|christmas stocking|christmas gift for her|christmas socks couple|christmas plush reindeer|christmas tree ornament wood|christmas mug couple|christmas gnome plush|christmas blanket throw",
}.items():
    for t in terms.split("|"):
        TERM_CAT[t] = cat
QUOTA = {c: 10 for c in dict.fromkeys(TERM_CAT.values())}

XMAS = re.compile(r"christmas|xmas|santa|reindeer|snowman|gnome|\belk\b|noel|navidad|holiday", re.I)
TYPE = {  # title must confirm the product type; rule = couple signal needed
    "Keychains & Charms": (re.compile(r"key ?chains?|key ?rings?|keyfob|key holder", re.I), "core"),
    "Mugs & Cups": (re.compile(r"\bmugs?\b|\bcups?\b|tumbler|glass(es)? set", re.I), "core"),
    "Couple Clothing": (re.compile(r"hoodies?\b|sweatshirt|pajama|pyjama|sleepwear|nightwear|\bsocks?\b|t-?shirts?\b|\btees?\b|sweater|bathrobe|\brobes?\b|loungewear|homewear|shorts\b|swim|trunks|beach ?wear|\bcaps?\b|\bhats?\b|beanie|jacket|tracksuit|\bpolo\b", re.I), "core"),
    "Couple Jewelry": (re.compile(r"bracelet|necklace|\brings?\b|pendant|anklet|bangle", re.I), "core"),
    "Home & Gifts": (re.compile(r"pillow ?cases?|pillow|cushion|blanket|\bthrow\b|slippers?|apron|towel|passport|umbrella|phone case|wallet|door ?mat|coaster|bedding|duvet", re.I), "weak"),
    "Valentine's Gifts": (re.compile(r"gift box|gift set|gift basket|rose bear|soap flower|artificial (rose|flower)|bouquet|card game|cards? for couples|coupon|scratch|dice|explosion box|love (notes|letters|jar|capsule)|reasons|date night|puzzle|photo album|scrapbook|bucket list|journal|(valentine|anniversary).{0,40}(gift|present)|(gift|present).{0,40}(valentine|anniversary|girlfriend|boyfriend|wife|husband)", re.I), "weak"),
    "Couple Figurines & Keepsakes": (re.compile(r"figurines?|statues?|sculptures?|ornaments?|cake toppers?|music box|photo frame|picture frame|keepsake|wooden heart|\bdecor|miniature|snow globe|jewelry box|trinket", re.I), "weak"),
    "Plush": (re.compile(r"plush|plushie|stuffed|teddy|soft toy", re.I), "plush"),
    "Christmas Gifts": (re.compile(r"sweater|jumper|pajama|pyjama|\bsocks?\b|ornaments?|stockings?|plush|stuffed|\bmugs?\b|blanket|\bthrow\b|\bhats?\b|pillow|cushion|figurines?|apron|slippers?|hoodie|sweatshirt|gift box|decor", re.I), "xmas"),
}


def classify(title, queries):
    cats = [TERM_CAT[q] for q in queries if q in TERM_CAT]
    if XMAS.search(title):
        cats = ["Christmas Gifts"]          # seasonal items never go into the evergreen categories
    order = [c for c, _ in Counter(cats).most_common()]
    for cat in order + [c for c in TYPE if c not in order and c != "Christmas Gifts"]:
        rx, rule = TYPE[cat]
        if not rx.search(title):
            continue
        if rule == "xmas":
            return cat if XMAS.search(title) else None
        if rule == "plush":
            return cat if (WEAK.search(title) and not NOT_PLUSH.search(title)) else None
        if rule == "core":
            return cat if CORE.search(title) else None
        return cat if WEAK.search(title) else None
    return None


raw = json.load(open("01_raw/aliexpress_search_raw_2026-12-02.json", encoding="utf-8"))
rows = [dict(item_id=k, title=v["t"], price=v["p"], rating=v["r"], units_sold=v["s"], image=v["i"], queries=v["q"])
        for k, v in raw["listings"].items()]
with open("01_raw/aliexpress_search_raw_2026-12-02.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["item_id", "search_queries", "price_eur", "rating", "units_sold", "title", "product_url", "image_url"])
    for r in rows:
        w.writerow([r["item_id"], ";".join(r["queries"]), r["price"], r["rating"], r["units_sold"], r["title"],
                    "https://www.aliexpress.com/item/%s.html" % r["item_id"], "https://ae01.alicdn.com/kf/" + r["image"]])
with open("01_raw/search_page_log.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["search_term", "page", "cards_read", "new_listings"])
    for line in raw["log"]:
        w.writerow(line.split("|"))

# already known: the shop's round-2 products, round-2 rejects, and the 64 character items
known_ids, known_designs = set(), set()
for path in [R2 + "SweetPair_Round2_Final_List.csv", R2 + "SweetPair_Round2_Dropped.csv"]:
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        known_ids.add(r.get("item_id", ""))
        if "Final" in path:
            known_designs.add(design_key(r.get("supplier_title", "")))
known_ids |= set(re.findall(r"\d{10,}", open("../09_website_handover/03_products/AliExpress_links_64.txt").read()))
known_ids.discard("")

log, kept = [], []
for r in rows:
    t = r["title"]
    if r["item_id"] in known_ids or design_key(t) in known_designs:
        log.append((r, "Already known", "in shop or rejected in round 2", ""))
        continue
    hit = next(((reason, rx.search(t).group(0)) for reason, rx in IP_RE if rx.search(t)), None)
    if hit:
        log.append((r, "IP filter", hit[0], hit[1]))
        continue
    hit = next(((reason, rx.search(t).group(0)) for reason, rx in SCOPE_RE if rx.search(t)), None)
    if hit:
        log.append((r, "Out of scope", hit[0], hit[1]))
        continue
    cat = classify(t, r["queries"])
    if not cat:
        log.append((r, "Not relevant", "wrong product type or no couple/gift signal", ""))
        continue
    r["category"] = cat
    kept.append(r)

with open("03_filter_log.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["item_id", "stage", "reason", "matched_text", "title", "found_with"])
    for r, stage, reason, m in log:
        w.writerow([r["item_id"], stage, reason, m, r["title"], ";".join(r["queries"])])

price_counts = Counter(r["price"] for r in kept)
for r in kept:
    r["price_eur"] = to_float(r["price"])
    r["rating_n"] = to_float(r["rating"])
    r["sold"] = sold_number(r["units_sold"])
    r["price_reliable"] = not (r["price_eur"] is None or r["price_eur"] < 0.5 or (r["price_eur"] <= 1.5 and price_counts[r["price"]] >= 8))
    r["design_key"] = design_key(r["title"])
kept.sort(key=lambda x: (x["sold"], x["rating_n"] or 0), reverse=True)
unique, keys = [], set()
for r in kept:
    k = (r["category"], r["design_key"])
    if k not in keys:
        keys.add(k)
        unique.append(r)
max_log = math.log10(max(r["sold"] for r in unique if r["sold"] > 0))
for r in unique:
    d = math.log10(r["sold"]) / max_log * 100 if r["sold"] > 0 else 0
    q = min(100, max(0, ((r["rating_n"] or 4.5) - 3.5) / 1.5 * 100))
    r["score"] = round(0.6 * d + 0.4 * q + min(3, len(r["queries"]) - 1) * 2, 1)

with open("02_clean/aliexpress_relevant_unique.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["category", "score", "units_sold", "rating", "price", "price_reliable", "item_id", "title", "image"], extrasaction="ignore")
    w.writeheader()
    w.writerows(unique)

TIERS = [(200, 4.6), (100, 4.5), (50, 4.5), (20, 4.4), (10, 4.3)]
cols = ["category", "bar", "score", "units_sold", "rating", "price", "item_id", "title", "image"]
summary = ["Seen (unique listings): %d" % len(rows)] + ["%s: %d" % kv for kv in Counter(s for _, s, _, _ in log).most_common()] + \
          ["Relevant: %d, unique designs: %d" % (len(kept), len(unique))]
with open("04_shortlist/longlist_top30_per_category.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    for cat in QUOTA:
        pool = [r for r in unique if r["category"] == cat and r["price_reliable"]]
        chosen, used = [], set()
        for bar in TIERS:
            for r in sorted(pool, key=lambda x: x["score"], reverse=True):
                if r["item_id"] not in used and r["sold"] >= bar[0] and (r["rating_n"] or 0) >= bar[1] and len(chosen) < 30:
                    used.add(r["item_id"])
                    chosen.append(dict(r, bar="%d+ sold, %.1f+" % bar))
            if len(chosen) >= 30:
                break
        for r in chosen:
            w.writerow(r)
        summary.append("%s: %d unique designs, %d pass 200/4.6, longlist %d" % (
            cat, len(pool), sum(1 for r in pool if r["sold"] >= 200 and (r["rating_n"] or 0) >= 4.6), len(chosen)))
summary.append("IP drop reasons: " + "; ".join("%s %d" % kv for kv in Counter(reason for _, s, reason, _ in log if s == "IP filter").most_common()))
open("04_shortlist/shortlist_summary.md", "w", encoding="utf-8").write("# Round 3 longlist - how it was built\n\n- " + "\n- ".join(summary) + "\n")
print("\n".join(summary))
