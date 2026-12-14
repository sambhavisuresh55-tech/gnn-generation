import pandas as pd

# Load original dataset
df = pd.read_csv("data/benchmark/Apr_2023.csv")

# Identify measurement columns
measurement_columns = [
    col for col in df.columns if col != "Timestamp"
]

# Replace invalid measurement markers
df[measurement_columns] = df[measurement_columns].replace(
    -999999, pd.NA
)

# Remove rows containing invalid measurements
clean_df = df.dropna(subset=measurement_columns).copy()

# Save cleaned dataset
clean_df.to_csv(
    "data/benchmark/Apr_2023_clean.csv",
    index=False
)

print("Original records:", len(df))
print("Clean records:", len(clean_df))
print("Removed records:", len(df) - len(clean_df))
print("Remaining missing values:", clean_df.isna().sum().sum())

print("\nCleaned dataset saved successfully.")
