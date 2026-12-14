
import pandas as pd

# Load cleaned microgrid dataset
file_path = "data/benchmark/Apr_2023_clean.csv"
df = pd.read_csv(file_path)

df["Timestamp"] = pd.to_datetime(df["Timestamp"])

# Measurements to analyse
columns = [
    "Battery_Active_Power",
    "PVPCS_Active_Power",
    "GE_Active_Power",
    "FC_Active_Power",
    "MG-LV-MSB_AC_Voltage",
    "MG-LV-MSB_Frequency",
    "Island_mode_MCCB_Active_Power"
]

# Events to investigate
events = [
    ("GE transition", "2023-04-06 00:57:01"),
    ("FC transition April 28", "2023-04-28 09:08:41"),
    ("FC transition April 29", "2023-04-29 11:36:11")
]

results = []

# Analyse five minutes before and after each event
for event_name, event_time in events:

    event_time = pd.Timestamp(event_time)

    before = df[
        (df["Timestamp"] >= event_time - pd.Timedelta(minutes=5)) &
        (df["Timestamp"] < event_time)
    ]

    after = df[
        (df["Timestamp"] >= event_time) &
        (df["Timestamp"] < event_time + pd.Timedelta(minutes=5))
    ]

    for measurement in columns:

        results.append({
            "Event": event_name,
            "Event_Time": event_time,
            "Measurement": measurement,
            "Before_Average": before[measurement].mean(),
            "After_Average": after[measurement].mean()
        })

# Create results table
results_df = pd.DataFrame(results)

# Round numerical values
results_df[["Before_Average", "After_Average"]] = (
    results_df[["Before_Average", "After_Average"]].round(3)
)

# Save results
output_path = "data/benchmark/event_window_analysis.csv"
results_df.to_csv(output_path, index=False)

print("Event window analysis completed!")
print("Results saved to:", output_path)
print("Total records:", len(results_df))
