import pandas as pd

# Load raw portfolio dataset
df = pd.read_csv(
    "data/raw/1788499982117-e3d6ab98-09_portfolio_holdings.csv"
)

print("Original Dataset Shape:", df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Rows:")
print(df.duplicated().sum())

print("\nData Types:")
print(df.dtypes)

print("\nFirst 5 Rows:")
print(df.head())

df = df.drop_duplicates()
df = df.dropna()
df.to_csv("data/processed/portfolio_holdings_cleaned.csv", index=False)

print("Portfolio dataset cleaned successfully!")
print("Cleaned Dataset Shape:", df.shape)