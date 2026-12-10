# Shop build: turning findings into rules

The shop runs on WordPress + WooCommerce. These scripts are run with WP-CLI (`wp eval-file <script>.php`). They are the part of the build that applies or checks the research findings; the theme, page texts and translations are not included.

| Script | What it does |
|---|---|
| `create_shipping_zones.php` | Creates the delivery zones and the countries the shop sells to |
| `set_shipping_rates.php` | Sets one flat delivery fee per zone |
| `set_free_shipping.php` | Free delivery from 39 EUR for Bulgaria and the EU |
| `set_no_delivery_countries.php` | Blocks 32 products for the countries they cannot be delivered to, or where supplier shipping is far above the shop's fee |
| `test_shipping_rules.php` | 22 cart test cases (product, country, expected offer); nothing is ordered |
| `margin_check.php` | Read-only: selling price against supplier cost for every sellable variation |
| `launch_check.php`, `launch_check2.php`, `launch_check3.php` | Read-only readiness checks: products, delivery rules, pages, payments, emails |

**Results recorded when they were run (4 to 5 Dec 2026):**
- All 22 cart test cases passed.
- Margin check: 1,345 sellable variations, all with a supplier cost, none sold at or below cost, none under 30% margin before shipping and fees.
- A practice order in the payment provider's test mode went through end to end and was then cancelled.
- Launch check: products, delivery rules and pages passed; the open blockers were legal-page details and tax settings, so ordering stays switched off.

Product codes in these scripts are the research codes used in this repository, not the shop's own codes.
