-- The five products with the most sales per month and category. The top five of
-- all categories together is always inside these rows.
WITH product_sales AS (
    SELECT
        DATE_FORMAT(sold_at, '%Y-%m') AS sale_month,
        category,
        drug_name,
        SUM(subtotal) AS sales
    FROM sales_lines
    WHERE sold_at >= '2025-01-01'
      AND category IN ('Generik', 'OTC', 'Patent')
    GROUP BY sale_month, category, drug_name
),
ranked AS (
    SELECT
        product_sales.*,
        ROW_NUMBER() OVER (PARTITION BY sale_month, category ORDER BY sales DESC, drug_name) AS place
    FROM product_sales
)
SELECT sale_month, category, drug_name, sales
FROM ranked
WHERE place <= 5
ORDER BY sale_month, category, place;
