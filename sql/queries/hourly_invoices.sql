-- Invoices per month and hour of the day, for "Busiest hour".
WITH lines_in_scope AS (
    SELECT DATE_FORMAT(sold_at, '%Y-%m') AS sale_month, HOUR(sold_at) AS sale_hour, category, invoice_no
    FROM sales_lines
    WHERE sold_at >= '2025-01-01'
      AND category IN ('Generik', 'OTC', 'Patent')
)
SELECT sale_month, sale_hour, category, COUNT(DISTINCT invoice_no) AS invoices
FROM lines_in_scope
GROUP BY sale_month, sale_hour, category
UNION ALL
SELECT sale_month, sale_hour, 'All', COUNT(DISTINCT invoice_no)
FROM lines_in_scope
GROUP BY sale_month, sale_hour
ORDER BY sale_month, sale_hour, category;
