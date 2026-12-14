import pandas as pd

df = pd.read_csv("data/benchmark/Apr_2023_clean.csv")
df["Timestamp"] = pd.to_datetime(df["Timestamp"])

for column, dates in [
    ("GE_Active_Power", ["2023-04-06"]),
    ("FC_Active_Power", ["2023-04-28", "2023-04-29"])
]:
    print("\n===== ", column, " =====")

    selected = df[
        df["Timestamp"].dt.strftime("%Y-%m-%d").isin(dates)
    ].copy()

    selected["Change"] = selected[column].diff()

    changes = selected[selected["Change"].abs() > 5]

    for index in changes.index:
        start = max(0, selected.index.get_loc(index) - 1)
        end = min(len(selected), start + 3)

        print(selected.iloc[start:end][
            ["Timestamp", column, "Change"]
        ].to_string(index=False))
        print("-" * 40)

print("\nTransition detection completed.")
