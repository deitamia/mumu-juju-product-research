# Round 3: more character-free products (2 Dec 2026)

**Question:** can each of nine categories be filled with 10 new products (90 in total) without lowering the bar?

**Outcome:** 56 products passed every check. Where a category has fewer than 10, the checks left no more. After the import, a check of all 1,018 photos (variant photos included) removed two more: one showed another brand's tag, one looked like a known cartoon couple. [`results/round3_final_list.csv`](results/round3_final_list.csv) holds the remaining 54.

## Result by category (54 products)

| Category | Products |
|---|---|
| Home & Gifts | 10 |
| Couple Clothing | 9 |
| Couple Jewelry | 7 |
| Valentine's Gifts | 7 |
| Couple Figurines & Keepsakes | 5 |
| Keychains & Charms | 5 (add-on items) |
| Mugs & Cups | 4 |
| Christmas Gifts | 4 |
| Plush | 3 |

## Files

| File | What it is |
|---|---|
| [`results/round3_final_list.csv`](results/round3_final_list.csv) | The 54 products with price, costs, profit, delivery, seller code and compliance flags |
| [`results/round3_dropped.csv`](results/round3_dropped.csv) | The checked candidates that were dropped, each with its reason |
| [`results/search_page_log.csv`](results/search_page_log.csv) | Every search page read: term, page, listings read, new listings |
| [`scripts/`](scripts/) | `r3_filter_shortlist.py` and `r3_final_list.py` (plain Python) |

The raw search data and the full filter log are not included.

## Method
1. **Collect.** 98 AliExpress search pages (ship-to Bulgaria, EUR), opened one at a time, in "best match" order: 3,808 unique listings. New search terms compared with round 2: shorts, swimwear, bathrobes, caps, passport holders, umbrellas, aprons, towels, card games, coupons, figurines, statues, music boxes, photo frames, Christmas items.
2. **Name filter first.** 300+ listings dropped for a character, franchise, brand, celebrity or claim word. The round-2 list was reused and extended with names seen in this data.
3. **Out of scope.** About 1,300 dropped: personalised/custom items (the largest group), children's items, batteries/plug, bulk packs, cosmetics, food, adult items, phone-model cases, watches.
4. **Relevance.** The search term decides the category, then the title must confirm the product type and carry a couple/gift signal. Products already in the shop and round-2 rejects were excluded.
5. **Longlist and hand review.** Top 30 per category by demand and rating; bar relaxed step by step from 200 sold / 4.6 stars to 10 sold / 4.3 stars only where a category was short. 104 candidates hand-picked.
6. **Product-page check** of all 104 (+1): price, shipping, delivery window to Bulgaria, seller, main photo.
7. **Image check** of the main photo of the 82 candidates with standard delivery: 8 removed for look-alike risk or because the page showed custom/personalised.
8. **Pricing** with the round-2 model; kept only profit after ads of 2.50 EUR or more and delivery within 30 days.
9. **Own titles and descriptions** for every product.

## Assumptions
- Markup ×3 below 5 EUR cost, ×2.5 below 15 EUR, ×2 above; rounded up to x.99.
- Free AliExpress shipping from 9.43 EUR (seen on the pages on 2 Dec). Below that: **2.00 EUR, an estimate**.
- Payment fee 3% + 0.30 EUR and ad cost 3.00 EUR per order: **estimates**. Not VAT-registered.
- Jewellery (and the two necklace gift boxes) priced at no less than 14.99 EUR, as in round 2.
- **Keychains are add-on items (Mia's decision):** no own ad budget, so they are kept on profit *before* ads of 2.50 EUR or more. Their "profit after ads" column is low or zero on purpose.

## Limitations (read before relying on the list)
- **56, not 90.** Plush, mugs, Christmas and figurines are thin. Main reasons: independent sellers (most mugs, robes, some figurines) charge their own shipping or deliver in 32–62 days; cheap Christmas and Valentine items cannot carry the 3 EUR ad cost; many plush listings are characters.
- **Christmas items cannot arrive for Christmas 2026** (delivery 17–23 days, shop not open). They are for next season or as winter items.
- **Prices are a snapshot of 2 Dec 2026, during the sale period.** The cost is the price of the default variant; other sizes or colours can cost more. Recheck before launch.
- **Some prices are high for the product** (for example the giant bear at 109.99 and the swan set at 79.99) because the model doubles a high cost. Compare with Amazon.de before publishing.
- **Images:** only the main photo of each product was checked. Look at every product's full gallery and every variant photo after import, as was done in round 2.
- **The name and image check is a best effort.** It cannot rule out a small designer's protected work.
- **Low sales on a few products:** 9 of the 56 have fewer than 50 units sold (marked in the `units_sold` column); they were kept only in thin categories.
- **Seller feedback percentage was not collected.** Delivery windows are what AliExpress showed for Bulgaria on 2 Dec; other countries were not checked.
- **Independent sellers:** 24 candidates had no standard delivery line. Nine were re-read: one or two had free shipping, but every one showed delivery of 32 days or more, so the whole group was dropped without re-reading the rest.
- **Compliance is flagged, not solved** (same as round 2): plush needs CE + EN 71 proof and an age warning; jewellery a metal test report; textiles a fibre label; mugs a food-contact declaration.
- AliExpress showed its "slide to verify" check once (after 88 search pages); Mia solved it. No further check appeared.
- Amazon.de demand was not collected again in round 3; the round-2 price ranges still apply.
