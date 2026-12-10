# Raw data – Sweet Pair research round 2 (character-free products)

Collected on 2026-12-02 (local time, just after midnight) from Mia's Chrome browser. These files are RAW: nothing was filtered or changed after export. Cleaning and filtering happen in `scripts/`.

## aliexpress_supplier_raw.csv (supplier side – what we would pay)
- Settings: ship-to **Bulgaria**, currency **EUR**, language English (changed from Philippines / PHP with Mia's OK).
- 35 search terms × 2 result pages, sorted by **Orders**. 70 pages read; **3,252 unique listings** seen and all kept.
- Search terms by category:
  - Couple plush: bear plush couple, couple teddy bear, panda plush pair, bunny plush couple, cat plush couple, hugging plush couple magnet
  - Keychains & charms: couple keychain, matching keychain, magnetic couple keychain, heart keychain pair, couple keyring gift
  - Mugs & cups: couple mug set, matching mugs, his and hers cups, ceramic couple cups, couple cup gift box
  - Matching couple clothing: couple hoodie, matching couple pajamas, couple socks, couple sweatshirt, matching couple t shirt
  - Couple jewelry: matching couple bracelet, couple necklace, couple rings set, magnetic bracelet couple, sun moon couple necklace
  - Cozy home & gifts: couple pillowcase, couple blanket, heart cushion, couple decor, couple slippers home
  - Valentine gift sets: valentine gift box, valentine gift set for her, gift box for him, valentines day gift couple

| Column | Meaning |
|---|---|
| search_queries | Which searches the listing appeared in (more searches = more visible) |
| item_id | AliExpress product ID |
| price | Lowest price shown on the search card, EUR, for delivery to Bulgaria |
| original_price | "Before discount" price, if shown |
| rating | Star rating (blank = not shown, usually too few reviews) |
| units_sold | Units sold as shown ("1,000+ sold" = at least 1,000) |
| title | Supplier's listing title (never used as our own title) |
| product_url | Link to the listing |
| source / currency / collected_on | AliExpress / EUR / date |
| search_category | The category of the first search the listing appeared in (the scripts re-assign it from the title) |
| image_url | Main image shown on the search card |

## amazon_de_demand_raw.csv (demand side – what customers already pay in Germany)
- Settings: delivery to **Berlin 10115**, currency **EUR** (prices include German VAT), site language English, not signed in.
- 11 German search terms × 2 pages: Pärchen Geschenk, Partner Tasse, Pärchen Pullover, Partnerarmband, Kuscheltier Pärchen, Valentinstag Geschenk für sie, Valentinstag Geschenk für ihn, Pärchen Schlüsselanhänger, Partner Schlafanzug, Pärchen Kette, Valentinstag Geschenkset.
- 22 pages read; **1,063 unique results**, all kept in the raw file (books and items without a price are removed in cleaning).

| Column | Meaning |
|---|---|
| asin | Amazon product ID |
| price | Price incl. VAT, EUR |
| rating / review_count | Stars and number of ratings as shown |
| bought_past_month | Amazon's "X+ bought in past month" badge, if shown |
| sponsored | Y = only seen as a paid ad placement |

## Known data issues
- **"Sort by orders" brings in unrelated best-sellers** (razors, cable clips…). Of 3,252 listings only a few hundred are on-topic; the relevance step in `scripts/r2_filter_shortlist.py` removes the rest and logs them in `02_clean/not_relevant.csv`.
- **Second pass incomplete.** A second AliExpress pass in the default "Best Match" order (more on-topic) was started for 49 search terms. AliExpress showed a "drag the slider to verify" bot check after 30 of 98 pages (15 terms: all plush and keychain terms, four mug terms). Collection was stopped there. Those 1,323 listings are held in the browser (localStorage key `sp_r2_bestmatch` on aliexpress.com) and are **not yet in this folder**; Chrome blocked the second file download.
- The search-page log (results per page) could not be downloaded for the same reason; not every first-pass page returned the full 60 results.
- Prices are a snapshot during the Cyber Monday sale (ends 4 Dec 2026); they will change.
- Shipping cost and delivery time to Bulgaria are NOT in this data; they come from the product-page check (step 5).
- Titles in the Amazon file are Amazon's English translations of German listings.
