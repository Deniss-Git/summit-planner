# Goal: how often is the danger level the same as yesterday?
# Expected: 79.0%

import pandas as pd

bulletins = pd.read_csv("data/mont_blanc_2024_25.csv", index_col="valid_date")

# Two series: today's level and yesterday's level
today_risk = bulletins["risk_max"]
yesterday_risk = today_risk.shift(1)

# Count matching days, skipping days without a level
amount_times_as_yesterday = 0
comparable_days = 0
for today, yesterday in zip(today_risk, yesterday_risk):
    if pd.notna(today) and pd.notna(yesterday):
        comparable_days += 1
        if today == yesterday:
            amount_times_as_yesterday += 1

print(f"Accuracy of having the same risk as yesterday: {(amount_times_as_yesterday/comparable_days):.1%}")
