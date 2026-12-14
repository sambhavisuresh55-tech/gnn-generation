import pandas as pd

df = pd.read_csv("data/benchmark/Apr_2023.csv")

print("Total records:", len(df))

print("\n===== INVALID VALUE COUNTS =====")

for column in df.columns:
    if column != "Timestamp":
        count = (df[column] == -999999).sum()
        if count > 0:
            print(column, ":", count)

print("\n===== VALID MEASUREMENT STATISTICS =====")

# Create a separate analysis copy.
# Keep the original dataset unchanged.
clean_df = df.replace(-999999, pd.NA)

measurement_columns = [
    col for col in df.columns if col != "Timestamp"
]

for column in measurement_columns:
    values = pd.to_numeric(clean_df[column], errors="coerce")

    print("\n", column)
    print("Valid records:", values.count())
    print("Average:", values.mean())
    print("Minimum:", values.min())
    print("Maximum:", values.max())
