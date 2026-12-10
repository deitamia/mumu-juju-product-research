"""
Sweet Pair research round 2 - STEPS 3 + 4: IP FILTER FIRST, then clean and shortlist.

Adapted from round 1 (02_data_cleaning/clean_data.py and 03_shortlist/build_shortlist.py),
rewritten without pandas so it runs on a plain Python install.

Run from the folder 11_research_round2:   python scripts/r2_filter_shortlist.py
Input : 01_raw/aliexpress_supplier_raw.csv
Output: 03_ip_filter_log.csv            every dropped listing and why
        02_clean/aliexpress_clean.csv   listings that passed the IP + scope filters, cleaned
        04_shortlist/candidate_shortlist.csv
        04_shortlist/shortlist_summary.md
"""
import csv
import math
import os
import re
from collections import Counter, defaultdict

RAW = "01_raw/aliexpress_supplier_raw.csv"
BUFFER = 1.6

QUOTA = {
    "Couple plush": 12,
    "Keychains & charms": 10,
    "Mugs & cups": 8,
    "Matching couple clothing": 10,
    "Couple jewelry": 8,
    "Cozy home & gifts": 8,
    "Valentine gift sets": 6,
}

# ---------------------------------------------------------------- STEP 3: IP filter
# (reason, regex). Word boundaries stop false hits such as "Bulgaria" for "Bulgari".
IP_TERMS = [
    ("Bubu & Dudu / Yier", r"b+u+b+u+|d+u+d+u+|yier|milk\s*(and|&)?\s*mocha|mocha bear"),
    ("Pop Mart family", r"labubu|pop\s?mart|skullpanda|crybaby|dimoo|hirono|zimomo|\bmolly\b|sonny angel|smiski"),
    ("Sanrio", r"sanrio|hello\s?kitty|\bkitty cat\b|kuromi|cinnamoroll|my melody|\bmelody\b|pompompurin|pochacco|keroppi|gudetama|badtz|hangyodon|little twin stars"),
    ("Disney / Pixar / Marvel", r"disney|\bstitch\b(?!ing)|lilo|pixar|marvel|mickey|minnie|winnie|\bpooh\b|lotso|duffy|lina\s?bell|toy story|frozen\b|\belsa\b|spider-?man|avengers|star wars|beauty and the beast|lion king"),
    ("Nintendo / games", r"pok[eé]mon|pikachu|eevee|kirby|\bmario\b|zelda|minecraft|roblox|fortnite|genshin|league of legends|among us|sonic the"),
    ("Anime / cartoon characters", r"\banime\b|totoro|ghibli|doraemon|shin-?chan|naruto|one piece|demon slayer|chiikawa|sumikko|molang|mofusand|kumamon|pusheen|snoopy|peanuts|garfield|spongebob|simpsons|tom and jerry|looney|we bare bears|paddington|moomin|peppa|bluey|paw patrol|minions?\b|care bears?|teletubb|capoo|bugcat"),
    ("Toy / plush brands", r"squishmallow|jellycat|miffy|rilakkuma|korilakkuma|san-x|line friends|brown\s*(and|&)\s*cony|\bcony\b|bt21|tokidoki|bearbrick|be@rbrick|\bkaws\b|fuggler|ty beanie|build[- ]a[- ]bear|steiff|\bgund\b|bunnies by the bay|maileg|lego|barbie"),
    ("Luxury / fashion brand", r"\blv\b|louis vuitton|gucci|chanel|\bdior\b|pandora|cartier|tiffany|swarovski|herm[eè]s|bvlgari|\bbulgari\b|van cleef|\bvca\b|rolex|prada|versace|balenciaga|burberry|tous\b|nike|adidas|supreme|\bck\b|calvin klein|tommy|ralph lauren|\bzara\b|pandora"),
    ("Games / shows seen in data", r"skyrim|peach (and|&) goma|\bgoma\b|ratatouille|\bremy\b|snow white|coca[- ]?cola|\bcoke\b|pepsi|sprite|joker|fnaf|five nights?|freddy|moana|\bted ?2\b|revoltech|zuru|rainbocorn|\bjjk\b|jujutsu|alien stage|\bjc\b|bonnie|sprunki|skibidi|gabby|hollow knight|cubone|tetris|playstation|\bps[45]\b|nintendo|\bswitch\b|\bdnd\b|d&d|dungeons|pacman|pac-man"),
    ("Celebrity / band / team", r"michael jackson|kanye|taylor swift|\bbts\b|blackpink|stray kids|k-?pop|harry potter|stranger things|squid game|\bnba\b|\bnfl\b|real madrid|barcelona fc|\bfc\b|manchester|juventus|\bpsg\b"),
    ("Claim word", r"\bofficial\b|\boriginal\b|\blicen[sc]ed\b|\bauthentic\b|\binspired\b|\bdupe\b|\breplica\b|\bgenuine\b"),
]
IP_RE = [(reason, re.compile(rx, re.I)) for reason, rx in IP_TERMS]

