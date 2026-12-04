-- Sales and profit by year, with year-over-year sales growth
WITH yearly AS (
    SELECT
        STRFTIME('%Y', order_date) AS year,
        SUM(sales)                 AS sales,
        SUM(profit)                AS profit
    FROM orders
    GROUP BY year
)
SELECT
    year,
    ROUND(sales, 0)                                                      AS sales,
    ROUND(profit, 0)                                                     AS profit,
    ROUND(100.0 * profit / sales, 1)                                     AS margin_pct,
    ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY year)) / LAG(sales) OVER (ORDER BY year), 1) AS sales_growth_pct
FROM yearly
ORDER BY year;
