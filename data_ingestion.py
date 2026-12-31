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
print(df.head(10))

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
# =====================================
# LIVE MUTUAL FUND NAV DATA USING MFAPI
# =====================================

import requests
import pandas as pd
import os

# Create folder
os.makedirs("data/raw", exist_ok=True)

# MFAPI URL for one sample mutual fund
url = "https://api.mfapi.in/mf/120503"

# Send API request
response = requests.get(url, timeout=30)

# Check API response
response.raise_for_status()

# Convert JSON response
data = response.json()

# Extract NAV records
nav_df = pd.DataFrame(data["data"])

# Save NAV data as CSV
nav_df.to_csv(
    "data/raw/live_nav_data.csv",
    index=False
)

# Display results
print("\nLive NAV data fetched successfully!")

print("\nNAV Data:")
print(nav_df.head(10))

print("\nTotal NAV Records:", len(nav_df))
print("Latest NAV records")
print(nav_df.head(5))