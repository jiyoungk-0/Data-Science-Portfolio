-- Margin and average days to ship by shipping mode
SELECT
    ship_mode,
    COUNT(*)                                             AS order_lines,
    ROUND(100.0 * SUM(profit) / SUM(sales), 1)           AS margin_pct,
    ROUND(AVG(JULIANDAY(ship_date) - JULIANDAY(order_date)), 1) AS avg_days_to_ship
FROM orders
GROUP BY ship_mode
ORDER BY avg_days_to_ship;
