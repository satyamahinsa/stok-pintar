-- Sales value per day and category. December 2024 is needed to compare January.
SELECT
    DATE(sold_at) AS sale_date,
    category,
    SUM(subtotal) AS sales
FROM sales_lines
WHERE sold_at >= '2024-12-01'
  AND category IN ('Generik', 'OTC', 'Patent')
GROUP BY sale_date, category
ORDER BY sale_date, category;
