# Cleaning log - Bubu & Dudu research (2026-11-29)

## AliExpress
Loaded 216 rows, 11 columns.

Step 1 - IDs: 17 IDs were in scientific notation; rebuilt all IDs from product_url. Unique IDs now: 216 of 216.

Step 2 - Numbers: converted units_sold, prices and rating to numbers. 21 units_sold values were '+' ranges (e.g. 1,000+) -> kept the minimum and flagged.

Step 3 - Prices: 25 listings show exactly PHP 72.62 (a platform promo price). Flagged as unreliable; their EUR price is left blank until checked.

Step 4 - Ratings: 87 listings have no rating shown. Left blank (NaN) and flagged with has_rating=False.

Step 5 - Currency: converted PHP to EUR at 70.0 PHP = 1 EUR. Added discount_pct where an original price exists.

Step 6a - Off-topic: removed ITEM-0054 (a pig character called 'Dudu', not Bubu & Dudu).

Step 6 - Categories: keychain 56, plush 44, figure_ornament 23, tshirt 18, hoodie_sweatshirt 13, mug_cup 13, other 6, fridge_magnet 6, socks 6, phone_case 5, pajamas 5, stickers 4, mousepad 4, blanket 3, slippers 2, night_light 2, floor_mat 2, pillow_cushion 2, pillow_cover 1. Christmas titles: 21. Titles claiming genuine/official/original: 16 (a seller claim, not proof).

Step 7 - Checks passed (unique IDs, all 10+ sold, every reliable price converted). Saved 215 rows.


## Amazon.de
Loaded 23 rows.

Removed off-topic: B00U7EB5T4 (Rudolph Schaffer 'Dudu' soft toy - a different brand/character). 22 rows left.

Converted prices to EUR (13 of 22 have a price shown), numbers to numeric, flagged 4 slow-dispatch listings and 6 sponsored ads. Categories: figure_ornament 6, plush 5, tshirt 3, stickers 2, stationery 2, pillow_cover 1, night_light 1, hoodie_sweatshirt 1, keychain 1.
