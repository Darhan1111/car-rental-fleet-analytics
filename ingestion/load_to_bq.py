"""
Load generated CSVs (data/generated/*.csv) into BigQuery dataset `rental_raw`.

- Each table is DELETED then re-created -> resets the 60-day expiry of BigQuery sandbox tables.
- Date columns are loaded as DATE (not STRING).
- Adds audit column _loaded_at.

Usage:
    python ingestion/load_to_bq.py            # load everything
    python ingestion/load_to_bq.py --dry-run  # only show what would be loaded (no BigQuery needed)
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

PROJECT = "darhan-portfolio"
DATASET = "rental_raw"
IN_DIR = Path("data/generated")

DATE_COLS = {
    "vehicles": ["purchase_date", "sold_date"],
    "vehicle_status_history": ["valid_from", "valid_to"],
    "customers": ["signup_date"],
    "contracts": ["start_date", "planned_end_date", "actual_end_date"],
    "invoices": ["invoice_date", "due_date"],
    "payments": ["payment_date"],
    "return_inspections": ["inspection_date"],
    "pawn_incidents": ["detected_date", "recovered_date"],
    "vehicle_costs": ["cost_month"],
    "corporate_opex": ["opex_month"],
}


def read_table(path: Path) -> pd.DataFrame:
    name = path.stem
    df = pd.read_csv(path)
    for col in DATE_COLS.get(name, []):
        df[col] = pd.to_datetime(df[col], errors="coerce").dt.date
    df["_loaded_at"] = pd.Timestamp.now(tz="UTC")
    return df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    files = sorted(IN_DIR.glob("*.csv"))
    if not files:
        raise SystemExit("No CSV found. Run: python ingestion/generate_data.py")

    client = None
    if not args.dry_run:
        from google.cloud import bigquery
        client = bigquery.Client(project=PROJECT)

    for path in files:
        df = read_table(path)
        table_id = f"{PROJECT}.{DATASET}.{path.stem}"
        if args.dry_run:
            print(f"[dry-run] {table_id:<55} {len(df):>9,} rows | dates: {DATE_COLS.get(path.stem, [])}")
            continue
        client.delete_table(table_id, not_found_ok=True)
        client.load_table_from_dataframe(df, table_id).result()
        print(f"✔ {table_id:<55} {len(df):>9,} rows")


if __name__ == "__main__":
    main()
