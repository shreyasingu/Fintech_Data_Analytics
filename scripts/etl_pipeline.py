"""ETL: data/raw -> data/processed -> SQLite (data/db/bluestock_mf.db).

Run from any folder:  python scripts/etl_pipeline.py
"""
import logging
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DB = ROOT / "data" / "db" / "bluestock_mf.db"
SQL = ROOT / "sql"
log = logging.getLogger("etl")

# output name -> pattern of the raw file
SOURCES = {
    "mutual_fund_scheme_master": "*01_fund_master.csv",
    "nav_history": "*02_nav_history.csv",
    "mutual_fund_aum": "*03_aum_by_fund_house.csv",
    "sip_monthly": "*04_monthly_sip_inflows.csv",
    "category_inflows": "*05_category_inflows.csv",
    "mutual_fund_folios": "*06_industry_folio_count.csv",
    "scheme_performance": "*07_scheme_performance.csv",
    "investor_transactions": "*08_investor_transactions.csv",
    "portfolio_holdings": "*09_portfolio_holdings.csv",
    "benchmark_indices": "*10_benchmark_indices.csv",
}


def extract(pattern):
    """Read the single raw CSV that matches the pattern."""
    matches = sorted(RAW.glob(pattern))
    if not matches:
        raise FileNotFoundError(f"No file matching {pattern} in {RAW}")
    return pd.read_csv(matches[-1])


def standardise(df):
    """Tidy column names and text, and drop empty or repeated rows."""
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    for col in df.select_dtypes(include=["object", "string"]):
        df[col] = df[col].str.strip()
    return df.dropna(how="all").drop_duplicates()


def iso(series):
    """Format a date column as YYYY-MM-DD."""
    return pd.to_datetime(series).dt.strftime("%Y-%m-%d")


def clean_nav(df):
    """Keep positive NAVs and forward-fill weekends and holidays per fund."""
    df = df.assign(date=pd.to_datetime(df["date"]))
    df = df.drop_duplicates(["amfi_code", "date"]).sort_values(["amfi_code", "date"])
    parts = []
    for code, group in df.groupby("amfi_code"):
        nav = group.set_index("date")["nav"]
        days = pd.date_range(nav.index.min(), nav.index.max())
        nav = nav.where(nav > 0).reindex(days).ffill()
        parts.append(pd.DataFrame({"amfi_code": code, "date": nav.index, "nav": nav.values}))
    out = pd.concat(parts).dropna(subset=["nav"])
    out["date"] = iso(out["date"])
    return out


def clean_transactions(df):
    """Standardise transaction types and KYC values; keep positive amounts."""
    types = {"sip": "SIP", "lumpsum": "Lumpsum", "lump sum": "Lumpsum", "redemption": "Redemption"}
    mapped = df["transaction_type"].str.lower().map(types)
    df = df.assign(transaction_type=mapped.fillna(df["transaction_type"]),
                   kyc_status=df["kyc_status"].str.title(),
                   transaction_date=iso(df["transaction_date"]))
    return df[df["amount_inr"] > 0]


def clean_performance(df):
    """Make returns numeric and flag missing returns or unusual expense ratios."""
    returns = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct"]
    df = df.copy()
    df[returns] = df[returns].apply(pd.to_numeric, errors="coerce")
    bad = df[returns].isna().any(axis=1) | ~df["expense_ratio_pct"].between(0.1, 2.5)
    df["anomaly_flag"] = bad.astype(int)
    return df


def transform():
    """Read every source file and return a dict of cleaned tables."""
    data = {name: standardise(extract(pattern)) for name, pattern in SOURCES.items()}
    data["nav_history"] = clean_nav(data["nav_history"])
    data["investor_transactions"] = clean_transactions(data["investor_transactions"])
    data["scheme_performance"] = clean_performance(data["scheme_performance"])
    aum = data["mutual_fund_aum"].assign(date=iso(data["mutual_fund_aum"]["date"]))
    aum["expected_aum_crore"] = aum["aum_lakh_crore"] * 100000
    aum["aum_difference"] = aum["aum_crore"] - aum["expected_aum_crore"]
    data["mutual_fund_aum"] = aum.sort_values(["date", "fund_house"])
    sip = data["sip_monthly"]
    data["sip_monthly"] = sip.assign(month=iso(sip["month"]))
    data["benchmark_indices"] = data["benchmark_indices"].sort_values("date", kind="stable")
    return data


def build_tables(data):
    """Arrange the cleaned data into the star schema used by the database."""
    nav, tx, aum = data["nav_history"], data["investor_transactions"], data["mutual_fund_aum"]
    days = pd.to_datetime(pd.concat([nav["date"], tx["transaction_date"], aum["date"]])
                          .drop_duplicates()).sort_values()
    dim_date = pd.DataFrame({
        "date": days.dt.strftime("%Y-%m-%d"), "year": days.dt.year,
        "quarter": days.dt.quarter, "month": days.dt.month,
        "day_name": days.dt.day_name(), "is_weekend": (days.dt.dayofweek >= 5).astype(int)})
    perf = data["scheme_performance"].drop(
        columns=["scheme_name", "fund_house", "category", "plan"])
    return {
        "dim_fund": data["mutual_fund_scheme_master"], "dim_date": dim_date,
        "fact_nav": nav, "fact_transactions": tx, "fact_performance": perf, "fact_aum": aum,
        "benchmark_indices": data["benchmark_indices"],
        "category_inflows": data["category_inflows"],
        "portfolio_holdings": data["portfolio_holdings"],
        "sip_monthly": data["sip_monthly"], "industry_folios": data["mutual_fund_folios"],
    }


def load(tables):
    """Create the database from sql/schema.sql, load it and check it."""
    DB.parent.mkdir(parents=True, exist_ok=True)
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    try:
        con.executescript((SQL / "schema.sql").read_text(encoding="utf-8"))
        for name, df in tables.items():
            df.to_sql(name, con, if_exists="append", index=False)
            rows = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            if rows != len(df):
                raise ValueError(f"{name}: expected {len(df)} rows, found {rows}")
            log.info("%s: %d rows", name, rows)
        problems = con.execute("PRAGMA foreign_key_check").fetchall()
        if problems:
            raise ValueError(f"{len(problems)} foreign key problems")
        queries = (SQL / "queries.sql").read_text(encoding="utf-8").split(";")
        for query in filter(str.strip, queries):
            con.execute(query).fetchall()
        con.commit()
        log.info("Checks and queries passed")
    finally:
        con.close()


def main():
    """Run extract, transform and load."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    data = transform()
    PROCESSED.mkdir(parents=True, exist_ok=True)
    for name, df in data.items():
        df.to_csv(PROCESSED / f"{name}_cleaned.csv", index=False)
    load(build_tables(data))


if __name__ == "__main__":
    main()
