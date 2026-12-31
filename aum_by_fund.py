
import pandas as pd
import numpy as np
import os

# 1. Load dataset
df = pd.read_csv("data/raw/1788499984134-b0cbf625-03_aum_by_fund_house.csv")

print("Original Dataset:")
print(df.head())

# 2. Check dataset information
print("\nDataset Shape:", df.shape)
print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Rows:", df.duplicated().sum())

# 3. Clean column names
df.columns = df.columns.str.strip().str.lower()

# 4. Remove extra spaces
df["fund_house"] = df["fund_house"].str.strip()

# 5. Convert date column to datetime
df["date"] = pd.to_datetime(df["date"], errors="coerce")

# 6. Convert numeric columns to numeric data types
numeric_columns = [
    "aum_lakh_crore",
    "aum_crore",
    "num_schemes"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 7. Remove duplicate records
df = df.drop_duplicates()

# 8. Handle missing values
df = df.dropna(subset=["date", "fund_house"])

for col in numeric_columns:
    df[col] = df[col].fillna(df[col].median())

# 9. Remove invalid records
df = df[
    (df["aum_lakh_crore"] >= 0) &
    (df["aum_crore"] >= 0) &
    (df["num_schemes"] >= 0)
]

# 10. Check AUM consistency
df["expected_aum_crore"] = df["aum_lakh_crore"] * 100000

df["aum_difference"] = (
    df["aum_crore"] - df["expected_aum_crore"]
)

print("\nAUM Consistency Check:")
print(df["aum_difference"].describe())

# 11. Sort dataset
df = df.sort_values(
    by=["date", "fund_house"]
).reset_index(drop=True)

# 12. Final validation
print("\nCleaned Dataset:")
print(df.head())

print("\nFinal Shape:", df.shape)
print("\nMissing Values After Cleaning:")
print(df.isnull().sum())

print("\nDuplicate Rows After Cleaning:")
print(df.duplicated().sum())

# 13. Save cleaned dataset
os.makedirs("data/processed", exist_ok=True)

df.to_csv(
    "data/processed/mutual_fund_aum_cleaned.csv",
    index=False
)

print("\nData cleaning completed successfully!")
print("Saved in data/processed/mutual_fund_aum_cleaned.csv")
