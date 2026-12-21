# Goal: create a function that derivative f and return the slope at x

# Solve the derivative for f(x) = (3x + 2)**2 and give the f'(x) for when x is (-1), 0, 2
# f'(x) = 18x + 12
values_to_derivate = [-1, 0, 2]
h_to_try = [0.00001, 1, 1e-12, 1e-5]

def f_prime(x):
    return 18*x+12

# defining our f(x) example function
def f(x):
    return (3*x + 2)**2

# Defining the ' function
def derivative(f, x, h=1e-5):
    #Returning the derivative
    return (f(x+h)-f(x))/h
    
#Print out 

for x in values_to_derivate:
    print(f"Python: {derivative(f,x,)} | Mine: {f_prime(x)}")