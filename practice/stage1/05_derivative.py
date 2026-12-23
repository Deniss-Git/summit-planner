# Goal: a function that returns the slope of any function f at x
# Check it against f(x) = (3x + 2)**2, solved by hand: f'(x) = 18x + 12
# Expected: about -6, 12 and 48 for x = -1, 0 and 2
x_values = [-1, 0, 2]

# The derivative solved by hand
def f_prime(x):
    return 18*x + 12

# Example function
def f(x):
    return (3*x + 2)**2

# Numerical derivative: the slope over a tiny step h
def derivative(f, x, h=1e-5):
    return (f(x + h) - f(x)) / h

# Compare the two
for x in x_values:
    print(f"Python: {derivative(f, x)} | Mine: {f_prime(x)}")
