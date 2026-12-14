import pandas as pd

df = pd.read_csv("data/benchmark/Apr_2023_clean.csv")

df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df["Date"] = df["Timestamp"].dt.date

power_columns = [
    "Battery_Active_Power",
    "PVPCS_Active_Power",
    "GE_Active_Power",
    "FC_Active_Power"
]

daily = df.groupby("Date")[power_columns].agg(
    ["mean", "min", "max"]
)

print("\n===== DAILY POWER ANALYSIS =====")
print(daily.to_string())

daily.to_csv("data/benchmark/daily_power_summary.csv")

print("\nDaily summary saved successfully.")
