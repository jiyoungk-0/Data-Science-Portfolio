-- How much the orders discounted above 20% lose, and what profit would look like without them
SELECT
    ROUND(SUM(CASE WHEN discount > 0.2 THEN sales END), 0)                     AS high_disc_sales,
    ROUND(100.0 * SUM(CASE WHEN discount > 0.2 THEN sales END) / SUM(sales), 1) AS high_disc_share_pct,
    ROUND(SUM(CASE WHEN discount > 0.2 THEN profit END), 0)                    AS high_disc_profit,
    ROUND(SUM(CASE WHEN discount <= 0.2 THEN profit END), 0)                   AS other_orders_profit,
    ROUND(SUM(profit), 0)                                                      AS total_profit
FROM orders;
