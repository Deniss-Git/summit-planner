# Goal: find a linear line from a few points using rolling ball for both w and b. 

# Create my variables. w is the coefficient and b is the constant.
w = 0
b = 0
points_x, points_y = [1,2,3,4,5], [3,5,7,9,11]
h = 0.00001
training_rounds = 1000
learning_rate = 0.05

# Function that returns mse for our w and b. Inside it is a for loop that sums up error for all the points and then returns average

def mse(w, b):
    error = 0
    for x, y in zip(points_x, points_y):
        error += ((w*x + b) - y)**2
    return error/len(points_x)

# For loop that runs 1000 times and finds me the right w and b.
for i in range(training_rounds):
    slope_w = (mse(w + h, b) - mse(w, b)) / h
    slope_b = (mse(w, b + h) - mse(w, b)) / h
    w -= slope_w * learning_rate
    b -= slope_b * learning_rate

print(f"w = {w:.4f}, b = {b:.4f}, mse = {mse(w, b):.4f}")