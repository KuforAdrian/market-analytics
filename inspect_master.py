import pandas as pd

#Load the master dataset
df = pd.read_csv(
    "data/clean/master.csv",
    dtype=str,
    keep_default_na=False,
)

# Display the total number of records 
print(f"Total records:", len(df))

#Display all column names
print("\nColumns:")
print(df.columns.tolist())

#Display the first five records
print("\nFirst five records:")
print(df.head())

