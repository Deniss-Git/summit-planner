#results: should get out two lines:
#Most common: X
#Accuracy: yy,y%

#Import pandas
import pandas as pd

#variables
most_common_dangel_level = 0
amount = 0
accuracy = 0

#importing my df and creating a series
bulentin = pd.read_csv("data/mont_blanc_2024_25.csv", index_col="valid_date")
max_risk = bulentin.loc[:,"risk_max"]

#When I did the series I have to use value_count(). To get a list back with amount of 
amount_danger_level = max_risk.value_counts()

#for loop on the series and get back the highest value and the amount of times it shows upusing if.
for idx,item in amount_danger_level.items():
    if item > amount:
        most_common_dangel_level = idx
        amount = item

#Then print out what I needed
print(f"Most common: {most_common_dangel_level}")
print(f"Accuracy: {(amount/len(bulentin.index)):.1%}")