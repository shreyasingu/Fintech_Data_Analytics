
import pandas as pd
import numpy as np
import os

# 1. Load dataset
df = pd.read_csv(
    "data/raw/category_net_inflow.csv",
    sep=",",
    engine="python"
)

print("Original Dataset:")
print(df.head())

# 2. Check dataset
print("\nDataset Shape:", df.shape)
print("\nDataset Information:")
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

# 4. Clean category names
df["category"] = df["category"].str.strip()

# 5. Convert month into datetime
df["month"] = pd.to_datetime(
    df["month"],
    format="%Y-%m",
    errors="coerce"
)

# 6. Convert net inflow into numeric
df["net_inflow_crore"] = pd.to_numeric(
    df["net_inflow_crore"],
    errors="coerce"
)

# 7. Remove duplicate records
df = df.drop_duplicates()

# 8. Handle missing values
df = df.dropna(subset=["month", "category"])

df["net_inflow_crore"] = df["net_inflow_crore"].fillna(
    df["net_inflow_crore"].median()
)

# 9. Check invalid negative values
df = df[df["net_inflow_crore"] >= 0]

# 10. Remove duplicate month-category combinations
df = df.drop_duplicates(
    subset=["month", "category"],
    keep="first"
)

# 11. Sort dataset
df = df.sort_values(
    by=["month", "category"]
).reset_index(drop=True)

# 12. Final validation
print("\nCleaned Dataset:")
print(df.head())

print("\nFinal Dataset Shape:", df.shape)

print("\nMissing Values After Cleaning:")
print(df.isnull().sum())

print("\nDuplicate Rows After Cleaning:")
print(df.duplicated().sum())

# 13. Save cleaned dataset
os.makedirs("data/processed", exist_ok=True)

df.to_csv(
    "data/processed/category_net_inflow_cleaned.csv",
    index=False
)

print("\nCategory-wise Net Inflow Cleaning Completed!")
print("File saved in data/processed folder.")
