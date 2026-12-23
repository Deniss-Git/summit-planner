# Goal: find the x where f(x) = (3x + 2)**2 is lowest, using gradient descent
# Expected: x = -0.6667, f(x) = 0.0000
x_start = -5
learning_rate = 0.01  # 0.12 diverges
training_rounds = 100

def f(x):
    return (3*x + 2)**2

def derivative(f, x, h=1e-5):
    return (f(x + h) - f(x)) / h

# Step downhill, printing every 10th step
i = 1
x_result = x_start
while i <= training_rounds:
    current_derivative = derivative(f, x_result)
    if current_derivative != 0:
        x_result -= current_derivative * learning_rate
    else:
        break

    if i % 10 == 0:
        print(f"step {i} | x = {x_result:.4f} | f(x) = {f(x_result):.4f}")

    i += 1

print(f"final result: | x = {x_result:.4f} | f(x) = {f(x_result):.4f}")
