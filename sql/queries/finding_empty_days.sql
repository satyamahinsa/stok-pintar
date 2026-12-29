-- 2025: on how many days did a regularly sold product end with no stock?
-- "Regularly sold" means sold in every month of 2025.
WITH regular AS (
    SELECT drug_code
    FROM stock_moves
    WHERE move_type = 'Penjualan'
      AND moved_at >= '2025-01-01'
    GROUP BY drug_code
    HAVING COUNT(DISTINCT MONTH(moved_at)) = 12
),
changes AS (
    -- Each warehouse has its own balance. The change against its previous
    -- balance lets us add both warehouses into one running total.
    SELECT
        drug_code,
        moved_at,
        move_id,
        stock_after - COALESCE(
            LAG(stock_after) OVER (PARTITION BY drug_code, warehouse ORDER BY moved_at, move_id), 0
        ) AS change_qty
    FROM stock_moves
    JOIN regular USING (drug_code)
),
totals AS (
    SELECT
        drug_code,
        DATE(moved_at) AS stock_date,
        SUM(change_qty) OVER (PARTITION BY drug_code ORDER BY moved_at, move_id) AS stock,
        ROW_NUMBER() OVER (PARTITION BY drug_code, DATE(moved_at) ORDER BY moved_at DESC, move_id DESC) AS latest
    FROM changes
),
closing AS (
    -- A closing balance stays valid until the next day with a stock change.
    SELECT
        stock,
        GREATEST(stock_date, '2025-01-01') AS valid_from,
        LEAD(stock_date, 1, '2026-01-01') OVER (PARTITION BY drug_code ORDER BY stock_date) AS valid_until
    FROM totals
    WHERE latest = 1
)
SELECT
    (SELECT COUNT(*) FROM regular) AS products,
    SUM(DATEDIFF(valid_until, valid_from)) AS product_days,
    SUM(IF(stock <= 0, DATEDIFF(valid_until, valid_from), 0)) AS empty_days
FROM closing
WHERE valid_until > '2025-01-01';
