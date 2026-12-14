
import pandas as pd

# Load cleaned microgrid data
data_path = "data/benchmark/Apr_2023_clean.csv"
df = pd.read_csv(data_path)

df["Timestamp"] = pd.to_datetime(df["Timestamp"])

# Load detected multi-variable events
events_path = "data/benchmark/multivariable_events.csv"
events = pd.read_csv(events_path)

events["Timestamp"] = pd.to_datetime(events["Timestamp"])

# Measurements to investigate
columns = [
    "Battery_Active_Power",
    "PVPCS_Active_Power",
    "GE_Active_Power",
    "FC_Active_Power",
    "MG-LV-MSB_AC_Voltage",
    "MG-LV-MSB_Frequency",
    "Island_mode_MCCB_Active_Power"
]

results = []

# Analyze every candidate event
for _, event in events.iterrows():

    event_time = event["Timestamp"]

    # Five minutes before and after the event
    before = df[
        (df["Timestamp"] >= event_time - pd.Timedelta(minutes=5)) &
        (df["Timestamp"] < event_time)
    ]

    after = df[
        (df["Timestamp"] > event_time) &
        (df["Timestamp"] <= event_time + pd.Timedelta(minutes=5))
    ]

    print("\n===================================")
    print("EVENT:", event_time)
    print("===================================")

    for column in columns:

        before_mean = before[column].mean()
        after_mean = after[column].mean()

        difference = after_mean - before_mean

        results.append({
            "Timestamp": event_time,
            "Measurement": column,
            "Before_Mean": before_mean,
            "After_Mean": after_mean,
            "Difference": difference
        })

        print(
            column,
            "| Before:", round(before_mean, 3),
            "| After:", round(after_mean, 3),
            "| Difference:", round(difference, 3)
        )

# Save analysis
output_path = "data/benchmark/multivariable_event_window_analysis.csv"

results_df = pd.DataFrame(results)
results_df.to_csv(output_path, index=False)

print("\nMULTI-VARIABLE WINDOW ANALYSIS COMPLETED!")
print("Total records:", len(results_df))
print("Saved to:", output_path)
