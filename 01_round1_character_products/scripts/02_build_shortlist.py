"""
Bubu & Dudu research - STEP 3: BUILD THE CANDIDATE SHORTLIST
Goal: store needs >= 55 unique products. We check ~1.5x that (about 80 candidates)
because some will fail the shipping / quality check on the product page.

Input : aliexpress_supplier_clean.csv  (from clean_data.py)
Output: candidate_shortlist.csv, shortlist_summary.md
"""
import math
import re
import pandas as pd

STORE_TARGET = 55
BUFFER = 1.5

# Product mix for the store (follows the sales data, but spread across categories)
STORE_MIX = {             # products in the final store
    "plush": 19,
    "keychain": 14,
    "figure_ornament": 6,
    "mug_cup": 5,
    "clothing": 6,        # tshirt + hoodie_sweatshirt + pajamas
    "home_other": 5,      # everything else (magnets, slippers, night light, mats, pillows...)
}
assert sum(STORE_MIX.values()) == STORE_TARGET

CLOTHING = {"tshirt", "hoodie_sweatshirt", "pajamas"}
MAIN = {"plush", "keychain", "figure_ornament", "mug_cup"}
EXCLUDE = {"phone_case"}  # dozens of phone models = sizing problem, poor fit for a gift store


def group_of(cat):
    if cat in MAIN:
        return cat
    if cat in CLOTHING:
        return "clothing"
    return "home_other"


STOP = {"bubu", "dudu", "yier", "cute", "kawaii", "and", "the", "for", "new", "panda", "bear",
        "a", "of", "with", "super", "lovely", "cartoon", "hot", "pcs", "pc", "anime"}


def design_key(title):
    """Rough 'same design' key: the first 5 meaningful words of the title."""
    t = re.sub(r"[^a-z ]", " ", str(title).lower())
    words = [w for w in t.split() if w not in STOP and len(w) > 1]
    return " ".join(words[:5])


df = pd.read_csv("aliexpress_supplier_clean.csv", dtype={"item_id": str})
log = [f"Start: {len(df)} clean listings."]

# 1) Only listings with a trustworthy price
df = df[df["price_reliable"]].copy()
log.append(f"Reliable price only: {len(df)}.")

# 2) Drop categories that don't fit the store
df = df[~df["category"].isin(EXCLUDE)].copy()
log.append(f"Excluded {sorted(EXCLUDE)} (too many phone models to stock): {len(df)} left.")

# 3) One listing per design (same product from several sellers -> keep the best-selling one)
df["design_key"] = df["title"].apply(design_key)
df = df.sort_values(["units_sold", "rating"], ascending=False)
before = len(df)
df = df.drop_duplicates("design_key", keep="first").copy()
log.append(f"Duplicate designs removed: {before - len(df)} -> {len(df)} unique designs.")

# 4) Quality/demand score (0-100) used to rank inside each category
#    - demand: units sold on a log scale (1,000 sold is not 10x better than 100 for our purpose)
#    - quality: star rating; listings with no rating get a neutral 4.5
#    - tiny bonus if it appeared in several searches (more visible on AliExpress)
max_log = math.log10(df["units_sold"].max())
df["demand_score"] = (df["units_sold"].apply(math.log10) / max_log * 100).round(1)
df["quality_score"] = ((df["rating"].fillna(4.5) - 3.5) / 1.5 * 100).clip(0, 100).round(1)
df["visibility_bonus"] = ((df["n_search_appearances"] - 1).clip(0, 3) * 2)
df["candidate_score"] = (0.6 * df["demand_score"] + 0.4 * df["quality_score"] + df["visibility_bonus"]).round(1)

# 5) Minimum bar, relaxed step by step only if a category doesn't have enough
df["mix_group"] = df["category"].apply(group_of)
TIERS = [  # (min units sold, min rating) ; rating NaN allowed only in tier 1-2
    (50, 4.5), (30, 4.3), (10, 4.0)
]
picked = []
for group, n_store in STORE_MIX.items():
    need = math.ceil(n_store * BUFFER)
    pool = df[df["mix_group"] == group]
    chosen = pd.DataFrame()
    for min_sold, min_rating in TIERS:
        ok = pool[(pool["units_sold"] >= min_sold) & ((pool["rating"] >= min_rating) | pool["rating"].isna())]
        chosen = ok.sort_values("candidate_score", ascending=False).head(need)
        if len(chosen) >= need:
            break
    chosen = chosen.assign(bar_used=f">= {min_sold} sold, >= {min_rating} stars (or unrated)")
    chosen["rank_in_group"] = range(1, len(chosen) + 1)
    chosen["priority"] = ["core" if r <= n_store else "backup" for r in chosen["rank_in_group"]]
    picked.append(chosen)
    log.append(f"{group}: store needs {n_store}, shortlisted {len(chosen)} of {len(pool)} designs (bar: {min_sold}+ sold, {min_rating}+ stars).")

short = pd.concat(picked)
cols = ["mix_group", "priority", "rank_in_group", "candidate_score", "category", "title", "price_eur",
        "rating", "units_sold", "is_christmas", "claims_official", "demand_score", "quality_score",
        "bar_used", "item_id", "product_url",
        # empty columns we fill in during the next step (product page check)
        ]
short = short[cols]
for c in ["ship_cost_to_BG_eur", "delivery_days_to_BG", "ships_from", "variant_price_eur",
          "page_reviews_note", "check_status"]:
    short[c] = ""
short.to_csv("candidate_shortlist.csv", index=False, encoding="utf-8-sig")
log.append(f"TOTAL shortlisted: {len(short)} candidates ({(short.priority == 'core').sum()} core + {(short.priority == 'backup').sum()} backup) for a {STORE_TARGET}-product store.")

with open("shortlist_summary.md", "w", encoding="utf-8") as f:
    f.write("# Candidate shortlist - how it was built (2026-11-29)\n\n- " + "\n- ".join(log) + "\n")
print("\n".join(log))
