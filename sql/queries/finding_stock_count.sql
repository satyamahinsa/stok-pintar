-- Stock count of 14 August 2025: how many balances had to be corrected?
-- One balance is one product in one warehouse. Its corrections are added up, so
-- a wrong entry that was undone the same day does not count.
WITH counted AS (
    SELECT drug_code, warehouse, SUM(stock_in) - SUM(stock_out) AS correction
    FROM stock_moves
    WHERE move_type = 'Stokopname'
      AND moved_at >= '2025-08-14'
      AND moved_at < '2025-08-15'
    GROUP BY drug_code, warehouse
)
SELECT COUNT(*) AS balances, SUM(correction <> 0) AS corrected
FROM counted;
