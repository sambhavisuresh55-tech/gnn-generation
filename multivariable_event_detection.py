
import pandas as pd

# Load cleaned microgrid data
file_path = "data/benchmark/Apr_2023_clean.csv"
df = pd.read_csv(file_path)

# Convert timestamp
df["Timestamp"] = pd.to_datetime(df["Timestamp"])

# Measurements to monitor
columns = [
    "Battery_Active_Power",
    "PVPCS_Active_Power",
    "GE_Active_Power",
    "FC_Active_Power",
    "MG-LV-MSB_AC_Voltage",
    "MG-LV-MSB_Frequency",
    "Island_mode_MCCB_Active_Power"
]

# Store individual detection thresholds
thresholds = {}

# Count how many measurements change unusually
for column in columns:

    change = df[column].diff().abs()

    # Use the 99.9th percentile as the threshold
    thresholds[column] = change.quantile(0.999)

    df[column + "_change"] = change

    df[column + "_event"] = (
        df[column + "_change"] > thresholds[column]
    )

# Count unusual changes at each timestamp
event_columns = [column + "_event" for column in columns]

df["Number_of_Changed_Measurements"] = (
    df[event_columns].sum(axis=1)
)

# Keep timestamps where at least 2 measurements change unusually
multi_events = df[
    df["Number_of_Changed_Measurements"] >= 2
].copy()

# Save results
output_path = "data/benchmark/multivariable_events.csv"

multi_events.to_csv(output_path, index=False)

print("MULTI-VARIABLE EVENT DETECTION COMPLETED!")
print("Total candidate timestamps:", len(multi_events))
print("Results saved to:", output_path)

print("\nFirst 10 candidate timestamps:")
print(
    multi_events[
        ["Timestamp", "Number_of_Changed_Measurements"]
    ].head(10).to_string(index=False)
)
print("\nMEASUREMENTS INVOLVED IN EACH EVENT:")

for _, row in multi_events.iterrows():

    changed_measurements = []

    for column in columns:
        if row[column + "_event"]:
            changed_measurements.append(column)

    print("\nTimestamp:", row["Timestamp"])
    print("Changed measurements:", changed_measurements)
    print("\nDETAILED EVENT VALUES:")

for _, row in multi_events.iterrows():

    index = row.name

    print("\nTimestamp:", row["Timestamp"])

    for column in columns:

        if row[column + "_event"]:

            previous_value = df.loc[index - 1, column]
            current_value = row[column]
            change = current_value - previous_value

            print(
                column,
                "| Previous:", previous_value,
                "| Current:", current_value,
                "| Change:", round(change, 3)
            )