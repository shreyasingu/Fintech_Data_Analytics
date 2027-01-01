# Bluestock Mutual Fund Analytics

## Project overview
Capstone project that cleans mutual fund data, stores it in SQLite, measures fund performance and risk, and presents the results in a Power BI dashboard.

Team: Shreya Singu, Gayatri Mhamane, Satyanarayana Raja Varma Chekuri

## Setup
Requires Python 3.10 or later.

    git clone https://github.com/shreyasingu/Fintech_Data_Analytics
    cd Fintech_Data_Analytics
    pip install -r requirements.txt

To run the notebooks, also install `jupyter matplotlib seaborn plotly kaleido`.

## How to run the ETL

    python run_pipeline.py

This reads `data/raw`, writes cleaned files to `data/processed`, builds `data/db/bluestock_mf.db` and saves `data/processed/performance_metrics.csv`. The database is not committed; its structure is in `sql/schema.sql`.

Other scripts:

    python scripts/recommender.py Low        # or Moderate, High
    python scripts/live_nav_fetch.py 120503  # needs internet

## How to open the dashboard
Install Power BI Desktop and open `dashboard/fintech projct.pbix`. Pages: Industry Overview, Fund Performance, Investor Analytics, SIP & Market Trends, NAV Detail. If Power BI cannot find the data, go to Transform data > Data source settings and point it to your `data/processed` folder.

## Dataset descriptions
| Raw file | Description |
|---|---|
| 01_fund_master | Scheme details: fund house, category, plan, risk |
| 02_nav_history | Daily NAV per scheme |
| 03_aum_by_fund_house | Quarterly assets by fund house |
| 04_monthly_sip_inflows | Monthly SIP statistics |
| 05_category_inflows | Monthly net inflow by category |
| 06_industry_folio_count | Investor folio counts |
| 07_scheme_performance | Supplied returns and risk ratios |
| 08_investor_transactions | SIP, lumpsum and redemption records |
| 09_portfolio_holdings | Stock holdings of equity schemes |
| 10_benchmark_indices | Index closing values |

Column definitions: `data_dictionary.md`.

## Folders
- `Notebooks/` EDA, performance and advanced analytics
- `scripts/` ETL, metrics, recommender, NAV download
- `sql/` schema and queries
- `dashboard/` Power BI file
- `reports/` final report, presentation and dashboard images

## Limitations
The data appears to be synthetic (daily returns barely correlate with market indices). Do not use the results for investment decisions.
