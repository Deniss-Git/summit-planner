# Goal: how accurate is it to always guess the most common danger level?
# Expected output:
# Most common: 2
# Accuracy: 48.4%

import pandas as pd

most_common_danger_level = 0
amount = 0

# Load the bulletins and pick out the highest danger level of each day
bulletins = pd.read_csv("data/mont_blanc_2024_25.csv", index_col="valid_date")
max_risk = bulletins.loc[:, "risk_max"]

# Count how many days each danger level occurs
amount_danger_level = max_risk.value_counts()

# Find the level with the most days
for idx, item in amount_danger_level.items():
    if item > amount:
        most_common_danger_level = idx
        amount = item

print(f"Most common: {most_common_danger_level}")
print(f"Accuracy: {(amount/len(bulletins.index)):.1%}")
