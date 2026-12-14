
import pandas as pd

# Load cleaned real microgrid data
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

detected_events = []

# Check each measurement
for column in columns:

    # Calculate change between consecutive readings
    df["Change"] = df[column].diff().abs()

    # Calculate a data-based detection threshold
    threshold = df["Change"].quantile(0.999)

    # Find unusually large changes
    events = df[df["Change"] > threshold]

    # Store detected events
    for _, row in events.iterrows():

        detected_events.append({
            "Timestamp": row["Timestamp"],
            "Measurement": column,
            "Previous_Value": row[column] -
                             (row[column] - df[column].shift(1).loc[row.name]),
            "Current_Value": row[column],
            "Absolute_Change": row["Change"],
            "Detection_Threshold": threshold
        })

# Convert results into a DataFrame
results = pd.DataFrame(detected_events)

# Sort events by timestamp
if not results.empty:
    results = results.sort_values("Timestamp")

# Save detected events
output_path = "data/benchmark/detected_events.csv"
results.to_csv(output_path, index=False)

print("EVENT DETECTION COMPLETED!")
print("Total detected events:", len(results))
print("Results saved to:", output_path)