# Out of scope for now (compliance cost too high) - logged separately from IP drops.
SCOPE_TERMS = [
    ("Batteries / plug / electrical", r"\bled\b|\blight\b|\blamp\b|\busb\b|recharge|batter|electric|heated|heating|luminous lamp|projector|speaker|bluetooth|\bglow"),
    ("Cosmetics / perfume", r"perfume|lipstick|makeup|make-up|skincare|\bsoap\b|bath bomb|lotion|fragrance|\bcandle"),
    # Food words are often only a colour or shape ("candy colour", "chocolate bear"), so match real food only.
    ("Food", r"chocolates? (gift|box|bar)|\bcandies\b|candy (box|gift|jar)|\btea bag|coffee beans|snack (box|pack)|edible"),
    ("Children's clothing / baby", r"\bkids?\b|\bbaby\b|toddler|children|newborn|infant|parent-child|family matching"),
    ("Knife", r"\bknife\b|\bknives\b"),
    ("Personalised / engraved", r"custom|personali[sz]ed|engrav|your name|your photo|photo custom|\bdiy\b.*(name|photo)|\bname\b.*(necklace|bracelet|ring|keychain)"),
    ("Real / preserved flowers", r"preserved|eternal (rose|flower)|dried flower|real rose|immortal flower|forever rose"),
    ("Bulk / craft supply", r"\b\d{2,}\s?pcs\b|\b\d{2,}pcs\b|wholesale|\blot\b|\bmold\b|\bmould\b|charms? for (jewelry|making)|jewelry making|\bbeads\b|findings|blank\b"),
    ("Health claim", r"arthritis|pain relief|therapy|healing|blood pressure|weight loss|slimming|bio-energy|anti[- ]?stress|anxiety"),
    ("Packaging only / prank", r"proposal box|gift bags?\b|shredded paper|filler|empty box|packaging|wrapping|cash gift|money box|prank|box with lid"),
    ("Adult item", r"sexy|lingerie|erotic|adult toy|\bsex\b|naughty"),
]
SCOPE_RE = [(reason, re.compile(rx, re.I)) for reason, rx in SCOPE_TERMS]


# ---------------------------------------------------------------- relevance (added after the first run)
# "Sort by orders" also returns AliExpress's biggest sellers that have nothing to do with the search
# (razors, cable clips...). A listing must (a) be one of our product types and (b) carry a couple/gift signal.
# STRONG = the listing is sold as a couple/matching item. WEAK = romantic/gift wording is enough.
CORE = re.compile(r"couples?\b|matching|\blovers\b|his (and|&) hers?|king.{0,12}queen|mr.{0,8}mrs|\bpair\b", re.I)
STRONG = re.compile(r"couples?\b|matching|\blovers\b|his (and|&) hers?|king.{0,12}queen|mr.{0,8}mrs|boyfriend|girlfriend|"
                    r"valentine|anniversary|magnetic|sun.{0,10}moon|long distance", re.I)
