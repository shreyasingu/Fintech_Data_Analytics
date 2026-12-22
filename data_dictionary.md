# Data Dictionary

## dim_fund
Source: 01 fund master

| Column | Data type | Definition |
|---|---|---|
| amfi_code | int64 | Unique AMFI scheme code |
| fund_house | str | Asset management company |
| scheme_name | str | Name of the scheme |
| category | str | Fund category |
| sub_category | str | Fund sub-category |
| plan | str | Regular or Direct plan |
| launch_date | str | Scheme launch date |
| benchmark | str | Benchmark index |
| expense_ratio_pct | float64 | Annual fund expense, percent |
| exit_load_pct | float64 | Charge on early exit, percent |
| min_sip_amount | int64 | Minimum SIP amount |
| min_lumpsum_amount | int64 | Minimum one-time investment |
| fund_manager | str | Fund manager name |
| risk_category | str | Risk level |
| sebi_category_code | str | Category code |

## dim_date
Source: Derived from 02, 03 and 08

| Column | Data type | Definition |
|---|---|---|
| date | str | Calendar date |
| year | int32 | Calendar year |
| quarter | int32 | Calendar quarter |
| month | int32 | Month |
| day_name | str | Day of week |
| is_weekend | int64 | 1 if Saturday or Sunday |

## fact_nav
Source: 02 NAV history

| Column | Data type | Definition |
|---|---|---|
| amfi_code | int64 | Unique AMFI scheme code |
| date | str | Calendar date |
| nav | float64 | Net asset value per unit |

## fact_transactions
Source: 08 investor transactions

| Column | Data type | Definition |
|---|---|---|
| investor_id | str | Investor identifier |
| transaction_date | str | Date of transaction |
| amfi_code | int64 | Unique AMFI scheme code |
| transaction_type | str | SIP, Lumpsum or Redemption |
| amount_inr | int64 | Transaction amount in rupees |
| state | str | Investor state |
| city | str | Investor city |
| city_tier | str | City tier (T30 or B30) |
| age_group | str | Investor age band |
| gender | str | Investor gender |
| annual_income_lakh | float64 | Annual income, lakh rupees |
| payment_mode | str | Payment method |
| kyc_status | str | KYC verification status |

## fact_performance
Source: 07 scheme performance

| Column | Data type | Definition |
|---|---|---|
| amfi_code | int64 | Unique AMFI scheme code |
| return_1yr_pct | float64 | 1-year return, percent |
| return_3yr_pct | float64 | 3-year return, percent |
| return_5yr_pct | float64 | 5-year return, percent |
| benchmark_3yr_pct | float64 | Benchmark 3-year return, percent |
| alpha | float64 | Return above benchmark after adjusting for risk |
| beta | float64 | Sensitivity to market movement |
| sharpe_ratio | float64 | Return per unit of total risk |
| sortino_ratio | float64 | Return per unit of downside risk |
| std_dev_ann_pct | float64 | Annualised volatility, percent |
| max_drawdown_pct | float64 | Largest peak-to-trough fall, percent |
| aum_crore | int64 | Assets under management, crore rupees |
| expense_ratio_pct | float64 | Annual fund expense, percent |
| morningstar_rating | int64 | Star rating |
| risk_grade | str | Risk grade |
| anomaly_flag | int64 | 1 if a validation check failed |

## fact_aum
Source: 03 AUM by fund house

| Column | Data type | Definition |
|---|---|---|
| date | str | Calendar date |
| fund_house | str | Asset management company |
| aum_lakh_crore | float64 | Assets under management, lakh crore rupees |
| aum_crore | int64 | Assets under management, crore rupees |
| num_schemes | int64 | Number of schemes |
| expected_aum_crore | float64 | AUM converted from lakh crore |
| aum_difference | float64 | Reported minus expected AUM |

## benchmark_indices
Source: 10 benchmark indices

| Column | Data type | Definition |
|---|---|---|
| date | str | Calendar date |
| index_name | str | Market index name |
| close_value | float64 | Index closing value |

## category_inflows
Source: 05 category inflows

| Column | Data type | Definition |
|---|---|---|
| month | str | Month |
| category | str | Fund category |
| net_inflow_crore | float64 | Net money into the category, crore rupees |

## portfolio_holdings
Source: 09 portfolio holdings

| Column | Data type | Definition |
|---|---|---|
| amfi_code | int64 | Unique AMFI scheme code |
| stock_symbol | str | Stock ticker |
| stock_name | str | Company name |
| sector | str | Industry sector |
| weight_pct | float64 | Share of portfolio, percent |
| market_value_cr | float64 | Holding value, crore rupees |
| current_price_inr | float64 | Share price in rupees |
| portfolio_date | str | Date of holdings |

## sip_monthly
Source: 04 monthly SIP inflows

| Column | Data type | Definition |
|---|---|---|
| month | str | Month |
| sip_inflow_crore | float64 | Monthly SIP inflow, crore rupees |
| active_sip_accounts_crore | float64 | Active SIP accounts, crore |
| new_sip_accounts_lakh | float64 | New SIP accounts, lakh |
| sip_aum_lakh_crore | float64 | SIP assets, lakh crore rupees |
| yoy_growth_pct | float64 | Year-on-year growth, percent |

## industry_folios
Source: 06 industry folio count

| Column | Data type | Definition |
|---|---|---|
| month | str | Month |
| total_folios_crore | float64 | Total mutual fund folios (investor accounts), in crore |
| equity_folios_crore | float64 | Equity mutual fund folios (investor accounts), in crore |
| debt_folios_crore | float64 | Debt mutual fund folios (investor accounts), in crore |
| hybrid_folios_crore | float64 | Hybrid mutual fund folios (investor accounts), in crore |
| others_folios_crore | float64 | Other mutual fund folios (investor accounts), in crore |
