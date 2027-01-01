"""Download NAV history for one scheme from mfapi.in.

Run:  python scripts/live_nav_fetch.py [scheme_code]
"""
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "data" / "raw" / "live_nav_data.csv"


def fetch(scheme_code="120503"):
    """Return the NAV records for a scheme as a DataFrame."""
    response = requests.get(f"https://api.mfapi.in/mf/{scheme_code}", timeout=30)
    response.raise_for_status()
    records = response.json().get("data")
    if not records:
        raise ValueError(f"No NAV data for scheme {scheme_code}")
    return pd.DataFrame(records)


def main():
    """Fetch the scheme given on the command line and save it."""
    nav = fetch(*sys.argv[1:2])
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    nav.to_csv(OUTPUT, index=False)
    print(f"Saved {len(nav)} records to {OUTPUT.name}")


if __name__ == "__main__":
    main()
