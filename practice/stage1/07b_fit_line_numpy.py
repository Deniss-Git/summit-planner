# Goal: Do the same task as 07a, but without loops (except last for loop) and my two lists as NumPy arrays
# Expected result: w = 2.0000, b = 1.0000, mse = 0.0000.

# Import NumPy, so that I can do math on the whole list at once instead of using loops
import numpy as np

# Create the same variables
w = 0
b = 0
points_x, points_y = np.array([1, 2, 3, 4, 5]), np.array([3, 5, 7, 9, 11])
training_rounds = 1000
learning_rate = 0.05
error = w*points_x + b - points_y

# Find mse using NumPy mean
def mse(w, b):
    error = w*points_x + b - points_y
    return np.mean(error**2)

# Find slopes with a similar way
def slopes(w, b):
    error = w*points_x + b - points_y
    return np.mean(2*points_x*error), np.mean(2*error)

# For loop that "trains" my w and b until they become our ideal value
for i in range(training_rounds):    
    slope_w, slope_b = slopes(w,b)

    w -= slope_w * learning_rate
    b -= slope_b * learning_rate

#Print everything out
print(f"w = {w:.4f}, b = {b:.4f}, mse = {mse(w,b):.4f}")