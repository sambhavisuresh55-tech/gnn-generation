import pandas as pd

path = "data/benchmark/Apr_2023.csv"

df = pd.read_csv(path)

print("Dataset shape:", df.shape)

print("\nColumn names:")
for column in df.columns:
    print("-", column)

print("\nFirst five records:")
print(df.head())

print("\nMissing values:")
print(df.isnull().sum())
