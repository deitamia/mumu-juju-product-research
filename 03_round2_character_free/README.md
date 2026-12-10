# Round 2: character-free products (2 Dec 2026)

**Question:** which character-free couple gifts can replace the round-1 catalogue?

**Outcome:** 50 products passed every check (target was 55 to 70; the bar was not lowered). One was dropped after the import because it could not be pushed to the shop, which leaves 49 in [`results/round2_final_list.csv`](results/round2_final_list.csv). Two more were later put on hold (a metal-content concern and a duplicate design).

## Files

| File | What it is |
|---|---|
| [`results/round2_final_list.csv`](results/round2_final_list.csv) | The 49 products with price, costs, profit, delivery, seller code and compliance flags |
| [`results/round2_dropped.csv`](results/round2_dropped.csv) | The checked candidates that were dropped, each with its reason; 13 are marked as possible add-on items |
| [`results/pricing_all_candidates.csv`](results/pricing_all_candidates.csv) | The pricing model applied to all 81 hand-picked candidates |
| [`results/image_check_log.csv`](results/image_check_log.csv) | The image decision for each of the 81 candidates |
| [`results/amazon_de_demand_summary.csv`](results/amazon_de_demand_summary.csv) | Amazon.de price ranges per category (25th percentile, median, 75th percentile) |
| [`data_dictionary.md`](data_dictionary.md) | What was collected and the known data issues |
| [`scripts/`](scripts/) | `r2_filter_shortlist.py`, `r2_amazon_demand.py`, `r2_pricing.py`, `r2_final_list.py` (plain Python, no extra libraries) |

The raw exports and the full filter log (2,650 dropped listings) are not included. After the import, all 1,193 photos of the 50 products were checked and a few photos showing other brands were removed.

## Method, in order
1. **Collect.** AliExpress (ship-to Bulgaria, EUR): 35 search terms sorted by orders + 49 terms in "best match" order, 2 pages each = 7,217 unique listings. Amazon.de (delivery to Berlin, EUR): 11 German search terms, 2 pages each = 1,063 results.
2. **IP filter first.** 780 listings dropped because the title names a character, franchise, brand, celebrity, or uses a claim word such as "official" or "original".
3. **Out of scope.** 1,870 dropped: batteries/plug, cosmetics, food, children's clothing, knives, personalised items, real flowers, bulk packs, health claims, adult items, empty packaging.
4. **Relevance.** 2,715 dropped because they are not one of our product types or carry no couple/gift signal. This step was added after the first run: "sort by orders" returns AliExpress's biggest sellers even when they are unrelated to the search.
5. **Shortlist by hand.** From the top 30 per category (score = demand + rating + relevance bonus) the analyst picked 81 candidates by reading the titles. Bar: 200+ sold and 4.6+ stars; 18 candidates below that bar were kept in thin categories (mugs, hoodies) and are marked in the `bar_note` column.
6. **Image check.** 11 of 81 dropped for look-alike risk (see log).
7. **Product page check** (70 pages, opened one by one): price, shipping, delivery window to Bulgaria, seller.
8. **Pricing** with the round-1 model. Kept only profit after ads of 2.50 EUR or more, delivery within 30 days, seller feedback 90%+ where known.
9. **Own titles and descriptions**, then QA: blocked-word list run again on our texts, no duplicates, URL format, profit floor. Result: no problems.

## Numbers
| Stage | Listings |
|---|---|
| Seen on AliExpress | 7,217 |
| After IP filter | 6,437 |
| After out-of-scope rules | 4,567 |
| After relevance check | 1,852 (1,712 unique designs) |
| Hand-picked for checks | 81 |
| After image check | 70 |
| After page check + pricing | **50** |

Final list by store category (after dropping R2-P34): Plush 13, Couple Jewelry 12, Home & Gifts 10, Couple Clothing 8, Valentine's Gifts 4, Mugs & Cups 2, Keychains & Charms 0.
Prices 11.99–55.99 EUR; profit after ads 2.54–23.49 EUR, average 9.56 EUR (all estimates, see below).

## Assumptions (all in `scripts/r2_pricing.py`)
- Markup: ×3 if cost under 5 EUR, ×2.5 under 15 EUR, ×2 above; rounded up to x.99.
- Free shipping to Bulgaria only for items of 9.40 EUR or more (seen on the product pages; it was 9.33 in round 1). Below that: **2.00 EUR, an estimate**, not verified at checkout.
- Independent sellers: their own shipping fee as shown on the page.
- Payment fee 3% + 0.30 EUR (**estimate**). Ad cost 3.00 EUR per order (**estimate**). Not VAT-registered.
- **Analyst adjustment, to be confirmed by Mia:** the 12 jewellery sets are priced at 14.99 EUR (Amazon.de median for partner jewellery is 14.92) instead of cost × 3, because cost × 3 could not carry the ad cost.

## Limitations (read before relying on the list)
- **Prices are a snapshot of 2 Dec 2026, during the Cyber Monday sale** (ends 4 Dec). Costs will be higher after the sale; recheck before launch.
- **The cost used is the price of the default variant** on the product page. Other sizes or colours can cost more.
- **Images:** only the main image of each candidate was looked at. Variant images were not checked one by one. Look at every product's full gallery before publishing.
- **The IP check is a best effort.** It catches well-known characters and brands; it cannot rule out a small designer's protected work.
- **Delivery windows are what AliExpress showed on 2 Dec for Bulgaria.** The "order by" date assumes the same speed in January–February; Chinese New Year (6 Feb 2027) usually slows suppliers down. Other EU countries were not checked.
- **Seller feedback** was only read for 14 sellers; for the others it is marked "not collected". Store age and "max 1 per shopper" limits were not found on the pages.
- **28 of 50 prices are above the upper Amazon.de range** (75th percentile) for their category. The model's markup may be too high for plush and home items; consider lower prices or bundles.
- **Sales figures** on AliExpress are often combined across several sellers of the same design; the seller we picked may have sold far fewer.
- **Keychains:** none passed. All six that survived the image check fail only because of the 3.00 EUR ad cost; they are listed in the Dropped file as add-on candidates.
- **Mugs:** only 2. Most couple mugs ship in 32–50 days or cost 7–10 EUR to ship.
- **Compliance is flagged, not solved:** plush needs CE + EN 71 proof and an age warning; jewellery needs a nickel/lead/cadmium test report; textiles need a fibre label; mugs need a food-contact declaration. None of these documents has been requested from suppliers yet.
- US and Philippines were not checked in this round.
- The second AliExpress pass triggered a "slide to verify" bot check once; Mia solved it. Product pages were then opened slowly, one at a time, with no further check.
