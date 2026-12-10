# Round 1: character merchandise (29 to 30 Nov 2026)

**Question:** which Bubu & Dudu products have proven demand, good ratings and enough margin for a store of at least 55 products?

**Outcome:** 68 products approved, 64 left after the final inspection. None was published, because no seller could show a licence (see [`../02_licence_check/`](../02_licence_check/)).

## Steps and files

| Step | File | What it does |
|---|---|---|
| Collect | [`data_dictionary.md`](data_dictionary.md) | 602 AliExpress listings seen, 216 kept (title match and 10+ sold); 327 Amazon.de results seen, 23 kept |
| Clean | [`scripts/01_clean_data.py`](scripts/01_clean_data.py), [`cleaning_log.md`](cleaning_log.md) | Rebuilds 17 broken IDs, converts prices and units sold, flags 25 promo prices and 87 missing ratings; 215 rows left |
| Shortlist | [`scripts/02_build_shortlist.py`](scripts/02_build_shortlist.py), [`shortlist_summary.md`](shortlist_summary.md) | 158 unique designs, 84 candidates (55 core + 29 backup) with a demand and quality score per category |
| Page check and pricing | [`scripts/03_build_workbook.py`](scripts/03_build_workbook.py), [`scripts/04_build_workbook_v2.py`](scripts/04_build_workbook_v2.py) | Adds real price, shipping and delivery to Bulgaria; builds the pricing and profit model |
| Final list | [`scripts/05_build_final_list.py`](scripts/05_build_final_list.py), [`06`](scripts/06_build_catalog.py), [`07`](scripts/07_build_sources.py) | Applies the keep / add-on / backup / exclude decisions, each with a written reason |
| Final inspection | [`scripts/08_build_inspection.py`](scripts/08_build_inspection.py) | Re-checks every product page and rates supplier risk (products per seller, feedback percentage) |

Data: [`data/`](data/) holds the cleaned supplier listings, the cleaned Amazon.de listings and the candidate shortlist, with links removed.

## Findings

- Search-page prices were welcome-deal prices; the real price shipped to Bulgaria was about 1.66 times higher (measured on 69 products).
- Many items ship free only on orders over 9.33 EUR, so 9 cheap products were marked as add-on or bundle items.
- At 3 EUR ad cost per order 80 of 84 candidates were profitable; at 10 EUR only 47.
- Supplier concentration: one seller with 90.1% positive feedback supplied 6 products and was rated high risk.
- 10 of the 64 products could not be shipped to the EU and 3 could not be shipped to the Philippines, which led to per-market rules.

The Excel workbook these scripts produced is not included.
