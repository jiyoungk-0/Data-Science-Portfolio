-- The five products with the largest losses
SELECT
    product_name,
    sub_category,
    ROUND(SUM(sales), 0)            AS sales,
    ROUND(SUM(profit), 0)           AS profit,
    ROUND(100.0 * AVG(discount), 1) AS avg_discount_pct
FROM orders
GROUP BY product_name, sub_category
ORDER BY profit
LIMIT 5;
