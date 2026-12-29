-- Repeat purchases: how often was the quantity the same as the time before?
WITH purchases AS (
    SELECT
        drug_code,
        document_no,
        MIN(moved_at) AS bought_at,
        MIN(move_id) AS first_move,
        SUM(stock_in) AS quantity
    FROM stock_moves
    WHERE move_type LIKE 'Pembelian%'
      AND stock_in > 0
    GROUP BY drug_code, document_no
),
compared AS (
    SELECT
        quantity,
        LAG(quantity) OVER (PARTITION BY drug_code ORDER BY bought_at, first_move) AS quantity_before
    FROM purchases
)
SELECT COUNT(*) AS repeat_purchases, SUM(quantity = quantity_before) AS same_quantity
FROM compared
WHERE quantity_before IS NOT NULL;
