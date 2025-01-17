import numpy as np
from scipy.optimize import minimize

#          A
#        |-------------------|
#     __  ___________________
#     |  |                   |
#     |  |                   |
#     |  |_ _ _ _ _ _ _ _ _ _|
#     |  |                   |
#     |  |                   |
#  B  |  |_ _ _ _ _ _ _ _ _ _|
#     |  |                   |
#     |  |                   |
#     |  |_ _ _ _ _ _ _ _ _ _|
#     |  |                   |
#     |  |                   |
#    _|_ |___________________|
#

# Dimensions of the hall
A = 70.0  # width of the hall
B = 30.0  # length of the hall
H = 3.0  # height of the hall
n = 0    # number of intermediate frames

# Material properties
E = 200.0 * 10 ** 6  # Pa
G = 80.0  * 10 ** 6  # Pa
rho = 2000.0         # kg/m3
g = 9.81    # m/s2 - gravitational acceleration
rho_g = rho * g * 10 ** -3  # kN/m3
f_t = 20.0 * 10 ** 3 # kPa
f_c = 20.0 * 10 ** 3 # kPa

# Load
f = 10.0  # kN/m2 zatížení na střeše

# Initial parameters
a_c = 10      # height of the column
a_r = 10      # height of the rafter
a_s = 1     # thickness of the slab

# Function to calculate the weight of the structure
def objective(params):
    a_c, a_r, a_s = params
    b_c = a_c  # square cross-section
    b_r = a_r / 3  # width of the rafter
    W = A * B * a_s + (2 + n) * (a_r * b_r * A) + (2 + n) * (a_c * b_c * H) * 2
    obj = W * rho
    return obj

# Function to calculate utilizations
def calculate_utilizations(params):
    a_c, a_r, a_s = params
    
    b_c = a_c  # square cross-section
    b_r = a_r / 4  # width of the rafter
    A_c = a_c * b_c  # m2
    N_r_c = f_c * A_c  # kN

    W_r = b_r * a_r**2 / 6.0  # m3
    M_r_r = f_t * W_r  # kNm

    W_s = a_s * 1.0 **2 / 6.0  # m3
    M_r_s = f_t * W_s  # kNm

    A_strip = A / 2.0
    n_strip = 2 + n * 2  # number of strips
    if n == 0:
        B_strip = B / n_strip  # width of the strip
    else:
        B_strip = 2 * B / n_strip  # width of the strip

    q = f + rho_g * a_s  # kN/m2
    g_rafter = rho_g * b_r  # kN/m

    N_e = q * B_strip * A_strip + g_rafter * A_strip  # kN
    M_e_r = (q + g_rafter) * B_strip * A ** 2 / 8.0  # kNm

    if n == 0:
        M_e_s = q * 1.0 * (B ** 2) / 8.0
    else:
        M_e_s = q * 1.0 * (B_strip) ** 2 / 10.0  # uvažováno jako spojitý nosník, je brán maximální moment v absolutní hodnotě - tedy nad podporou

    util_c = N_e / N_r_c
    util_r = M_e_r / M_r_r
    util_s = M_e_s / M_r_s
    
    return util_c, util_r, util_s

# Function to calculate constraints
def calculate_constraints(params):
    util_c, util_r, util_s = calculate_utilizations(params)
    return [
        1.0 - util_c,  # Utilization of the column
        1.0 - util_r,  # Utilization of the rafter
        1.0 - util_s   # Utilization of the slab
    ]

# Initial parameters
[u_c, u_r, u_s] = calculate_utilizations([a_c, a_r, a_s])

initial_params = [a_c*u_c, a_r*u_r, a_s*u_s]

# Bounds for the parameters
bounds = [(0.1, 10), (0.1, 10), (0.04, 10)]

# Define constraints for trust-constr method
constraints = [{'type': 'ineq', 'fun': lambda x, i=i: calculate_constraints(x)[i]} for i in range(3)]

# Optimization using scipy.optimize.minimize with trust-constr method
result = minimize(objective, initial_params, method='trust-constr', bounds=bounds, constraints=constraints)

# Extract optimized parameters
a_c_opt, a_r_opt, a_s_opt = result.x

# Recalculate utilizations with optimized parameters
util_c_opt, util_r_opt, util_s_opt = calculate_utilizations(result.x)

# Output optimized parameters and utilizations
print(f'Optimized column dimensions: {a_c_opt} x {a_c_opt}')
print(f'Optimized rafter dimensions: {a_r_opt} x {a_r_opt / 3}')
print(f'Optimized slab thickness: {a_s_opt}')
print(f'Objective function: {result.fun:.2f} kg')
print(f'Utilization of the column: {util_c_opt:.2f}')
print(f'Utilization of the rafter: {util_r_opt:.2f}')
print(f'Utilization of the slab: {util_s_opt:.2f}')

print(f'Initial parameters: {initial_params}')
# Check if constraints are satisfied
if util_c_opt <= 1.0 and util_r_opt <= 1.0 and util_s_opt <= 1.0:
    print("All constraints are satisfied.")
else:
    print("Constraints are not satisfied.")
    if util_c_opt > 1.0:
        print(f'Column utilization exceeds limit: {util_c_opt:.2f}')
    if util_r_opt > 1.0:
        print(f'Rafter utilization exceeds limit: {util_r_opt:.2f}')
    if util_s_opt > 1.0:
        print(f'Slab utilization exceeds limit: {util_s_opt:.2f}')