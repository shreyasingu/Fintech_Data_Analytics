import pandas as pd
df = pd.read_csv("data/raw/1788499982615-f9647ab2-10_benchmark_indices.csv")
print("Original Dataset Shape:", df.shape)

print("Column Names:")
print(df.columns.tolist())

print("Missing Values:")
print(df.isnull().sum())

print("Duplicate Rows:", df.duplicated().sum())

print("First 5 Rows:")
print(df.head())
# Data Cleaning

# Convert date column to datetime
df["date"] = pd.to_datetime(df["date"], errors="coerce")

# Convert close_value to numeric
df["close_value"] = pd.to_numeric(df["close_value"], errors="coerce")

# Remove rows with missing important values
df = df.dropna(subset=["date", "index_name", "close_value"])

# Remove duplicate records
df = df.drop_duplicates()

# Sort data by date
df = df.sort_values(by="date")

# Reset index
df = df.reset_index(drop=True)

# Save cleaned dataset
df.to_csv("data/processed/benchmark_indices_cleaned.csv", index=False)

print("Benchmark data cleaning completed!")
print("Final Dataset Shape:", df.shape)
print(df.head())
