import pandas as pd

df = pd.read_csv("data/benchmark/Apr_2023.csv")

power_columns = [
    "Battery_Active_Power",
    "PVPCS_Active_Power",
    "GE_Body_Active_Power",
    "GE_Active_Power",
    "FC_Active_Power",
    "Island_mode_MCCB_Active_Power"
]

voltage_columns = [
    "MG-LV-MSB_AC_Voltage",
    "Receiving_Point_AC_Voltage",
    "Island_mode_MCCB_AC_Voltage"
]

frequency_columns = [
    "Island_mode_MCCB_Frequency",
    "MG-LV-MSB_Frequency"
]

def analyse(columns, title):
    print(f"\n===== {title} =====")

    for col in columns:
        print(f"\n{col}")
        print("Average:", df[col].mean())
        print("Minimum:", df[col].min())
        print("Maximum:", df[col].max())

analyse(power_columns, "POWER ANALYSIS")
analyse(voltage_columns, "VOLTAGE ANALYSIS")
analyse(frequency_columns, "FREQUENCY ANALYSIS")

print("\nAnalysis completed.")
