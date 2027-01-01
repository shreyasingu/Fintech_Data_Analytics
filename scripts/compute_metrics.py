"""Compute CAGR, volatility, Sharpe, Beta, VaR and CVaR for every scheme.

Run:  python scripts/compute_metrics.py  (after etl_pipeline.py)
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
RISK_FREE = 0.065
TRADING_DAYS = 252


def daily_returns():
    """Daily fund and NIFTY100 returns on market days only."""
    nav = pd.read_csv(PROCESSED / "nav_history_cleaned.csv", parse_dates=["date"])
    bench = pd.read_csv(PROCESSED / "benchmark_indices_cleaned.csv", parse_dates=["date"])
    index = bench[bench["index_name"] == "NIFTY100"].set_index("date")["close_value"].sort_index()
    prices = nav.pivot(index="date", columns="amfi_code", values="nav")
    prices = prices.reindex(index.index).ffill()
    return prices, prices.pct_change().iloc[1:], index.pct_change().iloc[1:]


def metrics():
    """Return one row of performance and risk measures per scheme."""
    prices, returns, market = daily_returns()
    n_days = len(returns)
    var95 = returns.quantile(0.05)
    table = pd.DataFrame({
        "cagr_pct": ((prices.iloc[-1] / prices.iloc[0]) ** (TRADING_DAYS / n_days) - 1) * 100,
        "volatility_pct": returns.std() * np.sqrt(TRADING_DAYS) * 100,
        "sharpe": (returns.mean() * TRADING_DAYS - RISK_FREE)
                  / (returns.std() * np.sqrt(TRADING_DAYS)),
        "beta": returns.apply(lambda r: r.cov(market)) / market.var(),
        "var_95_pct": var95 * 100,
        "cvar_95_pct": returns[returns <= var95].mean() * 100,
        "max_drawdown_pct": (prices / prices.cummax() - 1).min() * 100,
    })
    funds = pd.read_csv(PROCESSED / "mutual_fund_scheme_master_cleaned.csv").set_index("amfi_code")
    table = funds[["scheme_name", "sub_category", "plan"]].join(table)
    return table.sort_values("sharpe", ascending=False)


def main():
    """Save the metrics table to data/processed/performance_metrics.csv."""
    table = metrics()
    table.round(4).to_csv(PROCESSED / "performance_metrics.csv")
    print(f"Saved metrics for {len(table)} schemes")


if __name__ == "__main__":
    main()
