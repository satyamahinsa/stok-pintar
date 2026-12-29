"""Run the SQL queries and write the results to reports/dashboard.json.

    python -m src.export_data
"""
import json
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

from src.db import ROOT, connect, split_statements

QUERIES = ROOT / "sql" / "queries"
OUTPUT = ROOT / "reports" / "dashboard.json"

CATEGORIES = {"Generik": "Generic", "OTC": "OTC", "Patent": "Patent", "All": "All"}
FIRST_DAY, LAST_DAY = date(2024, 12, 1), date(2025, 12, 31)
MONTHS = [f"2025-{month:02d}" for month in range(1, 13)]
HOURS = range(7, 23)


def run_query(name: str) -> list[dict]:
    """Return the rows of one query as dictionaries."""
    [statement] = split_statements((QUERIES / f"{name}.sql").read_text(encoding="utf-8"))
    connection = connect()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(statement)
    rows = cursor.fetchall()
    connection.close()
    return rows


def daily_series(rows: list[dict]) -> dict:
    """One value per calendar day. Days without sales become 0."""
    found = {(CATEGORIES[r["category"]], r["sale_date"]): int(r["sales"]) for r in rows}
    days = [FIRST_DAY + timedelta(n) for n in range((LAST_DAY - FIRST_DAY).days + 1)]
    return {c: [found.get((c, day), 0) for day in days] for c in ("Generic", "OTC", "Patent")}


def monthly_series(rows: list[dict]) -> dict:
    """Invoices for December 2024 followed by the 12 months of 2025."""
    found = {(CATEGORIES[r["category"]], r["sale_month"]): r["invoices"] for r in rows}
    return {c: [found[c, month] for month in ["2024-12", *MONTHS]] for c in CATEGORIES.values()}


def hourly_series(rows: list[dict]) -> dict:
    found = {(CATEGORIES[r["category"]], r["sale_month"], r["sale_hour"]): r["invoices"] for r in rows}
    outside = [key for key in found if key[2] not in HOURS]
    if outside:
        raise SystemExit(f"Sales outside 7:00-22:59 would be lost: {outside[:3]}")
    return {c: [[found.get((c, m, h), 0) for h in HOURS] for m in MONTHS] for c in CATEGORIES.values()}


def top_products(rows: list[dict]) -> dict:
    groups = defaultdict(list)
    for r in rows:
        # Some names in the data have double spaces.
        product = {"name": " ".join(r["drug_name"].split()), "sales": int(r["sales"])}
        groups[CATEGORIES[r["category"]], r["sale_month"]].append(product)
    return {c: [groups[c, month] for month in MONTHS] for c in ("Generic", "OTC", "Patent")}


def sample_stock(rows: list[dict]) -> list[dict]:
    return [
        {
            "name": r["display_name"],
            "category": r["category"],
            "unit": r["unit_label"],
            "stock": int(r["stock"]),
            "soldIn28Days": int(r["sold_28_days"]),
            "price": r["unit_price"],
        }
        for r in rows
    ]


def findings(results: dict) -> dict:
    """The numbers under "What the data shows", with what each is a share of."""
    names = {
        "stockCount": ("finding_stock_count", "corrected", "balances"),
        "repeatOrders": ("finding_repeat_orders", "same_quantity", "repeat_purchases"),
        "unsoldStock": ("finding_unsold_stock", "unsold", "products_in_stock"),
        "emptyDays": ("finding_empty_days", "empty_days", "product_days"),
    }
    return {
        key: {"part": int(results[query][0][part]), "total": int(results[query][0][total])}
        for key, (query, part, total) in names.items()
    } | {"regularProducts": results["finding_empty_days"][0]["products"]}


def main() -> None:
    start = time.time()
    names = sorted(path.stem for path in QUERIES.glob("*.sql"))
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = dict(zip(names, pool.map(run_query, names)))

    data = {
        "stockDate": LAST_DAY.isoformat(),
        "daily": daily_series(results["daily_sales"]),
        "invoices": monthly_series(results["monthly_invoices"]),
        "hourly": hourly_series(results["hourly_invoices"]),
        "topProducts": top_products(results["top_products"]),
        "products": sample_stock(results["sample_stock"]),
        "findings": findings(results),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"{OUTPUT.relative_to(ROOT)}: {OUTPUT.stat().st_size / 1024:.0f} KB in {time.time() - start:.0f} seconds")


if __name__ == "__main__":
    main()
