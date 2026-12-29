# CLAUDE.md: StokPintar

StokPintar turns a pharmacy's sales and stock records into a daily buying list: what to buy, how much, and when. This repository holds the process: the database, the SQL queries, the export, and the checks. The web page is in the [portfolio-website](https://github.com/satyamahinsa/portfolio-website) repository.

## Main Rules

- Reply to the project owner in Indonesian. Write code, comments, documentation, and page text in plain English.
- Do not add website files (HTML, CSS, JavaScript, page tests) to this repository.
- Do not commit or push unless the owner asks. A push to `main` in the portfolio repository goes live at once.
- Do not claim that the dashboard saves money, prevents empty shelves, or has any other effect. The order rule has not been tested.
- Keep the IRPD credit and the CC BY 4.0 license in `README.md` and on the page.
- Never commit `.env`, `.local/`, or `data/raw/`. Never print the database password or ask for it in the chat.
- Never edit `reports/dashboard.json` by hand. Change the SQL or `src/export_data.py`, then export again.

## Workflow

Run every command from the project root, with `.venv\Scripts\python`. Setup is described in `README.md`.

| Step | Command | Time |
|---|---|---|
| 1. Start MySQL | `python -m src.setup_mysql` | Seconds |
| 2. Load the CSV files | `python -m src.load_data` | About 1.5 minutes |
| 3. Export the result | `python -m src.export_data` | About 30 seconds |
| 4. Check the result | `python -m pytest -q` | About 25 seconds |
| 5. Stop MySQL | `python -m src.setup_mysql stop` | Seconds |

- After a change to a query or the export, repeat steps 3 and 4. Step 2 is needed only after a change to `sql/01_schema.sql` to `sql/04_indexes.sql`.
- Step 2 drops and rebuilds all tables.
- Stop the server when the work is done.

## System Overview

```text
CSV files         ->  MySQL  ->  SQL queries   ->  reports/dashboard.json  ->  page
(data/raw/irpd/)      (sql/)     (sql/queries/)    (copied by hand)            (portfolio-website)
```

- The records end on 31 December 2025, so the page needs no live database.
- MySQL runs as a separate server on `127.0.0.1:3307`, with its files in `.local/mysql`. Do not touch the owner's own MySQL service on port 3306.

## Data

The source is [IRPD version 3](https://doi.org/10.17632/w6zjtdjk9m.3): real records of one retail pharmacy in Indonesia, 2023 to 2025.

| Table | Content | Rows |
|---|---|---|
| `sales_lines` | One product line on an invoice | 627,389 |
| `stock_moves` | One stock change: sale, purchase, transfer, or stock count | 775,560 |
| `sample_products` | The products in the stock and order sections | 12 |

`src/load_data.py` stops when a row count differs or MySQL gives a warning.

### Pitfalls

- **Two warehouses.** The shop and the storeroom keep separate balances. Take the last balance of each one, then add them.
- **Warehouse column.** It exists only in the raw stock file, so `sql/03_load_stock.sql` joins it by row number.
- **Invoices with several categories.** Count the total for all categories on its own. Adding the categories counts invoices twice.
- **Box prices.** A box has its own price. Use single units for the unit price.
- **Indonesian values.** The data uses `Generik`, `Penjualan` (sale), `Pembelian` (purchase), and `Stokopname` (stock count). Only the export translates `Generik` to `Generic`.
- **Product names.** Some contain double spaces, which the export removes.

### Scope of the Export

- Sales cover the categories Generic, OTC, and Patent, from December 2024 to December 2025. December 2024 is only the comparison for January.
- Hours run from 7:00 to 22:59. The export stops if a sale falls outside them.
- Demand is the number of units sold in the last 28 days, from 4 to 31 December 2025.

## Order Rule

The page calculates the rule, because visitors change the delivery time and the days to cover. Its code is `src/components/stok-pintar/restock.ts` in the portfolio repository.

- Order quantity = Daily sales × Days to cover − Stock, rounded up
- Daily sales = Units sold in the last 28 days ÷ 28
- Days to cover = Delivery days + Days the stock should last

| Status | Condition |
|---|---|
| Buy now | Stock lasts no longer than the delivery time |
| Buy soon | Stock lasts at most 7 days longer than the delivery time |
| Hold off | Stock lasts more than 90 days |

Only products marked Buy now or Buy soon get an order quantity.

## Findings

| Finding | Result | Query in `sql/queries/` |
|---|---|---|
| Stock records corrected on 14 August 2025 | 1,468 of 2,296 (63.9%) | `finding_stock_count.sql` |
| Repeat purchases with the exact same quantity | 22,802 of 43,745 (52.1%) | `finding_repeat_orders.sql` |
| Products in stock without a sale in 90 days | 209 of 1,919 | `finding_unsold_stock.sql` |
| Days in 2025 that ended with no stock | 5,127 of 310,556 (1.65%) | `finding_empty_days.sql` |

The last finding covers the 851 products sold in every month of 2025. When a result changes, update `README.md` and this table.

## Tests

- `tests/test_data.py` recalculates exported numbers from the CSV files with pandas, separately from the SQL.
- It covers daily sales, invoices, hours, top products, the stock count, and basic checks of the sample products.
- It does not cover repeat purchases, unsold products, or days without stock.
- The tests are skipped when the raw data is missing. Skipped tests do not count as passed.

## Page

- The page is at `/projects/stok-pintar` on satyamahinsa.my.id. Its code is in `src/components/stok-pintar/` and `src/app/projects/stok-pintar/` in the portfolio repository.
- After an export that changes the result, copy `reports/dashboard.json` to `src/components/stok-pintar/dashboard.json` there, then run the tests in `tests/stok-pintar/`.
- If the shape of the JSON changes, update `data.ts` in the same folder too.

## Repository Structure

```text
├── data/raw/irpd/     # source CSV files, not in git
├── sql/               # tables, CSV loading, and indexes, in order
│   └── queries/       # one query for each part of the dashboard
├── src/
│   ├── db.py          # reads .env and connects to MySQL
│   ├── setup_mysql.py # starts and stops the MySQL server
│   ├── load_data.py   # creates the tables and loads the CSV files
│   └── export_data.py # runs the queries and writes the JSON file
├── reports/           # dashboard.json, the result
└── tests/             # checks of the exported numbers
```

## Limitations

- The order rule has no safety stock and has not been tested against real orders.
- The data has no purchase prices or delivery times. Order values use selling prices, and the visitor sets the delivery time.
- Stock and orders use 12 sample products, not the full assortment.

## Definition of Done

- The export runs without errors, and all tests pass with the raw data present.
- `README.md`, this file, and the page show the same numbers as `reports/dashboard.json`.
- `git status` shows no secrets, raw data, or working notes.
- The MySQL server is stopped.
