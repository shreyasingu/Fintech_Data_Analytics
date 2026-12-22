import pandas as pd
import numpy as np
df = pd.read_csv("data/raw/1788499985420-bb134abf-07_scheme_performance.csv")
print("First 5 rows:")
print(df.head())

print("Dataset Shape:")
print(df.shape)

print("Column Names:")
print(df.columns)

print("Dataset Information:")
df.info()

print("Missing Values:")
print(df.isnull().sum())

print("Duplicate Rows:")
print(df.duplicated().sum())
df = df.drop_duplicates()

print("Duplicates after cleaning:")
print(df.duplicated().sum())
print(df.isnull().sum())

# Remove rows where important columns are missing
df = df.dropna(subset=["amfi_code", "scheme_name"])

# Fill missing numerical values with median
numeric_cols = df.select_dtypes(include=np.number).columns

for col in numeric_cols:
    df[col] = df[col].fillna(df[col].median())

# Fill missing categorical values
categorical_cols = df.select_dtypes(include="object").columns

for col in categorical_cols:
    df[col] = df[col].fillna("Unknown")
    df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)
    df["amfi_code"] = df["amfi_code"].astype("Int64")

df["scheme_name"] = df["scheme_name"].astype("string")

df["fund_house"] = df["fund_house"].astype("string")

df["category"] = df["category"].astype("string")

df["plan"] = df["plan"].astype("string")
print(df.describe())

print(df["category"].value_counts())

print(df["plan"].value_counts())

print(df["risk_grade"].value_counts())
df.to_csv(
    "data/processed/scheme_performance.csv",
    index=False
)

print("Data cleaning completed successfully!")
