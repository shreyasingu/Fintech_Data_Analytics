"""ETL: read CSVs from data/raw, clean them, save to data/processed and load SQLite."""
import logging
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
if ROOT.name == "scripts":
    ROOT = ROOT.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
DB = ROOT / "data" / "db" / "bluestock_mf.db"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def clean(df):
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    for col in df.select_dtypes(include=["object", "string"]):
        df[col] = df[col].str.strip()
    df = df.dropna(how="all").drop_duplicates()
    for col in ("date", "transaction_date", "launch_date", "portfolio_date"):
        if col in df:
            parsed = pd.to_datetime(df[col], errors="coerce", format="mixed")
            if parsed.isna().any():
                logging.warning("Dropping %d rows with bad %s", parsed.isna().sum(), col)
            df = df[parsed.notna()].copy()
            df[col] = parsed.dropna().dt.strftime("%Y-%m-%d")
    if "nav" in df:
        df = df.assign(nav=pd.to_numeric(df["nav"], errors="coerce"))
        df = df[df["nav"] > 0].drop_duplicates(["amfi_code", "date"]).sort_values(["amfi_code", "date"])
    return df


def main():
    files = sorted(RAW.glob("*.csv"))
    if not files:
        logging.error("No CSV files found in %s", RAW)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    DB.parent.mkdir(parents=True, exist_ok=True)
    failed = 0
    conn = sqlite3.connect(DB)
    try:
        for path in files:
            table = path.stem.replace("_cleaned", "")
            try:
                df = clean(pd.read_csv(path))
                df.to_csv(OUT / f"{table}_cleaned.csv", index=False)
                df.to_sql(table, conn, if_exists="replace", index=False)
                logging.info("%s: %d rows loaded", table, len(df))
            except Exception:
                failed += 1
                logging.exception("Failed on %s", path.name)
        conn.commit()
    finally:
        conn.close()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
