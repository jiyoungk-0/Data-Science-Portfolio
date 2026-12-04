[English](README.md) | [한국어](README.ko.md)

# Discount and Profitability Analysis

## Summary

Checked whether bigger discounts bring more profit, starting from the hypothesis that deeper discounts drive more sales and therefore more profit.

- The opposite: orders discounted above 20% lose **$135K**. Orders at 20% or less earn $422K; subtracting this loss leaves total profit at $286K.
- **Conclusion:** cap discounts at 20%. Deep discounts and the losses they cause are concentrated in the Tables category and the Central region, so starting there would have the biggest effect.

## Data

[Sample Superstore dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) (Kaggle). 9,994 order lines, 5,009 orders, January 2014 to December 2017.

Profit is the dataset's own `Profit` column. There are no cost or shipping cost columns, so which costs it includes is not known.

## Queries

The analysis is nine queries in the [`sql/`](sql) folder, run on SQLite. The main one is [`03_discount_bands.sql`](sql/03_discount_bands.sql), which computes profit by discount band; full output of every query is in [`results.md`](results.md).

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

## Result and recommendation

**The opposite of the hypothesis. Orders discounted above 20% are 16% of sales but lose $135K. Orders at 20% or less earn $422K; subtracting this loss leaves total profit at $286K.**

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
- **Shipping:** margins by shipping mode are 12.1–13.9%, close to the overall 12.5%, so margin does not change much with shipping mode. The data has no separate shipping cost, so the cost of shipping itself cannot be checked.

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
