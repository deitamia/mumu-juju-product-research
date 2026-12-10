# Delivery times by country (3 Dec 2026)

**Question:** which shop products can be delivered to Germany, the United States and the Philippines, and how long does it take?

**Method:** the delivery box on each supplier page was read once per country on 3 Dec 2026. [`analyse_delivery.py`](analyse_delivery.py) turns the text ("Delivery: Dec 08 - 11") into days counted from the reading date.

**Result** ([`delivery_by_country.csv`](delivery_by_country.csv), 101 products x 3 countries = 303 rows):

| Country | Available | Not available | Median delivery window |
|---|---|---|---|
| Germany | 87 | 14 | 5 to 9 days |
| Philippines | 85 | 16 | 8 to 12 days |
| United States | 100 | 1 | 10 to 17 days |

**What was done with it:** products that cannot be delivered to a country are blocked for that country in the shop, and the delivery times shown to customers come from these readings. See [`../06_shop_build/`](../06_shop_build/).

**Limits:** one reading on one day, during a sale period. Other EU and Asian countries were only sampled with 8 products each (France, Spain, Japan, Romania, Italy, Singapore); those samples are not included here.
