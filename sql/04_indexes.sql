-- Added after loading, because filling a table without indexes is faster.
ALTER TABLE sales_lines
    ADD INDEX idx_sales_time (sold_at),
    ADD INDEX idx_sales_product (drug_code, sold_at);

ALTER TABLE stock_moves
    ADD INDEX idx_stock_product (drug_code, warehouse, moved_at, move_id),
    ADD INDEX idx_stock_type (move_type, moved_at, drug_code);

ANALYZE TABLE sales_lines, stock_moves;
