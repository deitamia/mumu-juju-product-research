"""
Bubu & Dudu dropshipping research - STEP 2: DATA CLEANING
Author: Mia Deita (with Claude), 2026-11-29

Input  (raw, never edited):
    aliexpress_supplier_raw_from_sheet.csv   - AliExpress supplier listings (exported from Google Sheet)
    amazon_de_demand_raw.csv                 - Amazon.de competitor listings
Output:
    aliexpress_supplier_clean.csv
    amazon_de_demand_clean.csv
    cleaning_log.md                          - what each step changed (for transparency)

Run:  python clean_data.py
"""
import re
import pandas as pd

# ---------------------------------------------------------------
# ASSUMPTIONS (change here if they change)
# ---------------------------------------------------------------
PHP_PER_EUR = 70.0          # ~69.8-70.2 PHP per EUR on 2026-11-29 (Revolut/Wise mid-market). Rounded.
PROMO_PRICE_PHP = 72.62     # identical "new shopper" deal price seen on many unrelated listings

log = []                    # collects a line per cleaning step


def to_number(series):
    """'3,000+' -> 3000.0 ; '' -> NaN"""
    s = series.astype(str).str.replace(",", "", regex=False).str.replace("+", "", regex=False).str.strip()
    return pd.to_numeric(s.replace({"": None, "nan": None}), errors="coerce")


# Keyword rules for product categories. ORDER MATTERS: the first rule that matches wins.
# e.g. "Plush Keychain" must become keychain, so keychain is checked before plush.
CATEGORY_RULES = [
    ("slippers",          r"slipper"),
    ("stationery",        r"tagebuch|stationery|schreibwaren|briefpapier"),
    ("pajamas",           r"pajama|pyjama|sleepwear(?!.*keychain)"),
    ("hoodie_sweatshirt", r"hoodie|sweatshirt|pullover|sweater"),
    ("tshirt",            r"t-?shirt|tshirt|\btees?\b|camiseta|\btop\b|tops\b|clothes|clothing"),
    ("socks",             r"socks|stocking"),
    ("blanket",           r"blanket"),
    ("pillow_cover",      r"pillow ?cover|pillowcase|cushion cover"),
    ("keychain",          r"key ?chain|keyring|key ring|key fob|pendant|bag charm|phone charm"),
    ("plush",             r"plush|stuffed|cuddly|plushie"),
    ("pillow_cushion",    r"pillow|cushion|seatbelt|shoulder pad|wrist pad"),
    ("mug_cup",           r"\bmug|\bcups?\b|tumbler|water bottle"),
    ("fridge_magnet",     r"fridge magnet|refrigerator magnet"),
    ("stickers",          r"sticker|decal"),
    ("phone_case",        r"phone case|case for iphone|\bcase\b"),
    ("mousepad",          r"mouse ?pad|deskmat|desk mat|mouse mat"),
    ("night_light",       r"night ?light|lamp"),
    ("floor_mat",         r"floor mat|doormat|\brug"),
    ("figure_ornament",   r"figure|figurine|blind box|ornament|miniature|resin|bobble|wobble|doll|decorations"),
]


def categorize(title):
    t = str(title).lower()
    for name, pattern in CATEGORY_RULES:
        if re.search(pattern, t):
            return name
    return "other"


CHRISTMAS_RE = r"christmas|xmas|navidad|santa|holiday|weihnacht"
LICENSE_CLAIM_RE = r"genuine|official|original"

# ===============================================================
# A) ALIEXPRESS (supplier side)
# ===============================================================
ali = pd.read_csv("aliexpress_supplier_raw_from_sheet.csv", dtype=str, keep_default_na=False)
log.append(f"## AliExpress\nLoaded {len(ali)} rows, {ali.shape[1]} columns.")

# STEP 1 - Fix product IDs broken by scientific notation (1.00501E+15)
broken = ali["item_id"].str.contains("E+", regex=False).sum()
ali["item_id"] = ali["product_url"].str.extract(r"item/(\d+)\.html", expand=False)
log.append(f"Step 1 - IDs: {broken} IDs were in scientific notation; rebuilt all IDs from product_url. "
           f"Unique IDs now: {ali['item_id'].nunique()} of {len(ali)}.")

# STEP 2 - Text numbers -> real numbers
ali["sold_is_lower_bound"] = ali["units_sold"].str.contains(r"\+", regex=True)
ali["units_sold"] = to_number(ali["units_sold"])
ali["price_php"] = to_number(ali["price_php"])
ali["original_price_php"] = to_number(ali["original_price_php"])
ali["rating"] = to_number(ali["rating"])
log.append(f"Step 2 - Numbers: converted units_sold, prices and rating to numbers. "
           f"{ali['sold_is_lower_bound'].sum()} units_sold values were '+' ranges (e.g. 1,000+) -> kept the minimum and flagged.")

# STEP 3 - Promo / welcome-deal prices
ali["promo_price_suspected"] = ali["price_php"].round(2).eq(PROMO_PRICE_PHP)
ali["price_reliable"] = ~ali["promo_price_suspected"]
log.append(f"Step 3 - Prices: {ali['promo_price_suspected'].sum()} listings show exactly PHP {PROMO_PRICE_PHP} "
           f"(a platform promo price). Flagged as unreliable; their EUR price is left blank until checked.")

