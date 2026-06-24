# Findings and recommendations

Based on the SQL analysis of 5,970 clean orders ($3.42M revenue, 32.9% overall
profit margin) across 2023-2024. Every number below comes from a query in
`sql/`; the result tables are in `reports/results/`.

## What the data says

- **Revenue is concentrated in Electronics** (57% of total) at a healthy 35.7%
  margin. Sports & Outdoors is the second-largest category but earns only a
  22.6% margin, well below the rest.
- **Four products are sold at a loss.** The decision query (`99_decision_low_margin.sql`)
  flags the bottom margin decile. The worst is *Electronics Item 3*: $260.6K of
  revenue but a $10.8K loss, because its cost is set too high relative to price.
- **Deep discounts do not pay for themselves.** Splitting orders by discount band
  (`09_discount_impact.sql`): no-discount orders run a 37.5% margin, but the
  16-20% band collapses to 22.8% with roughly the same order count. The extra
  volume does not cover the margin given away.
- **Regions are evenly balanced.** APAC (Australia, India) leads slightly; no
  region is underperforming enough to exit.

## Three recommendations

**1. Fix or cut the loss-making products.**
*Electronics Item 3* leaks $10.8K on high volume, so renegotiate its supplier
cost or lift its price before discontinuing. The two small-revenue losers
(*Home Item 8*, *Home Item 1*) have no such case, so cut them. Acting on the
flagged decile recovers roughly $30K of profit a year with no revenue strategy
change.

**2. Cap discounts at 10%.**
The 16-20% discount band earns a 22.8% margin versus 37.5% at no discount, for
almost the same number of orders. Removing the top discount band protects margin
without a meaningful volume loss.

**3. Put marketing behind Electronics and APAC.**
Electronics is 57% of revenue at a strong 35.7% margin, and APAC is the
top-performing region pair. Shifting acquisition spend toward that combination
compounds the highest-margin part of the book instead of subsidising the
thin-margin Sports category.

## How to verify

```bash
python scripts/generate_data.py   # reproducible synthetic data
python scripts/build_db.py        # build SQLite warehouse + cleaning views
python scripts/run_analysis.py    # run all 10 queries, export results + charts
```
