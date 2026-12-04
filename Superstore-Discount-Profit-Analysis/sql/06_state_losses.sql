-- States with the largest losses, and their average discount
SELECT
    state,
    region,
    ROUND(SUM(profit), 0)           AS profit,
    ROUND(100.0 * AVG(discount), 1) AS avg_discount_pct
FROM orders
GROUP BY state, region
ORDER BY profit
LIMIT 5;
