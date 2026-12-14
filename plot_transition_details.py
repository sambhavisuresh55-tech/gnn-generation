import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/benchmark/Apr_2023_clean.csv")
df["Timestamp"] = pd.to_datetime(df["Timestamp"])

# GE transition on April 6
ge = df[
    (df["Timestamp"] >= "2023-04-06 00:30:00") &
    (df["Timestamp"] <= "2023-04-06 01:30:00")
]

plt.figure(figsize=(12, 5))
plt.plot(ge["Timestamp"], ge["GE_Active_Power"])
plt.title("GE Active Power - April 6 Transition")
plt.xlabel("Time")
plt.ylabel("Recorded Power Value")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig("data/benchmark/plots/ge_transition.png")
plt.close()

# FC transition on April 28
fc28 = df[
    (df["Timestamp"] >= "2023-04-28 08:30:00") &
    (df["Timestamp"] <= "2023-04-28 10:30:00")
]

plt.figure(figsize=(12, 5))
plt.plot(fc28["Timestamp"], fc28["FC_Active_Power"])
plt.title("FC Active Power - April 28")
plt.xlabel("Time")
plt.ylabel("Recorded Power Value")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig("data/benchmark/plots/fc_transition_apr28.png")
plt.close()

# FC transition on April 29
fc29 = df[
    (df["Timestamp"] >= "2023-04-29 08:30:00") &
    (df["Timestamp"] <= "2023-04-29 12:30:00")
]

plt.figure(figsize=(12, 5))
plt.plot(fc29["Timestamp"], fc29["FC_Active_Power"])
plt.title("FC Active Power - April 29")
plt.xlabel("Time")
plt.ylabel("Recorded Power Value")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig("data/benchmark/plots/fc_transition_apr29.png")
plt.close()

print("Three transition graphs saved successfully.")
