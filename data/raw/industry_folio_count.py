
import pandas as pd
import numpy as np
import os

# 1. Load dataset
df = pd.read_csv("data/raw/1788499985036-da4a0c4a-06_industry_folio_count.csv")

print("Original Dataset:")
print(df.head())

# 2. Check dataset information
print("\nDataset Shape:", df.shape)
df.info()

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Rows:", df.duplicated().sum())

# 3. Clean column names
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

# 4. Convert month column to datetime
df["month"] = pd.to_datetime(
    df["month"],
    format="%Y-%m",
    errors="coerce"
)

# 5. Convert numeric columns
numeric_columns = [
    "total_folios_crore",
    "equity_folios_crore",
    "debt_folios_crore",
    "hybrid_folios_crore",
    "others_folios_crore"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 6. Remove duplicate rows
df = df.drop_duplicates()

# 7. Handle missing values
df = df.dropna(subset=["month"])

for col in numeric_columns:
    df[col] = df[col].fillna(df[col].median())

# 8. Remove invalid negative values
for col in numeric_columns:
    df = df[df[col] >= 0]

# 9. Check duplicate months
print("\nDuplicate Months:")
print(df[df.duplicated(subset=["month"], keep=False)])

# 10. Sort dataset
df = df.sort_values(
    by="month"
).reset_index(drop=True)

# 11. Validate total folios
df["calculated_total"] = df[
    [
        "equity_folios_crore",
        "debt_folios_crore",
        "hybrid_folios_crore",
        "others_folios_crore"
    ]
].sum(axis=1)

df["total_difference"] = (
    df["total_folios_crore"] - df["calculated_total"]
)

print("\nTotal Folios Validation:")
print(df[["month", "total_folios_crore", "calculated_total", "total_difference"]])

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
    "data/processed/mutual_fund_folios_cleaned.csv",
    index=False
)

print("\nFolios Dataset Cleaning Completed!")
print("Saved in data/processed folder.")
