# Raw data – Bubu & Dudu product research
Collected: 2026-11-29 from Mia's Chrome browser. These files are RAW (not cleaned). Cleaning happens in the next step.

## aliexpress_supplier_raw.csv  (supplier side – what we would pay)
Searches (sorted by "Orders"): bubu dudu (pages 1–2), bubu dudu christmas, yier bubu, bubu dudu plush, keychain, mug, hoodie, pajamas, pillow, christmas ornament, socks, blanket.
Kept only listings whose title mentions Bubu/Dudu/Yier AND that have 10+ units sold (proven demand). 602 unique listings were seen; 216 kept.

| Column | Meaning |
|---|---|
| search_queries | Which searches the listing appeared in (more searches = more visible) |
| item_id | AliExpress product ID |
| price_php | Price shown on the search card, in PHP (shown for a Philippines visitor) |
| original_price_php | "Before discount" price, if shown |
| rating | Star rating (blank = not shown, usually too few reviews) |
| units_sold | Units sold as shown ("1,000+" = at least 1,000) |
| title | Listing title (cut at ~110 characters) |
| product_url | Link to the listing |

## amazon_de_demand_raw.csv  (demand side – what customers already pay in Europe)
Searches on Amazon.de: bubu dudu (pages 1–3), + kuscheltier (plush), weihnachten (Christmas), schlüsselanhänger (keychain), tasse (mug), kissen (pillow), figur (figure).
327 unique results seen; 128 were books and removed; only physical products mentioning Bubu/Dudu/Yier kept = 23.

| Column | Meaning |
|---|---|
| asin | Amazon product ID |
| price_php | Price incl. VAT as shown for delivery to the Philippines |
| rating / review_count | Stars and number of ratings |
| bought_past_month | Amazon's "X+ bought in past month" badge, if shown |
| sponsored | Y = paid ad placement |
| dispatch_note | e.g. "dispatched within 3 to 7 months" (slow, made-to-order) |

## Known data issues to fix in cleaning
- 25 AliExpress rows show 72.62 PHP – this looks like a "new shopper" welcome-deal price, not the real price.
- Prices are in PHP; we will convert to EUR (store currency in Bulgaria).
- Shipping cost/time to Bulgaria is NOT in this data yet.
- "Genuine/Official/Original" in AliExpress titles is a seller claim, not proof of a license.
