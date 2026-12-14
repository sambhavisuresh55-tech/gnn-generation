import pandas as pd

df = pd.read_csv("data/benchmark/Apr_2023_clean.csv")

df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df["Date"] = df["Timestamp"].dt.date

daily = df.groupby("Date").agg({
    "GE_Active_Power": "mean",
    "FC_Active_Power": "mean",
    "PVPCS_Active_Power": "mean",
    "Battery_Active_Power": "mean"
})

print("\n===== OPERATING MODE ANALYSIS =====")

previous_mode = None

for date, row in daily.iterrows():

    if row["GE_Active_Power"] > 10:
        mode = "GE HIGH OUTPUT"
    elif row["GE_Active_Power"] < 1:
        mode = "GE LOW OUTPUT"
    else:
        mode = "GE MODERATE OUTPUT"

    print(
        date,
        "|", mode,
        "| GE:", round(row["GE_Active_Power"], 2),
        "| FC:", round(row["FC_Active_Power"], 2),
        "| PV:", round(row["PVPCS_Active_Power"], 2)
    )

    if mode != previous_mode:
        print("   >>> Operating category changed")

    previous_mode = mode

print("\nAnalysis completed.")
