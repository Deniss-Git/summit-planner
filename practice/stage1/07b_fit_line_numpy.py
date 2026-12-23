# Goal: same as 07_fit_line.py, but with NumPy arrays instead of loops over the points
# Expected output: w = 2.0000, b = 1.0000, mse = 0.0000
import numpy as np

# w is the slope of the line, b is where it crosses the y-axis
w = 0
b = 0
points_x, points_y = np.array([1, 2, 3, 4, 5]), np.array([3, 5, 7, 9, 11])
training_rounds = 1000
learning_rate = 0.05

# Mean squared error of the line
def mse(w, b):
    error = w*points_x + b - points_y
    return np.mean(error**2)

# Slope of the mse with respect to w and b
def slopes(w, b):
    error = w*points_x + b - points_y
    return np.mean(2*points_x*error), np.mean(2*error)

# Gradient descent
for i in range(training_rounds):
    slope_w, slope_b = slopes(w, b)

    w -= slope_w * learning_rate
    b -= slope_b * learning_rate

print(f"w = {w:.4f}, b = {b:.4f}, mse = {mse(w, b):.4f}")
