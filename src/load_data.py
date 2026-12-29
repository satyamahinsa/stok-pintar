"""Create the tables and load the IRPD CSV files into MySQL.

    python -m src.load_data
"""
import time
from concurrent.futures import ThreadPoolExecutor

from src.db import ROOT, connect, split_statements

SQL = ROOT / "sql"
IRPD = ROOT / "data" / "raw" / "irpd"
EXPECTED_ROWS = {"sales_lines": 627_389, "stock_moves": 775_560}


def run_file(name: str, use_database: bool = True, **paths) -> None:
    """Run one .sql file on its own connection, filling in {placeholders}."""
    sql = (SQL / name).read_text(encoding="utf-8")
    for key, path in paths.items():
        sql = sql.replace("{" + key + "}", path.as_posix())
    connection = connect(use_database)
    cursor = connection.cursor()
    for statement in split_statements(sql):
        cursor.execute(statement)
        if cursor.with_rows:
            cursor.fetchall()
        if statement.startswith("LOAD DATA"):
            # A bad value only gives a warning, so check for warnings here.
            cursor.execute("SHOW COUNT(*) WARNINGS")
            warnings = cursor.fetchone()[0]
            if warnings:
                cursor.execute("SHOW WARNINGS LIMIT 3")
                raise SystemExit(f"{name}: {warnings} warnings, for example {cursor.fetchall()}")
    connection.close()


def main() -> None:
    start = time.time()
    run_file("01_schema.sql", use_database=False)
    with ThreadPoolExecutor() as pool:
        jobs = [
            pool.submit(run_file, "02_load_sales.sql", csv=IRPD / "processed_dataset" / "sales_processed.csv"),
            pool.submit(
                run_file,
                "03_load_stock.sql",
                csv=IRPD / "processed_dataset" / "stock_processed.csv",
                raw_csv=IRPD / "raw_dataset" / "stock_raw.csv",
            ),
        ]
        for job in jobs:
            job.result()
    run_file("04_indexes.sql")

    # Keep the connection in a variable: a cursor stops working without it.
    connection = connect()
    cursor = connection.cursor()
    for table, expected in EXPECTED_ROWS.items():
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        rows = cursor.fetchone()[0]
        if rows != expected:
            raise SystemExit(f"{table}: {rows:,} rows, expected {expected:,}")
        print(f"{table}: {rows:,} rows")
    print(f"Done in {time.time() - start:.0f} seconds.")


if __name__ == "__main__":
    main()
