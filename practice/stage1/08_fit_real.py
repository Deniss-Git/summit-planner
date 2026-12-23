# Goal: correct the raw temperature forecast with a line, actual = w*forecast + b
# Expected output (mse, raw = uncorrected forecast):
# w = 1.0392, b = -1.3802
# train:  raw 8.9784, model 6.9732
# unseen: raw 8.8398, model 7.2651
import pandas as pd
import numpy as np

w, b = 0, 0
training_rounds = 1000
learning_rate = 0.01  # 0.05 diverges on this data

# Load forecast and actual temperature, dropping hours without a forecast (303,114 rows left)
df = pd.read_csv("data/weather_history.csv", index_col="time", usecols=["temp_forecast", "temp_actual", "time"], parse_dates=True).dropna()

# Train on everything before 2026 (205,194 rows), keep 2026 as unseen data (97,920 rows)
train_df = df[df.index.year < 2026]
unseen_df = df[df.index.year >= 2026]

# NumPy arrays, so the maths runs on all rows at once
train_forecast_np = train_df["temp_forecast"].to_numpy()
train_actual_np = train_df["temp_actual"].to_numpy()
unseen_forecast_np = unseen_df["temp_forecast"].to_numpy()
unseen_actual_np = unseen_df["temp_actual"].to_numpy()

# Mean squared error of the line
def mse(w, b, forecast, actual):
    error = w*forecast + b - actual
    return np.mean(error**2)

# Slope of the mse with respect to w and b
def slopes(w, b, forecast, actual):
    error = w*forecast + b - actual
    return np.mean(2*forecast*error), np.mean(2*error)

# Train with gradient descent
for i in range(training_rounds):
    slope_w, slope_b = slopes(w, b, train_forecast_np, train_actual_np)

    w -= slope_w * learning_rate
    b -= slope_b * learning_rate

# Compare with the raw forecast, which is the line w = 1, b = 0
print(f"w = {w:.4f}, b = {b:.4f}")
print(f"train:  raw {mse(1, 0, train_forecast_np, train_actual_np):.4f}, model {mse(w, b, train_forecast_np, train_actual_np):.4f}")
print(f"unseen: raw {mse(1, 0, unseen_forecast_np, unseen_actual_np):.4f}, model {mse(w, b, unseen_forecast_np, unseen_actual_np):.4f}")
