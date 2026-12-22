
import pandas as pd
import numpy as np

# 1. Load dataset
df = pd.read_csv("data/raw/1788499983331-4389156d-02_nav_history.csv")

# 2. Display original dataset
print("Original Dataset:")
print(df.head())

print("\nDataset Shape:", df.shape)

# 3. Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 4. Check duplicate rows
print("\nDuplicate Rows:", df.duplicated().sum())

# 5. Remove duplicate rows
df = df.drop_duplicates()

# 6. Clean column names
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

# 7. Remove extra spaces from text columns
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip()

# 8. Replace empty strings with NaN
df = df.replace(r"^\s*$", np.nan, regex=True)

# 9. Handle missing values
for col in df.columns:

    if pd.api.types.is_numeric_dtype(df[col]):
        df[col] = df[col].fillna(df[col].median())

    else:
        if df[col].notna().any():
            df[col] = df[col].fillna(df[col].mode()[0])

# 10. Check and remove duplicate columns
df = df.loc[:, ~df.columns.duplicated()]

# 11. Display cleaned dataset
print("\nCleaned Dataset:")
print(df.head())

print("\nMissing Values After Cleaning:")
print(df.isnull().sum())

print("\nDuplicate Rows After Cleaning:")
print(df.duplicated().sum())

# 12. Save cleaned dataset
df.to_csv("data/processed/nav_history_cleaned.csv", index=False)

print("Dataset saved successfully in data/processed folder!")
print("File saved successfully!")

print("\nDataset Cleaning Completed Successfully!")
print("Cleaned dataset saved successfully.")
