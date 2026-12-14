import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Load cleaned measurements
df = pd.read_csv("data/benchmark/Apr_2023_clean.csv")

df["Timestamp"] = pd.to_datetime(df["Timestamp"])

# Create output folder
output = Path("data/benchmark/plots")
output.mkdir(parents=True, exist_ok=True)

# 1. Power measurements
power_columns = [
    "Battery_Active_Power",
    "PVPCS_Active_Power",
    "GE_Active_Power",
    "FC_Active_Power"
]

plt.figure(figsize=(14, 6))

for col in power_columns:
    plt.plot(df["Timestamp"], df[col], label=col)

plt.title("Microgrid Power Measurements - April 2023")
plt.xlabel("Time")
plt.ylabel("Power (recorded units)")
plt.legend()
plt.grid()
plt.tight_layout()
plt.savefig(output / "power_analysis.png")
plt.close()

# 2. Voltage measurements
voltage_columns = [
    "MG-LV-MSB_AC_Voltage",
    "Receiving_Point_AC_Voltage",
    "Island_mode_MCCB_AC_Voltage"
]

plt.figure(figsize=(14, 6))

for col in voltage_columns:
    plt.plot(df["Timestamp"], df[col], label=col)

plt.title("Microgrid Voltage Measurements - April 2023")
plt.xlabel("Time")
plt.ylabel("Voltage (recorded units)")
plt.legend()
plt.grid()
plt.tight_layout()
plt.savefig(output / "voltage_analysis.png")
plt.close()

# 3. Frequency measurements
frequency_columns = [
    "Island_mode_MCCB_Frequency",
    "MG-LV-MSB_Frequency"
]

plt.figure(figsize=(14, 6))

for col in frequency_columns:
    plt.plot(df["Timestamp"], df[col], label=col)

plt.title("Microgrid Frequency Measurements - April 2023")
plt.xlabel("Time")
plt.ylabel("Frequency (recorded units)")
plt.legend()
plt.grid()
plt.tight_layout()
plt.savefig(output / "frequency_analysis.png")
plt.close()

print("All three graphs created successfully!")
print("Saved inside:", output)
