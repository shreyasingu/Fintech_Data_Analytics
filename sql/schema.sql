-- Star schema for bluestock_mf.db (SQLite)
CREATE TABLE dim_fund (
    amfi_code INTEGER PRIMARY KEY,
    fund_house TEXT, scheme_name TEXT, category TEXT, sub_category TEXT, plan TEXT,
    launch_date TEXT, benchmark TEXT, expense_ratio_pct REAL, exit_load_pct REAL,
    min_sip_amount REAL, min_lumpsum_amount REAL, fund_manager TEXT,
    risk_category TEXT, sebi_category_code TEXT
);
CREATE TABLE dim_date (
    date TEXT PRIMARY KEY,
    year INTEGER, quarter INTEGER, month INTEGER, day_name TEXT, is_weekend INTEGER
);
CREATE TABLE fact_nav (
    amfi_code INTEGER REFERENCES dim_fund(amfi_code),
    date TEXT REFERENCES dim_date(date),
    nav REAL CHECK (nav > 0),
    PRIMARY KEY (amfi_code, date)
);
CREATE TABLE fact_transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id TEXT,
    transaction_date TEXT REFERENCES dim_date(date),
    amfi_code INTEGER REFERENCES dim_fund(amfi_code),
    transaction_type TEXT, amount_inr REAL CHECK (amount_inr > 0),
    state TEXT, city TEXT, city_tier TEXT, age_group TEXT, gender TEXT,
    annual_income_lakh REAL, payment_mode TEXT, kyc_status TEXT
);
CREATE TABLE fact_performance (
    amfi_code INTEGER PRIMARY KEY REFERENCES dim_fund(amfi_code),
    return_1yr_pct REAL, return_3yr_pct REAL, return_5yr_pct REAL, benchmark_3yr_pct REAL,
    alpha REAL, beta REAL, sharpe_ratio REAL, sortino_ratio REAL,
    std_dev_ann_pct REAL, max_drawdown_pct REAL, aum_crore REAL, expense_ratio_pct REAL,
    morningstar_rating INTEGER, risk_grade TEXT, anomaly_flag INTEGER
);
CREATE TABLE fact_aum (
    date TEXT REFERENCES dim_date(date),
    fund_house TEXT, aum_lakh_crore REAL, aum_crore REAL, num_schemes INTEGER,
    expected_aum_crore REAL, aum_difference REAL,
    PRIMARY KEY (date, fund_house)
);
-- Supporting tables
CREATE TABLE benchmark_indices (date TEXT, index_name TEXT, close_value REAL, PRIMARY KEY (date, index_name));
CREATE TABLE category_inflows (month TEXT, category TEXT, net_inflow_crore REAL, PRIMARY KEY (month, category));
CREATE TABLE portfolio_holdings (
    amfi_code INTEGER REFERENCES dim_fund(amfi_code),
    stock_symbol TEXT, stock_name TEXT, sector TEXT, weight_pct REAL,
    market_value_cr REAL, current_price_inr REAL, portfolio_date TEXT
);
CREATE TABLE sip_monthly (
    month TEXT PRIMARY KEY, sip_inflow_crore REAL, active_sip_accounts_crore REAL,
    new_sip_accounts_lakh REAL, sip_aum_lakh_crore REAL, yoy_growth_pct REAL
);
-- industry_folios is created by scripts/etl_pipeline.py from the raw folio file
