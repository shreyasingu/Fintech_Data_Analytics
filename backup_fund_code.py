print("HELLO - PYTHON FILE IS RUNNING")
import pandas as pd
from pathlib import Path

print("Fund Master Cleaning Started")

# Check current project location
print("Current folder:", Path.cwd())

# Locate raw folder
raw_folder = Path("data/raw")

print("Raw folder exists:", raw_folder.exists())

# List all CSV files
csv_files = list(raw_folder.glob("*.csv"))

print("\nCSV files found:")
for file in csv_files:
    print(file.name)

# Find Fund Master file
fund_files = list(raw_folder.glob("*fund_master*.csv"))

print("\nFund Master files:", len(fund_files))

if len(fund_files) == 0:
    print("Fund Master file not found!")
else:
    df = pd.read_csv(fund_files[0], engine="python", on_bad_lines="warn")

    print("\nOriginal Dataset Shape:", df.shape)
    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Rows:", df.duplicated().sum())

    print("\nFirst 5 Rows:")
    print(df.head())