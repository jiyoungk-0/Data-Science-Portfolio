[English](README.md) | [한국어](README.ko.md)

# Discount and Profitability Analysis

## Summary

Checked whether bigger discounts bring more profit, starting from the hypothesis that deeper discounts drive more sales and therefore more profit.

- The opposite: orders discounted above 20% lose **$135K**, cutting profit from $422K to $286K.
- **Conclusion:** cap discounts at 20%. Deep discounts and the losses they cause are concentrated in the Tables category and the Central region, so starting there would have the biggest effect.

## Data

[Sample Superstore dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) (Kaggle). 9,994 order lines, 5,009 orders, January 2014 to December 2017.

## Queries

All analysis is in plain SQL, run on SQLite. Each file answers one question.

| File | Question |
|---|---|
| [`01_overview.sql`](sql/01_overview.sql) | How big is the business? |
| [`02_yearly_trend.sql`](sql/02_yearly_trend.sql) | How did sales and profit change by year? (window function `LAG`) |
| [`03_discount_bands.sql`](sql/03_discount_bands.sql) | At what discount level do orders start losing money? |
| [`04_high_discount_impact.sql`](sql/04_high_discount_impact.sql) | How much do deep discounts cost in total? |
| [`05_subcategory_margin.sql`](sql/05_subcategory_margin.sql) | Which sub-categories lose money? |
| [`06_state_losses.sql`](sql/06_state_losses.sql) | Which states lose the most? |
| [`07_region.sql`](sql/07_region.sql) | How do regions compare on margin and discount? |
| [`08_ship_mode.sql`](sql/08_ship_mode.sql) | Does shipping mode affect margin? |
| [`09_top_loss_products.sql`](sql/09_top_loss_products.sql) | Which products lose the most? |

Example, the main query:

```sql
SELECT
    CASE
        WHEN discount = 0    THEN '1) 0%'
        WHEN discount <= 0.2 THEN '2) 1-20%'
        WHEN discount <= 0.4 THEN '3) 21-40%'
        ELSE                      '4) over 40%'
    END                                                           AS discount_band,
    ROUND(SUM(sales), 0)                                          AS sales,
    ROUND(SUM(profit), 0)                                         AS profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 1)                    AS margin_pct,
    ROUND(100.0 * AVG(CASE WHEN profit < 0 THEN 1 ELSE 0 END), 1) AS loss_line_pct
FROM orders
GROUP BY discount_band
ORDER BY discount_band;
```

Full output of every query: [`results.md`](results.md)

## Result and recommendation

**The opposite of the hypothesis. Orders discounted above 20% are 16% of sales but lose $135K. All other orders together earn $422K; these losses bring final profit down to $286K.**

| Discount | Share of sales | Profit | Margin | Lines that lose money |
|---|---|---|---|---|
| 0% | 47.4% | $320,988 | 29.5% | 0% |
| 1–20% | 36.9% | $100,785 | 11.9% | 14% |
| 21–40% | 10.2% | −$35,817 | −15.3% | 90% |
| Over 40% | 5.6% | −$99,559 | −77.4% | 100% |

The line is sharp: up to 20% discount, orders still make money. Above 20%, nine out of ten order lines lose money, and above 40%, every single one does.

**Recommendation:** cap discounts at 20%, starting with the places where deep discounts are concentrated:

- **Tables** (−$17,725, average discount 26%) and **Bookcases** (−$3,473, 21%) are the only large sub-categories that lose money overall.
- **Central region** has the highest average discount (24%) and the lowest margin (7.9%). Texas (−$25,729) and Illinois (−$12,608) are the largest loss-making states there, with average discounts of 37–39%.
- The single largest loss is the Cubify CubeX 3D printer, sold at an average 53% discount (−$8,880).

### Other findings

- **Growth:** sales grew 29.5% in 2016 and 20.4% in 2017, and profit rose every year, from $49,544 to $93,439.
- **Shipping:** margins are almost the same across shipping modes (12.1–13.9%). Shipping choice is not where profit is lost, so the earlier idea of dropping Same Day shipping is not supported by the data.

## Limitations

- The data shows that deep discounts lose money, not why they were given. Some may have been used to clear old stock, so the 20% cap should be tested before it becomes a rule.
- Profit here is per order line and does not include later effects, such as whether a discounted first order brought a customer back.

## How to run

```bash
pip install pandas tabulate
python run_queries.py
```

The script loads the CSV into an in-memory SQLite table called `orders`, runs every file in `sql/` in order, prints the results and saves them to `results.md`.

## Dashboard

I also built an interactive dashboard in Google Looker Studio on the same data: [Superstore Dashboard](https://lookerstudio.google.com/reporting/419d9461-5c52-4128-b320-9c12e1414a10)

![Dashboard overview](assets/Superstore_Performance_Dashboard-images-0.jpg)
