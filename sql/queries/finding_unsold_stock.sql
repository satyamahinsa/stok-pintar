-- Products in stock at the end of 2025 that had no sale in the last 90 days.
WITH last_balance AS (
    SELECT
        drug_code,
        stock_after,
        ROW_NUMBER() OVER (PARTITION BY drug_code, warehouse ORDER BY moved_at DESC, move_id DESC) AS latest
    FROM stock_moves
),
in_stock AS (
    SELECT drug_code
    FROM last_balance
    WHERE latest = 1
    GROUP BY drug_code
    HAVING SUM(stock_after) > 0
),
recently_sold AS (
    SELECT DISTINCT drug_code
    FROM stock_moves
    WHERE move_type = 'Penjualan'
      AND moved_at >= '2025-10-03'
)
SELECT COUNT(*) AS products_in_stock, SUM(recently_sold.drug_code IS NULL) AS unsold
FROM in_stock
LEFT JOIN recently_sold USING (drug_code);