# STEP 4 - Missing ratings (do NOT fill with 0 or an average)
ali["has_rating"] = ali["rating"].notna()
log.append(f"Step 4 - Ratings: {(~ali['has_rating']).sum()} listings have no rating shown. Left blank (NaN) and flagged with has_rating=False.")

# STEP 5 - Currency PHP -> EUR
ali["price_eur"] = (ali["price_php"] / PHP_PER_EUR).where(ali["price_reliable"]).round(2)
ali["original_price_eur"] = (ali["original_price_php"] / PHP_PER_EUR).round(2)
ali["discount_pct"] = (1 - ali["price_php"] / ali["original_price_php"]).round(3)
log.append(f"Step 5 - Currency: converted PHP to EUR at {PHP_PER_EUR} PHP = 1 EUR. Added discount_pct where an original price exists.")

# STEP 6 - Remove off-topic rows, then categories + flags
OFF_TOPIC_ALI = {"ITEM-0054": "a pig character called 'Dudu', not Bubu & Dudu"}
removed = ali[ali["item_id"].isin(OFF_TOPIC_ALI)]
ali = ali[~ali["item_id"].isin(OFF_TOPIC_ALI)].copy()
log.append("Step 6a - Off-topic: removed " + "; ".join(f"{i} ({OFF_TOPIC_ALI[i]})" for i in removed["item_id"]) + ".")
ali["title"] = ali["title"].str.lstrip("/^ ").str.replace(r"\s+", " ", regex=True).str.strip()
ali["category"] = ali["title"].apply(categorize)
ali["is_christmas"] = ali["title"].str.contains(CHRISTMAS_RE, case=False, regex=True)
ali["claims_official"] = ali["title"].str.contains(LICENSE_CLAIM_RE, case=False, regex=True)
ali["n_search_appearances"] = ali["search_queries"].str.count(";") + 1
log.append("Step 6 - Categories: " + ", ".join(f"{k} {v}" for k, v in ali["category"].value_counts().items())
           + f". Christmas titles: {ali['is_christmas'].sum()}. Titles claiming genuine/official/original: {ali['claims_official'].sum()} (a seller claim, not proof).")

# STEP 7 - Final checks
assert ali["item_id"].notna().all() and ali["item_id"].is_unique, "IDs must be unique"
assert (ali["units_sold"] >= 10).all(), "every row should have 10+ sold"
assert len(ali) == 215, "216 raw rows minus 1 off-topic"
assert ali.loc[ali["price_reliable"], "price_eur"].notna().all()
ali_cols = ["item_id", "category", "title", "price_php", "price_eur", "price_reliable", "promo_price_suspected",
            "original_price_php", "original_price_eur", "discount_pct", "rating", "has_rating",
            "units_sold", "sold_is_lower_bound", "is_christmas", "claims_official",
            "n_search_appearances", "search_queries", "product_url", "collected_on"]
ali = ali[ali_cols].sort_values("units_sold", ascending=False)
ali.to_csv("aliexpress_supplier_clean.csv", index=False, encoding="utf-8-sig")
log.append(f"Step 7 - Checks passed (unique IDs, all 10+ sold, every reliable price converted). Saved {len(ali)} rows.")

# ===============================================================
# B) AMAZON.DE (demand side)
# ===============================================================
amz = pd.read_csv("amazon_de_demand_raw.csv", dtype=str, keep_default_na=False)
log.append(f"\n## Amazon.de\nLoaded {len(amz)} rows.")
OFF_TOPIC_AMZ = {"B00U7EB5T4": "Rudolph Schaffer 'Dudu' soft toy - a different brand/character"}
amz = amz[~amz["asin"].isin(OFF_TOPIC_AMZ)].copy()
log.append("Removed off-topic: " + "; ".join(f"{k} ({v})" for k, v in OFF_TOPIC_AMZ.items()) + f". {len(amz)} rows left.")
amz["price_php"] = to_number(amz["price_php"])
amz["price_eur"] = (amz["price_php"] / PHP_PER_EUR).round(2)
amz["rating"] = to_number(amz["rating"])
amz["review_count"] = to_number(amz["review_count"])
amz["bought_past_month"] = to_number(amz["bought_past_month"])
amz["has_price"] = amz["price_php"].notna()
amz["slow_dispatch"] = amz["dispatch_note"].str.contains("dispatched within", case=False)
amz["sponsored"] = amz["sponsored"].eq("Y")
amz["category"] = amz["title"].apply(categorize)
amz["is_christmas"] = amz["title"].str.contains(CHRISTMAS_RE, case=False, regex=True)
amz = amz[["asin", "category", "title", "price_php", "price_eur", "has_price", "rating", "review_count",
           "bought_past_month", "sponsored", "slow_dispatch", "dispatch_note", "is_christmas",
           "search_queries", "product_url", "collected_on"]]
amz.to_csv("amazon_de_demand_clean.csv", index=False, encoding="utf-8-sig")
log.append(f"Converted prices to EUR ({amz['has_price'].sum()} of {len(amz)} have a price shown), "
           f"numbers to numeric, flagged {amz['slow_dispatch'].sum()} slow-dispatch listings and "
           f"{amz['sponsored'].sum()} sponsored ads. Categories: "
           + ", ".join(f"{k} {v}" for k, v in amz["category"].value_counts().items()) + ".")

with open("cleaning_log.md", "w", encoding="utf-8") as f:
    f.write("# Cleaning log - Bubu & Dudu research (2026-11-29)\n\n" + "\n\n".join(log) + "\n")
print("\n\n".join(log))
