# Goal: summarise the danger level per month (2024-11 to 2025-06) and plot it per day
# Expected: a table with the average level and number of days per month, and a line chart
import matplotlib.pyplot as plt
import pandas as pd

bulletins = pd.read_csv("data/mont_blanc_2024_25.csv", index_col="valid_date", parse_dates=True)

# Group the days by month
bulletins_monthly_grp = bulletins.groupby(bulletins.index.to_period("M"))

# Average level and number of days per month
risk_mean = bulletins_monthly_grp["risk_max"].mean()
amount_days = bulletins_monthly_grp.size()

winter_summary = pd.concat([risk_mean, amount_days], axis="columns").rename(columns={"risk_max": "Avg", 0: "Days"})
winter_summary.index.name = "Month"

print(winter_summary)

# Daily danger level
plt.plot(bulletins.index, bulletins["risk_max"])
plt.title("Mont Blanc avalanche danger, winter 2024/25")
plt.xlabel("Date")
plt.ylabel("Danger level")
plt.show()
