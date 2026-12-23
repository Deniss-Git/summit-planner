# Goal: a reusable accuracy(prediction, actual) that also counts how many days were off by 1 and 2
# Expected output:
# 48.4% (104 of 215) | off by 1: 103 | off by 2: 8
# 79.0% (169 of 214) | off by 1: 45 | off by 2: 0
import pandas as pd

bulletins = pd.read_csv("data/mont_blanc_2024_25.csv", index_col="valid_date")

# Two baselines: always guess 2, and same as yesterday
max_risk = bulletins["risk_max"]
always_2 = pd.Series(2, max_risk.index)
same_as_yesterday = max_risk.shift(1)

# Compare guesses with reality, skipping days where either is missing
def accuracy(prediction, actual):
    comparable_days = 0
    amount_guessed_right = 0
    amount_off_1 = 0
    amount_off_2 = 0

    for guess, real in zip(prediction, actual):
        if pd.notna(guess) and pd.notna(real):
            comparable_days += 1
            if guess == real:
                amount_guessed_right += 1
            elif guess + 1 == real or guess - 1 == real:
                amount_off_1 += 1
            elif guess + 2 == real or guess - 2 == real:
                amount_off_2 += 1

    accuracy_percentage = amount_guessed_right/comparable_days
    return accuracy_percentage, comparable_days, amount_off_1, amount_off_2, amount_guessed_right

# Print one line of results
def printing_accuracy(series, raw_data):
    accuracy_percentage, comparable_days, amount_off_1, amount_off_2, amount_guessed_right = accuracy(series, raw_data)
    print(f"{accuracy_percentage:.1%} ({amount_guessed_right} of {comparable_days}) | off by 1: {amount_off_1} | off by 2: {amount_off_2}")

printing_accuracy(always_2, max_risk)
printing_accuracy(same_as_yesterday, max_risk)
