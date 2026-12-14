
import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned microgrid dataset
file_path = "data/benchmark/Apr_2023_clean.csv"
df = pd.read_csv(file_path)

# Convert timestamp
df["Timestamp"] = pd.to_datetime(df["Timestamp"])

# 1. Solar Power Graph
plt.figure(figsize=(12, 5))
plt.plot(df["Timestamp"], df["PVPCS_Active_Power"])

plt.title("Solar Power Measurements - April 2023")
plt.xlabel("Date")
plt.ylabel("Power (unit to be confirmed)")
plt.grid(True)
plt.tight_layout()

plt.savefig("data/benchmark/solar_power_graph.png")
plt.close()


# 2. GE Active Power Graph
plt.figure(figsize=(12, 5))
plt.plot(df["Timestamp"], df["GE_Active_Power"])

plt.title("GE Active Power Measurements - April 2023")
plt.xlabel("Date")
plt.ylabel("Power (unit to be confirmed)")
plt.grid(True)
plt.tight_layout()

plt.savefig("data/benchmark/ge_power_graph.png")
plt.close()


# 3. Fuel Cell Power Graph
plt.figure(figsize=(12, 5))
plt.plot(df["Timestamp"], df["FC_Active_Power"])

plt.title("Fuel Cell Power Measurements - April 2023")
plt.xlabel("Date")
plt.ylabel("Power (unit to be confirmed)")
plt.grid(True)
plt.tight_layout()

plt.savefig("data/benchmark/fuel_cell_power_graph.png")
plt.close()


print("All three graphs created successfully!")
