"""Suggest three funds by Sharpe ratio for a risk appetite.

Run:  python scripts/recommender.py Low|Moderate|High
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed" / "scheme_performance_cleaned.csv"
RISK_MAP = {"low": ["Low"],
            "moderate": ["Moderate", "Moderately High"],
            "high": ["High", "Very High"]}


def recommend(appetite):
    """Return the top three schemes (supplied Sharpe ratio) for the appetite."""
    key = appetite.strip().lower()
    if key not in RISK_MAP:
        raise ValueError("Choose Low, Moderate or High")
    df = pd.read_csv(DATA)
    matches = df[df["risk_grade"].isin(RISK_MAP[key])]
    return matches.nlargest(3, "sharpe_ratio")[["scheme_name", "risk_grade", "sharpe_ratio"]]


if __name__ == "__main__":
    choice = sys.argv[1] if len(sys.argv) > 1 else input("Low / Moderate / High: ")
    print(recommend(choice).to_string(index=False))
