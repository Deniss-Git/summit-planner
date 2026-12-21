# Goal: find a line from a few points using rolling ball for both w and b. 
# Expected output: w = 2.0000, b = 1.0000, mse = 0.0000

# Create my variables. w is the coefficient and b is the constant.
w = 0
b = 0
points_x, points_y = [1,2,3,4,5], [3,5,7,9,11]
training_rounds = 1000
learning_rate = 0.05

# Function that returns mse for our w and b. Inside it is a for loop that sums up error for all the points and then returns average
def mse(w, b):
    error = 0

    for x, y in zip(points_x, points_y):
        error += ((w*x + b) - y)**2

    return error/len(points_x)

# Create a function slopes(w, b). Which returns 2 average slopes for all the points for both w and b
def slopes(w, b):
    w_slopes_total = 0
    b_slopes_total = 0

    for x, y in zip(points_x, points_y):
        error = w*x + b - y
        w_slopes_total += 2*x*(error)
        b_slopes_total += 2*(error)

    return w_slopes_total/len(points_x), b_slopes_total/len(points_x)

# For loop that runs 1000 times and finds me the right w and b.
for i in range(training_rounds):
    slope_w, slope_b = slopes(w, b)
    w -= slope_w * learning_rate
    b -= slope_b * learning_rate

print(f"w = {w:.4f}, b = {b:.4f}, mse = {mse(w, b):.4f}")