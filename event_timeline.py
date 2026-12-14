
import pandas as pd

df = pd.read_csv("data/benchmark/Apr_2023_clean.csv")

df["Timestamp"] = pd.to_datetime(
    df["Timestamp"],
    format="mixed"
)

events = [
    ("GE transition", "2023-04-06 00:57:01"),
    ("FC April 28", "2023-04-28 09:08:41"),
    ("FC April 29", "2023-04-29 11:36:11")
]

columns = [
    "Timestamp",
    "GE_Active_Power",
    "FC_Active_Power",
    "PVPCS_Active_Power",
    "Battery_Active_Power",
    "Island_mode_MCCB_Active_Power",
    "MG-LV-MSB_AC_Voltage",
    "MG-LV-MSB_Frequency"
]

for name, event_time in events:

    event_time = pd.Timestamp(event_time)

    window = df[
        (df["Timestamp"] >= event_time - pd.Timedelta(seconds=60)) &
        (df["Timestamp"] <= event_time + pd.Timedelta(seconds=60))
    ]

    print("\n" + "=" * 70)
    print(name)
    print("=" * 70)

    print(window[columns].to_string(index=False))
