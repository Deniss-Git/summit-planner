# Expected result: Find x where f(x) = (3*x+2)**2 is the lowest using rolling ball technicue. Expected: −0.6667, f(x) ≈ 0
# 1. Start at x = 5 and move 100 learning_rate that are 0.01
# 2. Same task but move 0.12

# Declaring all the variables and creating my f(x) and derivative function. The test should be reusable.
x_start = -5
learning_rate = 0.01
training_rounds = 100

def f(x):
    return (3*x + 2)**2

def derivative(f, x, h=1e-5):
    #Returning the derivative
    return (f(x+h)-f(x))/h

# loop for 100 times. Find out prime and take small steps. Print out every 10 lines: | x = ... | f(x) = ... with :.4f
i = 1
x_result = x_start
while i <= training_rounds:
    current_derivative = derivative(f, x_result)
    if current_derivative != 0:
        x_result -= current_derivative * learning_rate
    else: break

    if i % 10 == 0:
        print(f"step {i} | x = {x_result:.4f} | f(x) = {f(x_result):.4f}")

    i += 1

# Print out the final values
print(f"final result: | x = {x_result:.4f} | f(x) = {f(x_result):.4f}")

# If the learning_rate are 0.12, the code wont work and the result gets to big and innaccurate.