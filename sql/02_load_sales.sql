-- {csv} is replaced by src/load_data.py. Columns read into @_ are skipped.
LOAD DATA LOCAL INFILE '{csv}'
INTO TABLE sales_lines
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY ''
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@sale_date, @_, @_, @_, @_, @sale_time, @_, invoice_no, @_, @_, drug_code, drug_name, category,
 @_, @_, @_, @_, quantity, unit, @_, unit_price, @_, @_, @_, @_, subtotal,
 @_, @_, @_, @_, @_, @_, @_, @_, line_id)
SET sold_at = TIMESTAMP(@sale_date, @sale_time);
