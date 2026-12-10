#Expected results:
#Get back a df, which holds month 11(24)-06(25) as index. First column should be avg risk value and second column should be amount_days

#import pd and get data
import matplotlib.pyplot as plt
import pandas as pd
bulletins = pd.read_csv("data/mont_blanc_2024_25.csv", index_col="valid_date", parse_dates= True)

#Group the df by the month
bulletins_monthly_grp = bulletins.groupby(bulletins.index.to_period("M"))

#Get the mean value for the risk and count all the valid days and put them inside new df.
risk_mean = bulletins_monthly_grp["risk_max"].mean().round(2)
amount_days = bulletins_monthly_grp.size()

winter_summary = pd.concat([risk_mean, amount_days], axis="columns").rename(columns={"risk_max":"Avg", 0:"Days"})
winter_summary.index.name = "Month"

print(winter_summary)
plt.plot(bulletins.index, bulletins["risk_max"])
plt.title("Mont blanc avalanche danger, winter 2024/25")
plt.xlabel("Date")
plt.ylabel("Danger level")
plt.show()