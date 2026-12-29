-- The processed file has clean values but no warehouse column.
LOAD DATA LOCAL INFILE '{csv}'
INTO TABLE stock_moves
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY ''
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@move_date, @_, @_, @_, @_, @move_time, @_, document_no, move_type, drug_code, drug_name, category,
 @_, @_, @_, stock_before, stock_in, stock_out, stock_after, unit, move_id)
SET moved_at = TIMESTAMP(@move_date, @move_time);

-- The raw file has it, under the same row number.
CREATE TEMPORARY TABLE raw_warehouse (
    move_id   INT UNSIGNED NOT NULL PRIMARY KEY,
    warehouse VARCHAR(20)  NOT NULL
);

LOAD DATA LOCAL INFILE '{raw_csv}'
INTO TABLE raw_warehouse
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY ''
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(move_id, @_, warehouse, @_, @_, @_, @_, @_, @_, @_, @_, @_, @_, @_, @_);

UPDATE stock_moves JOIN raw_warehouse USING (move_id)
SET stock_moves.warehouse = raw_warehouse.warehouse;
