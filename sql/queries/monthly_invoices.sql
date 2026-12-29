-- Invoices per month. One invoice can hold several categories, so the total is
-- counted on its own instead of adding the categories together.
WITH lines_in_scope AS (
    SELECT DATE_FORMAT(sold_at, '%Y-%m') AS sale_month, category, invoice_no
    FROM sales_lines
    WHERE sold_at >= '2024-12-01'
      AND category IN ('Generik', 'OTC', 'Patent')
)
SELECT sale_month, category, COUNT(DISTINCT invoice_no) AS invoices
FROM lines_in_scope
GROUP BY sale_month, category
UNION ALL
SELECT sale_month, 'All', COUNT(DISTINCT invoice_no)
FROM lines_in_scope
GROUP BY sale_month
ORDER BY sale_month, category;
