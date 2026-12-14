import pandas as pd

df = pd.read_csv("data/benchmark/Apr_2023_clean.csv")

df["Timestamp"] = pd.to_datetime(df["Timestamp"])

dates = ["2023-04-05", "2023-04-06", "2023-04-07",
         "2023-04-28", "2023-04-29", "2023-04-30"]

df = df[df["Timestamp"].dt.strftime("%Y-%m-%d").isin(dates)].copy()

df["Hour"] = df["Timestamp"].dt.floor("h")

hourly = df.groupby("Hour").agg({
    "GE_Active_Power": "mean",
    "FC_Active_Power": "mean",
    "PVPCS_Active_Power": "mean"
})

print("\n===== HOURLY TRANSITION ANALYSIS =====")
print(hourly.round(2).to_string())

hourly.to_csv("data/benchmark/hourly_transition_summary.csv")

print("\nSaved hourly_transition_summary.csv")
