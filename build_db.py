"""Run from the project folder: python build_db.py"""
import glob
import os
import sqlite3
import pandas as pd
from sqlalchemy import create_engine

P = "data/processed/"

def read(name):
    return pd.read_csv(P + name + ".csv")

def iso(s):
    return pd.to_datetime(s).dt.strftime("%Y-%m-%d")

# 1. NAV: parse dates, sort, deduplicate, forward-fill weekends/holidays, NAV > 0
nav = read("nav_history_cleaned")
nav["date"] = pd.to_datetime(nav["date"])
nav = nav.drop_duplicates(["amfi_code", "date"]).sort_values(["amfi_code", "date"])
parts = []
for code, g in nav.groupby("amfi_code"):
    s = g.set_index("date")["nav"]
    s = s.where(s > 0).reindex(pd.date_range(s.index.min(), s.index.max())).ffill()
    parts.append(pd.DataFrame({"amfi_code": code, "date": s.index, "nav": s.values}))
nav = pd.concat(parts).dropna(subset=["nav"])
nav["date"] = iso(nav["date"])
nav.to_csv(P + "nav_history_cleaned.csv", index=False)

# 2. Transactions: standard types, amount > 0, dates, KYC values
tx = read("investor_transactions_cleaned")
types = {"sip": "SIP", "lumpsum": "Lumpsum", "lump sum": "Lumpsum", "redemption": "Redemption"}
clean_type = tx["transaction_type"].str.strip().str.lower().map(types)
print("Unknown transaction types:", clean_type.isna().sum())
tx["transaction_type"] = clean_type.fillna(tx["transaction_type"])
print("Rows removed (amount <= 0):", (~(tx["amount_inr"] > 0)).sum())
tx = tx[tx["amount_inr"] > 0].copy()
tx["transaction_date"] = iso(tx["transaction_date"])
tx["kyc_status"] = tx["kyc_status"].str.strip().str.title()
print("KYC values (check these):\n", tx["kyc_status"].value_counts(dropna=False))
tx.to_csv(P + "investor_transactions_cleaned.csv", index=False)

# 3. Performance: numeric returns, expense ratio 0.1-2.5, flag anomalies
perf = read("scheme_performance_cleaned")
returns = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct"]
perf[returns] = perf[returns].apply(pd.to_numeric, errors="coerce")
bad = perf[returns].isna().any(axis=1) | ~perf["expense_ratio_pct"].between(0.1, 2.5)
perf["anomaly_flag"] = bad.astype(int)
print("Anomalies flagged in scheme performance:", bad.sum())
perf.to_csv(P + "scheme_performance_cleaned.csv", index=False)

# 4. Folios: rebuild from the correct raw file
folio = pd.read_csv(glob.glob("data/raw/*06_industry_folio*.csv")[0])
folio.columns = folio.columns.str.strip().str.lower().str.replace(" ", "_")
folio = folio.dropna(how="all").drop_duplicates()
folio.to_csv(P + "mutual_fund_folios_cleaned.csv", index=False)
print("Folio columns:", list(folio.columns))

# 5. Other tables
fund = read("mutual_fund_scheme_master_cleaned")
aum = read("mutual_fund_aum_cleaned")
aum["date"] = iso(aum["date"])

d = pd.to_datetime(pd.concat([nav["date"], tx["transaction_date"], aum["date"]]).drop_duplicates()).sort_values()
dates = pd.DataFrame({
    "date": d.dt.strftime("%Y-%m-%d"), "year": d.dt.year, "quarter": d.dt.quarter,
    "month": d.dt.month, "day_name": d.dt.day_name(), "is_weekend": (d.dt.dayofweek >= 5).astype(int)})

perf_cols = ["amfi_code"] + returns + ["alpha", "beta", "sharpe_ratio", "sortino_ratio",
    "std_dev_ann_pct", "max_drawdown_pct", "aum_crore", "expense_ratio_pct",
    "morningstar_rating", "risk_grade", "anomaly_flag"]

tables = {
    "dim_fund": fund, "dim_date": dates, "fact_nav": nav, "fact_transactions": tx,
    "fact_performance": perf[perf_cols], "fact_aum": aum,
    "benchmark_indices": read("benchmark_indices_cleaned"),
    "category_inflows": read("category_inflows_cleaned"),
    "portfolio_holdings": read("portfolio_holdings_cleaned"),
    "sip_monthly": read("sip_monthly_cleaned"),
    "industry_folios": folio,
}

# 6. Create schema and load
if os.path.exists("bluestock_mf.db"):
    os.remove("bluestock_mf.db")
con = sqlite3.connect("bluestock_mf.db")
con.executescript(open("schema.sql", encoding="utf-8").read())
con.close()
engine = create_engine("sqlite:///bluestock_mf.db")
for name, df in tables.items():
    df.to_sql(name, engine, if_exists="append", index=False)

