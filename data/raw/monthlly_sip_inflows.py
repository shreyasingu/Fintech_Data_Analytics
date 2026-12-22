
import pandas as pd
import numpy as np
import os

# 1. Load dataset
df = pd.read_csv("data/raw/1788499984405-d702a6c6-04_monthly_sip_inflows.csv")

print("Original Dataset:")
print(df.head())

# 2. Check dataset information
print("\nDataset Shape:", df.shape)
print("\nDataset Information:")
print(df.info())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Rows:", df.duplicated().sum())

# 3. Clean column names
df.columns = df.columns.str.strip().str.lower()

# 4. Convert month column into datetime
df["month"] = pd.to_datetime(
    df["month"],
    format="%Y-%m",
    errors="coerce"
)

# 5. Convert numeric columns
numeric_columns = [
    "sip_inflow_crore",
    "active_sip_accounts_crore",
    "new_sip_accounts_lakh",
    "sip_aum_lakh_crore",
    "yoy_growth_pct"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 6. Remove duplicate rows
df = df.drop_duplicates()

# 7. Handle missing values
# Keep missing YoY growth as NaN because
# the first year has no supplied YoY figures.

for col in numeric_columns:
    if col != "yoy_growth_pct":
        df[col] = df[col].fillna(df[col].median())

# 8. Check invalid negative values
for col in numeric_columns:
    df.loc[df[col] < 0, col] = np.nan

# 9. Check unusual values
print("\nNew SIP Accounts - Values above 20:")
print(df[df["new_sip_accounts_lakh"] > 20])

# 10. Sort data by month
df = df.sort_values("month").reset_index(drop=True)

# 11. Final missing value check
print("\nMissing Values After Cleaning:")
print(df.isnull().sum())

print("\nFinal Dataset Shape:", df.shape)

print("\nCleaned Dataset:")
print(df.head())

# 12. Save cleaned dataset
os.makedirs("data/processed", exist_ok=True)

df.to_csv(
    "data/processed/sip_monthly_cleaned.csv",
    index=False
)

print("\nSIP Dataset Cleaning Completed!")
print("Saved in data/processed/sip_monthly_cleaned.csv")
