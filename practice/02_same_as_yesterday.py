#result: chance of getting the same risk as yesterday

import pandas as pd

bulletins = pd.read_csv("data/mont_blanc_2024_25.csv", index_col="valid_date")

#convert bulletins into two series

today_risk = bulletins["risk_max"]
yesterday_risk = today_risk.shift(1)


#Use series in a for loop to find out amount of times as yesterday
amount_times_as_yesterday = 0
comparable_days = 0
for today,yesterday in zip(today_risk,yesterday_risk):
    if pd.notna(today) and pd.notna(yesterday):
        comparable_days += 1
        if today == yesterday:
            amount_times_as_yesterday += 1

print(f"Accuracy of having the same risk as yesterday: {(amount_times_as_yesterday/comparable_days):.1%}")