# 7. Verify row counts, keys and queries
print("\nTable: CSV rows / database rows")
con = sqlite3.connect("bluestock_mf.db")
for name, df in tables.items():
    n = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
    print(f"{name}: {len(df)} / {n}", "OK" if n == len(df) else "MISMATCH")
print("Foreign key problems:", len(con.execute("PRAGMA foreign_key_check").fetchall()))
queries = [q for q in open("queries.sql", encoding="utf-8").read().split(";") if q.strip()]
for q in queries:
    con.execute(q).fetchall()
print(len(queries), "queries ran successfully")
con.close()

# 8. Data dictionary
meaning = {
 "amfi_code": "Unique AMFI scheme code", "fund_house": "Asset management company",
 "scheme_name": "Name of the scheme", "category": "Fund category", "sub_category": "Fund sub-category",
 "plan": "Regular or Direct plan", "launch_date": "Scheme launch date", "benchmark": "Benchmark index",
 "expense_ratio_pct": "Annual fund expense, percent", "exit_load_pct": "Charge on early exit, percent",
 "min_sip_amount": "Minimum SIP amount", "min_lumpsum_amount": "Minimum one-time investment",
 "fund_manager": "Fund manager name", "risk_category": "Risk level", "sebi_category_code": "Category code",
 "date": "Calendar date", "year": "Calendar year", "quarter": "Calendar quarter", "month": "Month",
 "day_name": "Day of week", "is_weekend": "1 if Saturday or Sunday", "nav": "Net asset value per unit",
 "investor_id": "Investor identifier", "transaction_date": "Date of transaction",
 "transaction_type": "SIP, Lumpsum or Redemption", "amount_inr": "Transaction amount in rupees",
 "state": "Investor state", "city": "Investor city", "city_tier": "City tier (T30 or B30)",
 "age_group": "Investor age band", "gender": "Investor gender", "annual_income_lakh": "Annual income, lakh rupees",
 "payment_mode": "Payment method", "kyc_status": "KYC verification status",
 "return_1yr_pct": "1-year return, percent", "return_3yr_pct": "3-year return, percent",
 "return_5yr_pct": "5-year return, percent", "benchmark_3yr_pct": "Benchmark 3-year return, percent",
 "alpha": "Return above benchmark after adjusting for risk", "beta": "Sensitivity to market movement",
 "sharpe_ratio": "Return per unit of total risk", "sortino_ratio": "Return per unit of downside risk",
 "std_dev_ann_pct": "Annualised volatility, percent", "max_drawdown_pct": "Largest peak-to-trough fall, percent",
 "aum_crore": "Assets under management, crore rupees", "aum_lakh_crore": "Assets under management, lakh crore rupees",
 "morningstar_rating": "Star rating", "risk_grade": "Risk grade", "anomaly_flag": "1 if a validation check failed",
 "num_schemes": "Number of schemes", "expected_aum_crore": "AUM converted from lakh crore",
 "aum_difference": "Reported minus expected AUM", "index_name": "Market index name",
 "close_value": "Index closing value", "net_inflow_crore": "Net money into the category, crore rupees",
 "stock_symbol": "Stock ticker", "stock_name": "Company name", "sector": "Industry sector",
 "weight_pct": "Share of portfolio, percent", "market_value_cr": "Holding value, crore rupees",
 "current_price_inr": "Share price in rupees", "portfolio_date": "Date of holdings",
 "sip_inflow_crore": "Monthly SIP inflow, crore rupees", "active_sip_accounts_crore": "Active SIP accounts, crore",
 "new_sip_accounts_lakh": "New SIP accounts, lakh", "sip_aum_lakh_crore": "SIP assets, lakh crore rupees",
 "yoy_growth_pct": "Year-on-year growth, percent"}
source = {"dim_fund": "01 fund master", "dim_date": "Derived from 02, 03 and 08", "fact_nav": "02 NAV history",
 "fact_aum": "03 AUM by fund house", "sip_monthly": "04 monthly SIP inflows",
 "category_inflows": "05 category inflows", "industry_folios": "06 industry folio count",
 "fact_performance": "07 scheme performance", "fact_transactions": "08 investor transactions",
 "portfolio_holdings": "09 portfolio holdings", "benchmark_indices": "10 benchmark indices"}
with open("data_dictionary.md", "w", encoding="utf-8") as f:
    f.write("# Data Dictionary\n")
    for name, df in tables.items():
        f.write(f"\n## {name}\nSource: {source[name]}\n\n| Column | Data type | Definition |\n|---|---|---|\n")
        for c in df.columns:
            f.write(f"| {c} | {df[c].dtype} | {meaning.get(c, 'TODO: add definition')} |\n")
print("data_dictionary.md created")
