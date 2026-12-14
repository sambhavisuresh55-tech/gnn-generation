
import pandas as pd

# Load our cleaned dataset
file_path = "data/benchmark/Apr_2023_clean.csv"
df = pd.read_csv(file_path)

# Select important electrical measurements
columns = [
    "Battery_Active_Power",
    "PVPCS_Active_Power",
    "GE_Active_Power",
    "FC_Active_Power",
    "MG-LV-MSB_AC_Voltage",
    "MG-LV-MSB_Frequency"
]

# Calculate statistical information
summary = df[columns].describe().round(2)

# Display results
print("MICROGRID MEASUREMENT ANALYSIS")
print(summary.to_string())

# Save results into a CSV file
summary.to_csv("data/benchmark/measurement_summary.csv")

print("\nAnalysis completed!")
print("Report saved as measurement_summary.csv")
