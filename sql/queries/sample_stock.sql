-- Stock, demand and price of the 12 sample products at the end of 2025.
WITH last_balance AS (
    -- The shop and the storeroom each keep their own balance.
    SELECT
        drug_code,
        stock_after,
        ROW_NUMBER() OVER (PARTITION BY drug_code, warehouse ORDER BY moved_at DESC, move_id DESC) AS latest
    FROM stock_moves
    WHERE drug_code IN (SELECT drug_code FROM sample_products)
),
stock AS (
    SELECT drug_code, SUM(stock_after) AS stock
    FROM last_balance
    WHERE latest = 1
    GROUP BY drug_code
),
demand AS (
    -- Units sold in the last 28 days: four full weeks.
    SELECT drug_code, SUM(stock_out) AS sold_28_days
    FROM stock_moves
    WHERE move_type = 'Penjualan'
      AND moved_at >= '2025-12-04'
    GROUP BY drug_code
),
last_price AS (
    -- A box has its own price, so only single units count.
    SELECT
        drug_code,
        unit_price,
        ROW_NUMBER() OVER (PARTITION BY drug_code ORDER BY sold_at DESC, line_id DESC) AS latest
    FROM sales_lines
    WHERE unit <> 'Box'
      AND drug_code IN (SELECT drug_code FROM sample_products)
)
SELECT
    p.display_name,
    p.category,
    p.unit_label,
    stock.stock,
    COALESCE(demand.sold_28_days, 0) AS sold_28_days,
    last_price.unit_price
FROM sample_products AS p
JOIN stock USING (drug_code)
JOIN last_price ON last_price.drug_code = p.drug_code AND last_price.latest = 1
LEFT JOIN demand ON demand.drug_code = p.drug_code
ORDER BY p.category, p.display_name;
