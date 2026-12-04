-- Overall size: sales, profit, margin, number of orders
SELECT
    ROUND(SUM(sales), 0)                      AS total_sales,
    ROUND(SUM(profit), 0)                     AS total_profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS margin_pct,
    COUNT(DISTINCT order_id)                  AS orders,
    MIN(order_date)                           AS first_order,
    MAX(order_date)                           AS last_order
FROM orders;