WEAK = re.compile(STRONG.pattern + r"|wedding|\blove\b|\bheart|\bkiss|\bhug|\bpair\b|romantic", re.I)
ANIMAL = re.compile(r"\bbears?\b|teddy|bunny|bunnies|rabbit|panda|\bcats?\b|kitten|\bdogs?\b|puppy|penguin|otter|duck|fox|deer|koala|dinosaur|axolotl|capybara|sheep|lamb|cow\b|pig\b|frog", re.I)
NOT_PLUSH = re.compile(r"\bhair\b|headband|scrunch|\btail\b|backpack|\bbag\b|sticker|refrigerator|fridge|\bcups?\b|wristband|\bslap\b|props|cosplay|glove|mitten|slipper|hat\b|scarf|phone|case\b|pen\b|pencil|purse|wallet|mask", re.I)
TYPES = [  # first match wins; rule = which couple signal is required
    ("Keychains & charms", re.compile(r"key ?chain|key ?ring|keyfob", re.I), "core"),
    ("Mugs & cups", re.compile(r"\bmugs?\b|\bcups?\b|tumbler", re.I), "core"),
    ("Matching couple clothing", re.compile(r"hoodies?\b|sweatshirt|pajama|pyjama|sleepwear|nightwear|\bsocks?\b|t-?shirts?\b|\btees?\b|sweater|onesie|bathrobe|\brobes?\b|loungewear|homewear", re.I), "core"),
    ("Couple jewelry", re.compile(r"bracelet|necklace|\brings?\b|pendant|anklet|bangle", re.I), "core"),
    ("Valentine gift sets", re.compile(r"gift box|gift set|gift basket|valentine.{0,30}(gift|present)|rose bear|soap flower", re.I), "weak"),
    ("Cozy home & gifts", re.compile(r"pillow ?cases?|pillow|cushion|blanket|\bthrow\b|slippers?|figurine|statue|sculpture|ornament|photo frame|\bdecor|door ?mat|towel|coaster|puzzle", re.I), "weak"),
    ("Couple plush", re.compile(r"plush|plushie|stuffed|teddy|soft toy", re.I), "plush"),
]


def classify(title):
    for cat, rx, rule in TYPES:
        if rx.search(title):
            if rule == "plush":
                if NOT_PLUSH.search(title):
                    return None
                return cat if WEAK.search(title) else None
            if rule == "core":
                return cat if CORE.search(title) else None
            if rule == "strong":
                return cat if STRONG.search(title) else None
            return cat if WEAK.search(title) else None
    return None


STOP = {"cute", "kawaii", "and", "the", "for", "new", "a", "of", "with", "super", "lovely", "cartoon",
        "hot", "pcs", "pc", "set", "gift", "gifts", "couple", "couples", "lovers", "lover", "women", "men",
        "girl", "boy", "girlfriend", "boyfriend", "valentine", "valentines", "day", "s", "his", "her", "hers",
        "fashion", "creative", "matching", "pair", "in", "to", "2pcs", "1pc", "2025", "2026", "2027"}


def design_key(title):
    t = re.sub(r"[^a-z ]", " ", title.lower())
    words = [w for w in t.split() if w not in STOP and len(w) > 1]
    return " ".join(words[:5])


def sold_number(s):
    m = re.search(r"([\d.,]+)\s*([kK]?)", s or "")
    if not m:
        return 0
    n = float(m.group(1).replace(",", ""))
    return int(n * 1000) if m.group(2) else int(n)


def to_float(s):
    try:
        return float(str(s).replace(",", "").strip())
    except ValueError:
        return None


raw_by_id = {}
for path in [RAW, "01_raw/aliexpress_supplier_raw_bestmatch.csv"]:
    if not os.path.exists(path):
        continue
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            r["in_bestmatch"] = "bestmatch" in path
            if r["item_id"] in raw_by_id:
                old = raw_by_id[r["item_id"]]
                old["in_bestmatch"] = old["in_bestmatch"] or r["in_bestmatch"]
                old["search_queries"] = ";".join(sorted(set(old["search_queries"].split(";") + r["search_queries"].split(";"))))
            else:
                raw_by_id[r["item_id"]] = r
