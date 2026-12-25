"""Excel ingestion, data quality, dimensional model and local SQLite load."""
from pathlib import Path
import re
import numpy as np
import pandas as pd
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/sales_raw.xlsx"
OUT = ROOT / "data/processed"
DB = ROOT / "data/processed/sales_warehouse.db"


def normalize_columns(columns):
    return [re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", str(c).strip().lower())).strip("_") for c in columns]


def transform(df):
    df = df.copy()
    df.columns = normalize_columns(df.columns)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    for col in ["quantity", "unit_price", "discount"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    # Required fields: reject rows that cannot contribute to a reliable sale.
    df = df.dropna(subset=["order_id", "order_date", "product_id", "quantity", "unit_price"])
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    # Normalize text dimensions and handle optional attributes explicitly.
    for col in ["region", "category", "payment_method"]:
        df[col] = df[col].astype("string").str.strip().str.title().fillna("Unknown")
    # product_name is not title-cased: it would turn "USB-C Hub" into "Usb-C Hub".
    df["product_name"] = df["product_name"].astype("string").str.strip().fillna("Unknown")
    df["customer_name"] = df["customer_name"].astype("string").str.strip().fillna("Unknown")
    df["customer_id"] = df["customer_id"].fillna("UNKNOWN").astype(str)
    df["product_id"] = df["product_id"].astype(str)
    # Business rules: quantities and prices must be positive; discount is 0..1.
    df = df[(df["quantity"] > 0) & (df["unit_price"] > 0)]
    df["discount"] = df["discount"].fillna(0).clip(0, 1)
    # Vectorized calculation (NumPy/Pandas); no row-by-row Python loop.
    df["gross_amount"] = np.round(df["quantity"] * df["unit_price"], 2)
    df["net_amount"] = np.round(df["gross_amount"] * (1 - df["discount"]), 2)
    df["order_year"] = df["order_date"].dt.year
    df["order_month"] = df["order_date"].dt.month
    return df.sort_values("order_date").reset_index(drop=True)


def load_star_schema(df):
    OUT.mkdir(parents=True, exist_ok=True)
    # CSV is the portable fallback; Parquet is produced when pyarrow/fastparquet exists.
    df.to_csv(OUT / "sales_clean.csv", index=False)
    try:
        df.to_parquet(OUT / "sales_clean.parquet", index=False)
        storage_format = "parquet"
    except (ImportError, ModuleNotFoundError):
        storage_format = "csv (install pyarrow for parquet)"
    # Region belongs to the sale: one customer_id can appear with several regions in the source.
    dim_customer = df[["customer_id", "customer_name"]].drop_duplicates("customer_id")
    dim_product = df[["product_id", "product_name", "category"]].drop_duplicates("product_id")
    # Continuous calendar (full years): required by DAX time intelligence such as DATEADD.
    days = pd.date_range(f"{df['order_date'].min().year}-01-01", f"{df['order_date'].max().year}-12-31", freq="D")
    dim_date = pd.DataFrame({"date_id": days.strftime("%Y%m%d").astype(int), "order_date": days,
                             "order_year": days.year, "order_month": days.month})
    fact = df[["order_id", "order_date", "customer_id", "product_id", "quantity", "unit_price", "discount", "gross_amount", "net_amount", "payment_method", "region"]].copy()
    fact["date_id"] = pd.to_datetime(fact["order_date"]).dt.strftime("%Y%m%d").astype(int)
    with sqlite3.connect(DB) as conn:
        dim_customer.to_sql("dim_customer", conn, if_exists="replace", index=False)
        dim_product.to_sql("dim_product", conn, if_exists="replace", index=False)
        dim_date.to_sql("dim_date", conn, if_exists="replace", index=False)
        fact.to_sql("fact_sales", conn, if_exists="replace", index=False)
    return storage_format


def main():
    raw = pd.read_excel(RAW, engine="openpyxl")
    clean = transform(raw)
    fmt = load_star_schema(clean)
    print(f"Rows read: {len(raw)} | rows after cleaning: {len(clean)} | output: {fmt}")
    print(f"SQLite warehouse: {DB}")
    print(clean.head().to_string(index=False))

if __name__ == "__main__":
    main()
