
import pandas as pd

events = [
    {
        "event": "GE transition",
        "date": "2023-04-06",
        "time": "00:57:01",
        "main_signal": "GE_Active_Power",
        "before": 195.3,
        "after": -1.2,
        "other_signal": "Island_mode_MCCB_Active_Power",
        "other_before": -199,
        "other_after": -20
    },
    {
        "event": "FC transition April 28",
        "date": "2023-04-28",
        "time": "09:08:41",
        "main_signal": "FC_Active_Power",
        "before": 37,
        "after": -2,
        "other_signal": "Island_mode_MCCB_Active_Power",
        "other_before": -52,
        "other_after": -12
    },
    {
        "event": "FC transition April 29",
        "date": "2023-04-29",
        "time": "11:36:11",
        "main_signal": "FC_Active_Power",
        "before": 7,
        "after": 24,
        "other_signal": "Island_mode_MCCB_Active_Power",
        "other_before": -31,
        "other_after": -33
    }
]

df = pd.DataFrame(events)

df.to_csv(
    "data/benchmark/event_observations.csv",
    index=False
)

print("Event observation report saved.")
print(df.to_string(index=False))
