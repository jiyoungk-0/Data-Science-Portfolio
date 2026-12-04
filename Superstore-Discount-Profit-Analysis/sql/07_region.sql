-- Margin and average discount by region
SELECT
    region,
    ROUND(SUM(sales), 0)                       AS sales,
    ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS margin_pct,
    ROUND(100.0 * AVG(discount), 1)            AS avg_discount_pct
FROM orders
GROUP BY region
ORDER BY margin_pct;