raw = list(raw_by_id.values())
seen = len(raw)

# --- Step 3: IP filter first
ip_log, after_ip = [], []
for r in raw:
    hit = next(((reason, rx.search(r["title"]).group(0)) for reason, rx in IP_RE if rx.search(r["title"])), None)
    if hit:
        ip_log.append({"item_id": r["item_id"], "search_category": r["search_category"], "stage": "IP filter",
                       "reason": hit[0], "matched_text": hit[1], "title": r["title"], "product_url": r["product_url"]})
    else:
        after_ip.append(r)

# --- scope filter (compliance exclusions from the brief)
after_scope = []
for r in after_ip:
    hit = next(((reason, rx.search(r["title"]).group(0)) for reason, rx in SCOPE_RE if rx.search(r["title"])), None)
    if hit:
        ip_log.append({"item_id": r["item_id"], "search_category": r["search_category"], "stage": "Out of scope",
                       "reason": hit[0], "matched_text": hit[1], "title": r["title"], "product_url": r["product_url"]})
    else:
        after_scope.append(r)

with open("03_ip_filter_log.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["item_id", "search_category", "stage", "reason", "matched_text", "title", "product_url"])
    w.writeheader()
    w.writerows(ip_log)

# --- relevance filter
relevant, not_relevant = [], []
for r in after_scope:
    cat = classify(r["title"])
    if cat is None:
        not_relevant.append(r)
    else:
        r["search_category_original"] = r["search_category"]
        r["search_category"] = cat
        relevant.append(r)
os.makedirs("02_clean", exist_ok=True)
with open("02_clean/not_relevant.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["item_id", "search_category", "units_sold", "title", "product_url"], extrasaction="ignore")
    w.writeheader()
    w.writerows(not_relevant)
after_relevance = relevant

# --- Step 4a: clean
price_counts = Counter(r["price"] for r in after_relevance)
clean = []
for r in after_relevance:
    price = to_float(r["price"])
    rating = to_float(r["rating"])
    sold = sold_number(r["units_sold"])
    # A very low price shared by many unrelated listings is a "welcome deal" teaser, not the real price.
    reliable = not (price is None or price < 0.5 or (price <= 1.5 and price_counts[r["price"]] >= 8))
    clean.append({
        "search_category": r["search_category"], "item_id": r["item_id"], "title": r["title"],
        "price_eur": price, "original_price_eur": to_float(r["original_price"]), "currency": r["currency"],
        "price_reliable": reliable, "rating": rating, "units_sold": sold,
        "n_search_appearances": len([q for q in r["search_queries"].split(";") if q]),
        "search_queries": r["search_queries"], "product_url": r["product_url"], "image_url": r.get("image_url", ""),
        "collected_on": r["collected_on"], "design_key": design_key(r["title"]),
        "in_bestmatch": bool(r.get("in_bestmatch")),
    })

os.makedirs("02_clean", exist_ok=True)
with open("02_clean/aliexpress_clean.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(clean[0].keys()))
    w.writeheader()
    w.writerows(clean)

# --- Step 4b: one listing per design (keep the best seller)
clean.sort(key=lambda x: (x["units_sold"], x["rating"] or 0), reverse=True)
unique, keys = [], set()
for c in clean:
    k = (c["search_category"], c["design_key"])
    if k in keys:
        continue
    keys.add(k)
    unique.append(c)

# --- Step 4c: score
max_log = math.log10(max(c["units_sold"] for c in unique if c["units_sold"] > 0))
for c in unique:
    c["demand_score"] = round(math.log10(c["units_sold"]) / max_log * 100, 1) if c["units_sold"] > 0 else 0
    c["quality_score"] = round(min(100, max(0, ((c["rating"] or 4.5) - 3.5) / 1.5 * 100)), 1)
    c["visibility_bonus"] = min(3, max(0, c["n_search_appearances"] - 1)) * 2
    c["relevance_bonus"] = 10 if c["in_bestmatch"] else 0   # Best Match order = AliExpress's own relevance ranking
    c["candidate_score"] = round(0.6 * c["demand_score"] + 0.4 * c["quality_score"] + c["visibility_bonus"] + c["relevance_bonus"], 1)

# --- Step 4d: minimum bar, relaxed step by step only where a category is short
TIERS = [(200, 4.6), (100, 4.6), (100, 4.5), (50, 4.5)]
by_cat = defaultdict(list)
for c in unique:
    by_cat[c["search_category"]].append(c)

short, lines = [], []
stage_counts = {}
for cat, quota in QUOTA.items():
    need = math.ceil(quota * BUFFER)
    pool = [c for c in by_cat.get(cat, []) if c["price_reliable"]]
    strict = [c for c in pool if c["units_sold"] >= 200 and (c["rating"] or 0) >= 4.6]
    chosen, bar = [], TIERS[0]
    for bar in TIERS:
        ok = [c for c in pool if c["units_sold"] >= bar[0] and (c["rating"] or 0) >= bar[1]]
        chosen = sorted(ok, key=lambda x: x["candidate_score"], reverse=True)[:need]
        if len(chosen) >= need:
            break
    for i, c in enumerate(chosen, 1):
        short.append(dict(c, rank_in_category=i, priority="core" if i <= quota else "backup",
                          bar_used=">= %d sold, >= %.1f stars" % bar))
    stage_counts[cat] = (len(pool), len(strict), len(chosen), bar)
    lines.append("%s: quota %d, need %d, unique designs %d, pass strict bar %d, shortlisted %d (bar used: %d+ sold, %.1f+ stars)"
                 % (cat, quota, need, len(pool), len(strict), len(chosen), bar[0], bar[1]))

os.makedirs("04_shortlist", exist_ok=True)
cols = ["search_category", "priority", "rank_in_category", "candidate_score", "title", "price_eur", "price_reliable",
        "rating", "units_sold", "demand_score", "quality_score", "bar_used", "item_id", "product_url", "image_url"]
with open("04_shortlist/candidate_shortlist.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(short)

with open("04_shortlist/longlist_top30_per_category.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols[:1] + cols[3:], extrasaction="ignore")
    w.writeheader()
    for cat in QUOTA:
        ok = [c for c in by_cat.get(cat, []) if c["price_reliable"] and c["units_sold"] >= 100 and (c["rating"] or 0) >= 4.5]
        for c in sorted(ok, key=lambda x: x["candidate_score"], reverse=True)[:30]:
            w.writerow(dict(c, bar_used=""))

ip_n = sum(1 for x in ip_log if x["stage"] == "IP filter")
scope_n = sum(1 for x in ip_log if x["stage"] == "Out of scope")
summary = [
    "Seen (unique listings): %d" % seen,
    "Dropped by IP filter: %d  -> left %d" % (ip_n, len(after_ip)),
    "Dropped as out of scope: %d  -> left %d" % (scope_n, len(after_scope)),
    "Dropped as not relevant (wrong product type or no couple/gift signal): %d  -> left %d" % (len(not_relevant), len(after_relevance)),
    "Unique designs after de-duplication: %d" % len(unique),
    "Shortlisted: %d" % len(short),
] + lines
ip_reasons = Counter(x["reason"] for x in ip_log)
summary.append("Drop reasons: " + "; ".join("%s %d" % kv for kv in ip_reasons.most_common()))
with open("04_shortlist/shortlist_summary.md", "w", encoding="utf-8") as f:
    f.write("# Round 2 candidate shortlist - how it was built\n\n- " + "\n- ".join(summary) + "\n")
print("\n".join(summary))
