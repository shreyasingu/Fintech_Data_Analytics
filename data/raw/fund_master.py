
import pandas as pd
import numpy as np
import os

# ==========================================
# 1. LOAD DATASET
# ==========================================

df = pd.read_csv("data/raw/1788499983024-b042c300-01_fund_master.csv")

print("\n========== ORIGINAL DATASET ==========")
print(df.head())
print("\nDataset Shape:", df.shape)


# ==========================================
# 2. CLEAN COLUMN NAMES
# ==========================================

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

print("\nColumn Names:")
print(df.columns.tolist())


# ==========================================
# 3. CHECK DUPLICATE RECORDS
# ==========================================

print("\nDuplicate Rows:", df.duplicated().sum())

df = df.drop_duplicates()

print("Duplicate AMFI Codes:",
      df["amfi_code"].duplicated().sum())

# Remove duplicate AMFI codes
df = df.drop_duplicates(
    subset=["amfi_code"],
    keep="first"
)


# ==========================================
# 4. HANDLE MISSING VALUES
# ==========================================

print("\nMissing Values Before Cleaning:")
print(df.isnull().sum())

# Remove rows with missing identifiers
df = df.dropna(
    subset=["amfi_code", "scheme_name"]
)

# Numerical columns
numeric_cols = [
    "amfi_code",
    "expense_ratio_pct",
    "exit_load_pct",
    "min_sip_amount",
    "min_lumpsum_amount"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# Fill missing numerical values with median
for col in numeric_cols:
    if col != "amfi_code":
        if df[col].notna().any():
            df[col] = df[col].fillna(
                df[col].median()
            )

# Categorical columns
categorical_cols = [
    "fund_house",
    "scheme_name",
    "category",
    "sub_category",
    "plan",
    "benchmark",
    "fund_manager",
    "risk_category",
    "sebi_category_code"
]

for col in categorical_cols:
    df[col] = (
        df[col]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

    df[col] = df[col].fillna("Unknown")


# ==========================================
# 5. CLEAN DATE COLUMN
# ==========================================

df["launch_date"] = pd.to_datetime(
    df["launch_date"],
    errors="coerce"
)

print("\nInvalid Launch Dates:")
print(df["launch_date"].isna().sum())


# ==========================================
# 6. STANDARDIZE TEXT VALUES
# ==========================================

text_cols = [
    "fund_house",
    "category",
    "sub_category",
    "plan",
    "risk_category",
    "sebi_category_code"
]

for col in text_cols:
    df[col] = df[col].str.strip()

df["plan"] = df["plan"].str.title()

df["category"] = df["category"].str.title()

df["risk_category"] = df["risk_category"].str.title()


# ==========================================
# 7. CORRECT DATA TYPES
# ==========================================

df["amfi_code"] = df["amfi_code"].astype("Int64")

df["min_sip_amount"] = (
    df["min_sip_amount"].round().astype("Int64")
)

df["min_lumpsum_amount"] = (
    df["min_lumpsum_amount"].round().astype("Int64")
)


# ==========================================
# 8. VALIDATE NUMERICAL VALUES
# ==========================================

# Expense ratio cannot be negative
df.loc[
    df["expense_ratio_pct"] < 0,
    "expense_ratio_pct"
] = np.nan

# Exit load cannot be negative
df.loc[
    df["exit_load_pct"] < 0,
    "exit_load_pct"
] = np.nan

# SIP amount cannot be negative
df.loc[
    df["min_sip_amount"] < 0,
    "min_sip_amount"
] = np.nan

# Lumpsum amount cannot be negative
df.loc[
    df["min_lumpsum_amount"] < 0,
    "min_lumpsum_amount"
] = np.nan


# ==========================================
# 9. CHECK FINAL DATA QUALITY
# ==========================================

print("\n========== CLEANED DATASET ==========")

print("\nMissing Values After Cleaning:")
print(df.isnull().sum())

print("\nDuplicate Rows After Cleaning:")
print(df.duplicated().sum())

print("\nDataset Information:")
df.info()

print("\nStatistical Summary:")
print(df.describe())


# ==========================================
# 10. SAVE CLEANED DATASET
# ==========================================

os.makedirs("data/processed", exist_ok=True)

output_path = (
    "data/processed/"
    "mutual_fund_scheme_master_cleaned.csv"
)

df.to_csv(
    output_path,
    index=False
)

print("\n======================================")
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("======================================")

print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

print("\nCleaned Dataset Saved At:")
print(os.path.abspath(output_path))
