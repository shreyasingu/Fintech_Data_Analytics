import glob
import pandas as pd

files = {
    "data/raw/*01_fund*.csv": "data/processed/fund_master_cleaned.csv",
    "data/raw/*05_category*.csv": "data/processed/category_inflows_cleaned.csv",
}

for pattern, output in files.items():
    path = glob.glob(pattern)[0]
    df = pd.read_csv(path)
    print("\nFile:", path)
    print("Before:", df.shape)

    # Clean column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Remove extra spaces in text values
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip()

    # Remove empty rows and duplicates
    df = df.dropna(how="all").drop_duplicates()

    # Convert date columns, only if no values would be lost
    for col in df.columns:
        if "date" in col:
            converted = pd.to_datetime(df[col], errors="coerce")
            if converted.notna().sum() == df[col].notna().sum():
                df[col] = converted
            else:
                print("Check date format in:", col)

    print("After:", df.shape)
    print("Missing values:\n", df.isnull().sum())
    print(df.dtypes)

    df.to_csv(output, index=False)
    print("Saved:", output)