# Goal find w and b so that actual_temp = w*forecast_temp + b 
# Expected: w = 1.0392, b = -1.3802
# train:  raw 8.9784, model 6.9732
# unseen: raw 8.8398, model 7.2651
import pandas as pd
import numpy as np

w, b = 0, 0
training_rounds = 1000
learning_rate = 0.01

# Load the temp_forecast and temp_actual from data/weather_history.csv | Drop the rows without forecast | Expected rows : 303114
df = pd.read_csv("data/weather_history.csv", index_col="time", usecols=["temp_forecast", "temp_actual", "time"], parse_dates= True).dropna()

# Split into two df. train_df, which is before the year 2026. And unseen_df (2026). Expected: 205,194 and 97,920 rows.
train_df = df[df.index.year < 2026]
unseen_df = df[df.index.year >= 2026]

# Create numpy arrays, forecast and actual so that I dont have to loop them.
train_forecast_np = train_df["temp_forecast"].to_numpy()
train_actual_np = train_df["temp_actual"].to_numpy()
unseen_forecast_np = unseen_df["temp_forecast"].to_numpy()
unseen_actual_np = unseen_df["temp_actual"].to_numpy()

# Create mse and slopes function, They should be able to input w, b, forecast and actual temp.
def mse(w, b, forecast, actual):
    error = w*forecast + b - actual
    return np.mean(error**2)

def slopes(w, b, forecast, actual):
    error = w*forecast + b - actual
    return np.mean(2*forecast*error), np.mean(2*error)

# For loop that runs 1000 times and trains my model(w and b)
for i in range(training_rounds):
    slope_w, slope_b = slopes(w, b, train_forecast_np, train_actual_np)
    
    w -= slope_w * learning_rate
    b -= slope_b * learning_rate

print(f"w = {w:.4f}, b = {b:.4f}")
print(f"train:  raw {mse(1, 0, train_forecast_np, train_actual_np):.4f}, model: {mse(w, b, train_forecast_np, train_actual_np):.4f}")
print(f"unseen: raw {mse(1, 0, unseen_forecast_np, unseen_actual_np):.4f}, model: {mse(w, b, unseen_forecast_np, unseen_actual_np):.4f}")

# learning_rate 0.05 didnt work here because it was to big and the data training exploaded