
import pandas as pd

df = pd.read_csv("data/benchmark/Apr_2023_clean.csv")
df["Timestamp"] = pd.to_datetime(df["Timestamp"], format="mixed")

events = [
    ("GE transition", "2023-04-06 00:57:01"),
    ("FC transition April 28", "2023-04-28 09:08:41"),
    ("FC transition April 29", "2023-04-29 11:36:11")
]

columns = [
    "Battery_Active_Power",
    "PVPCS_Active_Power",
    "GE_Active_Power",
    "GE_Body_Active_Power",
    "FC_Active_Power",
    "Island_mode_MCCB_Active_Power",
    "MG-LV-MSB_AC_Voltage",
    "Receiving_Point_AC_Voltage",
    "Island_mode_MCCB_AC_Voltage",
    "Island_mode_MCCB_Frequency",
    "MG-LV-MSB_Frequency"
]

for name, event_time in events:
    event_time = pd.Timestamp(event_time)

    window = df[
        (df["Timestamp"] >= event_time - pd.Timedelta(minutes=5)) &
        (df["Timestamp"] <= event_time + pd.Timedelta(minutes=5))
    ]

    print("\n" + "=" * 65)
    print(name)
    print("Event time:", event_time)
    print("=" * 65)

    if window.empty:
        print("No records found.")
        continue

    summary = window[columns].agg(["min", "mean", "max"]).round(3)

    print(summary.T.to_string())
