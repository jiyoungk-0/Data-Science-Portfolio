-- Sub-categories with the lowest profit, and their average discount
SELECT
    category,
    sub_category,
    ROUND(SUM(sales), 0)                       AS sales,
    ROUND(SUM(profit), 0)                      AS profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS margin_pct,
    ROUND(100.0 * AVG(discount), 1)            AS avg_discount_pct
FROM orders
GROUP BY category, sub_category
ORDER BY profit
LIMIT 6;
