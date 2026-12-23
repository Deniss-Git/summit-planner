# Goal: fit y = w*x + b to a few points with gradient descent, using plain Python
# Expected output: w = 2.0000, b = 1.0000, mse = 0.0000

# w is the slope of the line, b is where it crosses the y-axis
w = 0
b = 0
points_x, points_y = [1, 2, 3, 4, 5], [3, 5, 7, 9, 11]
training_rounds = 1000
learning_rate = 0.05

# Mean squared error of the line
def mse(w, b):
    error = 0

    for x, y in zip(points_x, points_y):
        error += ((w*x + b) - y)**2

    return error/len(points_x)

# Slope of the mse with respect to w and b, averaged over all points
def slopes(w, b):
    w_slopes_total = 0
    b_slopes_total = 0

    for x, y in zip(points_x, points_y):
        error = w*x + b - y
        w_slopes_total += 2*x*error
        b_slopes_total += 2*error

    return w_slopes_total/len(points_x), b_slopes_total/len(points_x)

# Gradient descent
for i in range(training_rounds):
    slope_w, slope_b = slopes(w, b)
    w -= slope_w * learning_rate
    b -= slope_b * learning_rate

print(f"w = {w:.4f}, b = {b:.4f}, mse = {mse(w, b):.4f}")
