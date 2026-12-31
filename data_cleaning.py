import os
import pandas as pd
#Define project folder
BASE_DIR = os.getcwd()
#Define raw data folder
RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "raw")
#List all CSV files
files = os.listdir(RAW_DATA_PATH)
print("Available CSV files:")
for file in files:
    if file.endswith(".csv"):
        print(file)


# Existing code
import os
import pandas as pd

BASE_DIR = os.getcwd()
RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "raw")

files = os.listdir(RAW_DATA_PATH)

print("Available CSV files:")

for file in files:
    if file.endswith(".csv"):
        print(file)


# New code - Read CSV file
first_file = files[0]

file_path = os.path.join(RAW_DATA_PATH, first_file)

df = pd.read_csv(file_path)
#Convert transaction date
if "transaction_date" in df.columns:
    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )
    # Convert AMFI code to string
    if "amfi_code" in df.columns:
        df["amfi_code"] = df["amfi_code"].astype(object)
    
    print("\nUpdated AMFI Code Type:")
    print(df["amfi_code"].dtype)
    print("\nInvalid Dates Count:")
    print(df["transaction_date"].isna().sum())
    print("\nUpdated Date Type:")
    print(df["transaction_date"].dtype)
    print("\nAMFI Code Information:")
print(df["amfi_code"].head())
print("Data Type:", df["amfi_code"].dtype)
print("Unique AMFI Codes:", df["amfi_code"].nunique())
    

print("\nFirst 5 rows:")
print(df.head())

print("\nDataset Information:")
print(df.info())

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check duplicate rows
print("\nDuplicate Rows:")
print(df.duplicated().sum())
print("\nMissing Values Total:")
print(df.isnull().sum().sum())
print("\nData Type Validation:")
for column in df.columns:
    print(column, ":",df[column].dtype)

print("\nDuplicate Count:")
print(df.duplicated().sum())

# Check dataset shape
print("\nDataset Shape:")
print(df.shape)

# Check column names
print("\nColumn Names:")
print(df.columns.tolist())
print("\nTransaction Types:")
print(df["transaction_type"].value_counts())
print("\nInvalid Amounts:")
print((df["amount_inr"] <= 0).sum())
print("\nKYC Status:")
print(df["kyc_status"].value_counts())
# Save cleaned transaction dataset

output_path = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "investor_transactions_cleaned.csv"
)

df.to_csv(output_path, index=False)

print("Cleaned transaction dataset saved successfully!")