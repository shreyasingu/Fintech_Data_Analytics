import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
# Load cleaned dataset
df = pd.read_csv("data/processed/investor_transactions_cleaned.csv")
print(df.head())
#Dataset information
print("\nDataset information:")
df.info()
#Dataset shape
print("\nDataset Shape:")
print(df.shape)
#Statistical summary
print("\nStatistical Summary:")
print(df.describe())
# Missing Value Analysis
print("\nMissing Values:")
print(df.isnull().sum())

# Duplicate Records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# Column Names
print("\nColumn Names:")
print(df.columns.tolist())
# Categorical Data Analysis

print("\nTransaction Type Distribution:")
print(df["transaction_type"].value_counts())

print("\nPayment Mode Distribution:")
print(df["payment_mode"].value_counts())

print("\nKYC Status Distribution:")
print(df["kyc_status"].value_counts())

print("\nGender Distribution:")
print(df["gender"].value_counts())

print("\nCity Tier Distribution:")
print(df["city_tier"].value_counts())
print("\nGender Verification:")
print(df["gender"].value_counts(dropna=False))
print("Total:", df["gender"].value_counts(dropna=False).sum())
print("Dataset Rows:", len(df))
# Transaction Amount Analysis

print("\nTransaction Amount Analysis:")

print("Total Transaction Amount:")
print(df["amount_inr"].sum())

print("\nAverage Transaction Amount:")
print(df["amount_inr"].mean())

print("\nMaximum Transaction Amount:")
print(df["amount_inr"].max())

print("\nMinimum Transaction Amount:")
print(df["amount_inr"].min())

print("\nTransaction Type Analysis:")
print(df.groupby("transaction_type")["amount_inr"].agg(
    ["count", "sum", "mean"]
))
# Monthly Transaction Analysis

df["transaction_date"] = pd.to_datetime(
    df["transaction_date"]
)

df["month"] = df["transaction_date"].dt.to_period("M")

monthly_analysis = df.groupby("month").agg(
    total_transactions=("amount_inr", "count"),
    total_amount=("amount_inr", "sum")
)

print("\nMonthly Transaction Analysis:")
print(monthly_analysis)
# Monthly Transaction Trend

plt.figure(figsize=(12, 5))

plt.plot(
    monthly_analysis.index.astype(str),
    monthly_analysis["total_transactions"],
    marker="o"
)

plt.title("Monthly Transaction Count Trend")
plt.xlabel("Month")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=45)
plt.grid(True)

plt.tight_layout()
plt.show()
# Monthly Transaction Amount Trend

plt.figure(figsize=(12, 5))

plt.plot(
    monthly_analysis.index.astype(str),
    monthly_analysis["total_amount"],
    marker="o"
)

plt.title("Monthly Transaction Amount Trend")
plt.xlabel("Month")
plt.ylabel("Total Transaction Amount")
plt.xticks(rotation=45)
plt.grid(True)

plt.tight_layout()
plt.savefig("reports/monthly_transaction_amount.png")
plt.show()