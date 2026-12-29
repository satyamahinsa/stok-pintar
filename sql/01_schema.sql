-- The tables. Running this file again starts from empty tables.
CREATE DATABASE IF NOT EXISTS stokpintar CHARACTER SET utf8mb4;
USE stokpintar;

DROP TABLE IF EXISTS sample_products;
DROP TABLE IF EXISTS sales_lines;
DROP TABLE IF EXISTS stock_moves;

-- One row per product line on an invoice.
CREATE TABLE sales_lines (
    line_id     INT UNSIGNED  NOT NULL PRIMARY KEY,
    sold_at     DATETIME      NOT NULL,
    invoice_no  VARCHAR(20)   NOT NULL,
    drug_code   VARCHAR(20)   NOT NULL,
    drug_name   VARCHAR(80)   NOT NULL,
    category    VARCHAR(20)   NOT NULL,
    unit        VARCHAR(10)   NOT NULL,
    quantity    DECIMAL(10,2) NOT NULL,
    unit_price  INT UNSIGNED  NOT NULL,
    subtotal    INT           NOT NULL
);

-- One row per stock change: a sale, purchase, transfer or stock count.
CREATE TABLE stock_moves (
    move_id      INT UNSIGNED NOT NULL PRIMARY KEY,
    moved_at     DATETIME     NOT NULL,
    warehouse    VARCHAR(20)  NOT NULL DEFAULT '',
    document_no  VARCHAR(40)  NOT NULL,
    move_type    VARCHAR(60)  NOT NULL,
    drug_code    VARCHAR(20)  NOT NULL,
    drug_name    VARCHAR(80)  NOT NULL,
    category     VARCHAR(20)  NOT NULL,
    unit         VARCHAR(10)  NOT NULL,
    stock_before INT          NOT NULL,
    stock_in     INT          NOT NULL,
    stock_out    INT          NOT NULL,
    stock_after  INT          NOT NULL
);

-- The 12 products shown in the stock and order sections.
CREATE TABLE sample_products (
    drug_code    VARCHAR(20) NOT NULL PRIMARY KEY,
    display_name VARCHAR(40) NOT NULL,
    category     VARCHAR(20) NOT NULL,
    unit_label   VARCHAR(10) NOT NULL
);

INSERT INTO sample_products VALUES
    ('SW2106001728',  'Amlodipine 10mg',    'Generic', 'tablets'),
    ('SW2106001883',  'Glibenclamide 5mg',  'Generic', 'tablets'),
    ('SW2106001737',  'Amlodipine 5mg',     'Generic', 'tablets'),
    ('SW2106002021',  'Paracetamol 500mg',  'Generic', 'tablets'),
    ('SW2106001208',  'Hansaplast Roll 5m', 'OTC',     'pcs'),
    ('SW2106001262',  'Ipi Vitamin C',      'OTC',     'pcs'),
    ('SW2106001149',  'Fg Troches',         'OTC',     'tablets'),
    ('SW2106001606',  'Tolak Angin Cair',   'OTC',     'sachets'),
    ('SW2106000018',  'Alleron',            'Patent',  'tablets'),
    ('SW2106000375',  'Hufagrip Forte',     'Patent',  'tablets'),
    ('OBT2109130001', 'Dexa 0,5 Harsen',    'Patent',  'tablets'),
    ('SW2106000093',  'Bufaramin',          'Patent',  'tablets');
