-- Main question: profit by discount band.
-- At what discount level do orders start losing money?
SELECT
    CASE
        WHEN discount = 0    THEN '1) 0%'
        WHEN discount <= 0.2 THEN '2) 1-20%'
        WHEN discount <= 0.4 THEN '3) 21-40%'
        ELSE                      '4) over 40%'
    END                                                         AS discount_band,
    COUNT(*)                                                    AS order_lines,
    ROUND(SUM(sales), 0)                                        AS sales,
    ROUND(100.0 * SUM(sales) / (SELECT SUM(sales) FROM orders), 1) AS share_of_sales_pct,
    ROUND(SUM(profit), 0)                                       AS profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 1)                  AS margin_pct,
    ROUND(100.0 * AVG(CASE WHEN profit < 0 THEN 1 ELSE 0 END), 1) AS loss_line_pct
FROM orders
GROUP BY discount_band
ORDER BY discount_band;
