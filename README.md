# Mumu & Juju: product research for a dropshipping gift shop

**Which products should a new online gift shop sell, at what price, and to which countries, when nothing can be bought and tested first?**

Mumu & Juju is a small dropshipping gift shop (plush, couple gifts, jewellery, home gifts) that I am setting up with a partner. It is based in Bulgaria and buys from AliExpress suppliers. Because there is no stock and no product samples, every product had to be chosen from data: demand, ratings, real landed cost, delivery time, competitor prices and legal risk.

This repository is the record of that work: three research rounds, a licence check that changed the direction of the project, a delivery-time analysis for three markets, and the checks that turned the findings into shop rules.

**Status (December 2026):** the shop is built with 101 products and has passed a test order, but ordering is still switched off. There are **no sales yet**, so nothing here claims revenue or conversion results. All profit figures are estimates from the pricing model.

## The result in short

| Round | Question | Listings seen | Products that passed every check |
|---|---|---|---|
| 1 | Which character merchandise sells and is profitable? | 602 | 64 (never published, see the pivot below) |
| 2 | Which character-free couple gifts can replace it? | 7,217 | 50 (49 imported) |
| 3 | Fill nine categories with more character-free products | 3,808 | 56 (54 after a check of all 1,018 photos) |

Round 2 funnel, as an example of how strict the filter was:

| Stage | Listings |
|---|---|
| Seen on AliExpress | 7,217 |
| After the name filter (characters, brands, claim words) | 6,437 |
| After the out-of-scope rules | 4,567 |
| After the relevance check | 1,852 |
| Hand-picked for checks | 81 |
| After the image check | 70 |
| After the product-page check and pricing | **50** |

The target for round 2 was 55 to 70 products. Only 50 passed, and I chose to list fewer rather than lower the bar.

## Key findings

1. **Search-page prices are not real costs.** In round 1 the prices on search pages were first-order "welcome deal" prices. Measured on 69 products, the real product-page price shipped to Bulgaria was about **1.66 times** higher. From then on only product-page prices were used.
2. **Advertising cost decides profitability.** In the round-1 model, 80 of 84 candidates were profitable at 3 EUR of ad cost per order, but only 47 at 10 EUR per order.
3. **Cheap items cannot be sold alone.** Suppliers ship free only above roughly 9.33 to 9.43 EUR, and a 3 EUR ad cost wipes out the margin on small items. In round 2 no keychain passed; in round 3 keychains were kept as add-on items with no ad budget of their own.
4. **The model prices above the market in some categories.** 28 of the 49 round-2 products are priced above the upper Amazon.de range (75th percentile) for their category. This is flagged as a limitation, with lower prices or bundles as the follow-up.
5. **Delivery differs a lot by country.** For 101 products read on 3 Dec 2026: Germany 87 available (median window 5 to 9 days), Philippines 85 available (8 to 12 days), United States 100 available (10 to 17 days). For Bulgaria, the latest delivery date shown was 15 to 23 days out, depending on the product.
6. **Findings became shop rules.** 32 products are blocked for specific countries (not available there, or supplier shipping far above the shop's fee), plush toys are not sent to the US, and 22 cart test cases confirm the rules behave as intended.

## The pivot: why round 1 was never published

Round 1 researched merchandise of a popular cartoon couple (Bubu & Dudu). The data looked good: 64 products passed every commercial check. But no licensed supplier could be found, so I asked the sellers directly. 43 sellers were messaged on 2 Dec 2026; 8 wrote back and **none could show a licence**. The 64 products were never published, and rounds 2 and 3 rebuilt the catalogue from character-free products, with a name filter and an image check added as the first steps of the method.

Details: [`02_licence_check/`](02_licence_check/).

## What is in each folder

| Folder | Contents |
|---|---|
| [`01_round1_character_products/`](01_round1_character_products/) | Data dictionary, cleaning script and log, shortlist, pricing model, final list and final inspection |
| [`02_licence_check/`](02_licence_check/) | The licence question and its result |
| [`03_round2_character_free/`](03_round2_character_free/) | Filter, shortlist, Amazon.de price benchmark, pricing and final-list scripts, with results |
| [`04_round3_character_free/`](04_round3_character_free/) | The same method with wider search terms, plus the photo check |
| [`05_delivery_times/`](05_delivery_times/) | Delivery windows per product for Germany, the United States and the Philippines |
| [`06_shop_build/`](06_shop_build/) | WooCommerce scripts: shipping zones and rates, country blocks, cart tests, margin check, launch checks |

## Method

1. **Collect** supplier listings (AliExpress, ship-to Bulgaria, EUR) and competitor listings (Amazon.de) from search pages.
2. **Clean**: rebuild broken IDs, convert prices and units sold to numbers, flag promo prices and missing ratings, remove off-topic items.
3. **Filter**: name filter for intellectual-property risk first, then out-of-scope rules, then relevance.
4. **Shortlist** by demand and rating per category, then review by hand.
5. **Check each product page**: real price, shipping, delivery window, seller.
6. **Price** with one model: markup by cost tier, payment fee, shipping, ad cost. Keep only products with at least 2.50 EUR profit after ads and delivery within 30 days.
7. **Inspect** the final list again, including photos, and record every dropped product with its reason.

## Tools

- **Python**: `pandas` and `openpyxl` in round 1; standard library only (`csv`, `re`, `json`) in rounds 2 and 3
- **PHP with WP-CLI** on WordPress + WooCommerce for the shop rules and checks
- **Excel** workbook for the round-1 product tracker (not included)

## How this was built

I ran this project with **Claude Code**, Anthropic's AI coding assistant, and I want to be clear about who did what.

- **Claude Code** wrote the scripts, collected the page data in my browser, and did the first-pass shortlisting, image checks and pricing runs.
- **I** set the business question and the rules, reviewed the results at each step, and made the decisions: to judge quality from data instead of samples, the minimum catalogue size, to list fewer products rather than lower the bar, to stop the character products after the licence check, to treat keychains as add-on items, and to block products by country where supplier shipping was too high.

## What was changed for this public copy

The business is real, so commercial details were removed or replaced. The analysis itself is unchanged.

- Seller names are replaced by codes (`Seller 01`, `Seller 02`, ...), the same code in every file.
- AliExpress product numbers are replaced by codes (`ITEM-0001`, ...) and all product links are removed.
- Shop product codes are replaced by research codes (`R2-P01`, `R3-P01`, ...). Shop titles and descriptions are removed.
- Raw search exports, seller messages and business documents are not included.

Because the raw inputs are withheld, the scripts are here to show the method and cannot be re-run from this repository alone. File names inside scripts and logs still use the working names of the time; the brand was called "Sweet Pair" before it became Mumu & Juju.

## Limitations

- Prices are a snapshot of late November and early December 2026, partly during a sale period. Costs must be rechecked before launch.
- Payment fee (3% + 0.30 EUR), ad cost (3 EUR per order) and shipping below the free-shipping line (2 EUR) are estimates.
- Units sold on AliExpress are often combined across sellers of the same design.
- The name and image checks are a best effort; they cannot rule out a small designer's protected work.
- Product safety documents (toy, jewellery, textile, food-contact) are flagged per product but have not been collected from suppliers.
- Each round folder lists its own limitations in full.

## About me

**Mia Deita**, aspiring data analyst (SQL, Python, Excel, Power BI). [LinkedIn](https://www.linkedin.com/in/deitamia) · Other project: [olist-delivery-promise](https://github.com/deitamia/olist-delivery-promise)
