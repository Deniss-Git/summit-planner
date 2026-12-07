#Result:
#accuracy(prediction, actual), should count how many guesses was right and divide by comparable days. Then should show how many days were off by 1 and 2

#import pd and csv
import pandas as pd
bulletins = pd.read_csv("data/mont_blanc_2024_25.csv", index_col="valid_date")

#Create two series, always 2 and same as yesterday
max_risk = bulletins["risk_max"]
always_2 = pd.Series(2, max_risk.index)
same_as_yesterday = max_risk.shift(1)

#Function, should have a for loop and return percentage of right guesses 
def accuracy(prediction, actual):
    comparable_days = 0
    amount_guessed_right = 0
    amount_off_1 = 0
    amount_off_2 = 0

    for guess,real in zip(prediction,actual):
        if pd.notna(guess) and pd.notna(real):
            comparable_days += 1
            if guess == real:
                amount_guessed_right += 1
            elif guess+1 == real or guess-1 == real:
                amount_off_1 +=1
            elif guess+2 == real or guess-2 == real:
                amount_off_2 +=1

    accuracy_percentage = amount_guessed_right/comparable_days
    return accuracy_percentage, comparable_days, amount_off_1, amount_off_2, amount_guessed_right

#print out the returned value
def printing_accuracy(series, raw_data):
    accuracy_percentage, comparable_days, amount_off_1, amount_off_2, amount_guessed_right = accuracy(series, raw_data)
    print(f"{accuracy_percentage:.1%} ({amount_guessed_right} of {comparable_days}) | off by 1: {amount_off_1} | off by 2: {amount_off_2}")
    
printing_accuracy(always_2, max_risk)
printing_accuracy(same_as_yesterday, max_risk)