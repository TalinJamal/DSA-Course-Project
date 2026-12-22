
import pandas as pd

df = pd.read_csv("processed_data/transactions.csv")

df["date"] = pd.to_datetime(df["date"])

print("DATASET OVERVIEW")
print("-----------------------")

print("Total transactions:", len(df))
print("Number of columns:", len(df.columns))

print("\nDate range:")
print("First transaction:", df["date"].min())
print("Last transaction:", df["date"].max())

print("\nMissing values:")
print(df.isnull().sum())

print("\nPotential duplicate rows:")
print(df.duplicated().sum())

print("\nNumber of unique merchant descriptions:")
print(df["merchant"].nunique())

print("\nTransactions per month:")
print(df.groupby(df["date"].dt.to_period("M")).size())
print("\nPOTENTIAL DUPLICATE TRANSACTIONS:")

duplicates = df[df.duplicated(keep=False)]

print(duplicates.to_string(index=False))