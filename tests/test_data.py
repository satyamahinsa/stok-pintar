"""Recalculate the exported numbers from the CSV files with pandas.

The SQL and pandas results are worked out separately, so a mistake in one of
them shows up as a difference. Skipped when the raw data is missing.
"""
import json
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
IRPD = ROOT / "data" / "raw" / "irpd"
CSV = IRPD / "processed_dataset"
DATA = json.loads((ROOT / "reports" / "dashboard.json").read_text(encoding="utf-8"))
NAMES = {"Generik": "Generic", "OTC": "OTC", "Patent": "Patent"}
MONTHS = [f"2025-{m:02d}" for m in range(1, 13)]

pytestmark = pytest.mark.skipif(not CSV.exists(), reason="the raw data is not here; README.md says where to get it")


@pytest.fixture(scope="module")
def sales() -> pd.DataFrame:
    columns = ["Date", "Hour", "InvoiceNumber", "DrugName", "Category", "Subtotal"]
    sales = pd.read_csv(CSV / "sales_processed.csv", usecols=columns)
    sales = sales[(sales.Date >= "2024-12-01") & sales.Category.isin(NAMES)].copy()
    sales["Category"] = sales.Category.map(NAMES)
    sales["Month"] = sales.Date.str[:7]
    return sales


@pytest.fixture(scope="module")
def stock() -> pd.DataFrame:
    columns = ["Date", "TransactionType", "DrugCode", "DrugName", "StockIn", "StockOut", "RowNumber"]
    return pd.read_csv(CSV / "stock_processed.csv", usecols=columns)


def test_daily_sales(sales: pd.DataFrame) -> None:
    days = pd.date_range("2024-12-01", "2025-12-31").strftime("%Y-%m-%d")
    for category, exported in DATA["daily"].items():
        rows = sales[sales.Category == category]
        assert rows.groupby("Date").Subtotal.sum().reindex(days, fill_value=0).tolist() == exported


def test_invoices(sales: pd.DataFrame) -> None:
    for category, exported in DATA["invoices"].items():
        rows = sales if category == "All" else sales[sales.Category == category]
        assert rows.groupby("Month").InvoiceNumber.nunique().tolist() == exported


def test_hours(sales: pd.DataFrame) -> None:
    for category, exported in DATA["hourly"].items():
        rows = sales if category == "All" else sales[sales.Category == category]
        table = rows.groupby(["Month", "Hour"]).InvoiceNumber.nunique().unstack(fill_value=0)
        assert table.reindex(index=MONTHS, columns=range(7, 23), fill_value=0).values.tolist() == exported


def test_top_products(sales: pd.DataFrame) -> None:
    for category, months in DATA["topProducts"].items():
        for month, exported in zip(MONTHS, months):
            rows = sales[(sales.Category == category) & (sales.Month == month)]
            top = rows.groupby("DrugName").Subtotal.sum().nlargest(5)
            assert top.tolist() == [p["sales"] for p in exported]


def test_unsold_and_demand(stock: pd.DataFrame) -> None:
    sold = stock[(stock.TransactionType == "Penjualan") & (stock.Date >= "2025-12-04")]
    by_name = sold.groupby(sold.DrugName.str.split().str.join(" ")).StockOut.sum()
    assert by_name["Dexa 0,5 Harsen"] == next(
        p["soldIn28Days"] for p in DATA["products"] if p["name"] == "Dexa 0,5 Harsen"
    )
    assert len(DATA["products"]) == 12 and all(p["stock"] >= 0 for p in DATA["products"])


def test_stock_count(stock: pd.DataFrame) -> None:
    warehouse = pd.read_csv(IRPD / "raw_dataset" / "stock_raw.csv", usecols=["RowNumber", "Warehouse"])
    rows = stock[(stock.TransactionType == "Stokopname") & (stock.Date == "2025-08-14")]
    rows = rows.merge(warehouse, on="RowNumber")
    net = (rows.StockIn - rows.StockOut).groupby([rows.DrugCode, rows.Warehouse]).sum()
    assert DATA["findings"]["stockCount"] == {"part": int((net != 0).sum()), "total": len(net)}
