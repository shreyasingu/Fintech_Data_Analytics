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

# Check dataset shape
print("\nDataset Shape:")
print(df.shape)

# Check column names
print("\nColumn Names:")
print(df.columns.tolist())