import numpy as np
from scipy.optimize import minimize

# Dimensions of the hall
input = [18.82828282828283,178.0,67]
A = input[0]  # width of the hall
B = input[1]  # length of the hall
H = 3.0  # height of the hall
n = input[2]  # number of intermediate frames

# Material properties
E = 200.0 * 10 ** 6  # Pa
G = 80.0 * 10 ** 6  # Pa
rho = 2000.0  # kg/m3
g = 9.81  # m/s2 - gravitational acceleration
rho_g = rho * g * 10 ** -3  # kN/m3
f_t = 20.0 * 10 ** 3  # kPa
f_c = 20.0 * 10 ** 3  # kPa

# Load
f = 10.0  # kN/m2 roof load

# Initial parameters
a_c = max(0.1, 0.02 * (A*B)**0.5 )  # Sloupy: min. 0.1 m, ale proporční k výšce
a_r = max(0.1, 0.1 * A)  # Krokve: min. 0.1 m, proporční k rozpětí
a_s = max(0.04, 0.02 * B * (n+1))  # Desky: min. 0.04 m, proporční k ploše

# print(f"""
# Initial dimensions:
# - Column: {a_c:.2f} x {a_c:.2f} m
# - Rafter: {a_r:.2f} x {a_r / 3:.2f} m
# - Slab thickness: {a_s:.4f} m
# """)


def objective(params):
    """
    Calculate the weight of the structure.
    """
    a_c, a_r, a_s = params
    b_c = a_c  # square cross-section
    b_r = a_r / 3  # width of the rafter
    W = A * B * a_s + (2 + n) * (a_r * b_r * A) + (2 + n) * (a_c * b_c * H) * 2
    obj = W * rho
    return obj

def calculate_utilizations(params):
    """
    Calculate the utilizations for the column, rafter, and slab.
    """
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

    N_e = q * B_strip * A_strip + g_rafter * A_strip + A_c*H*rho_g # kN
    M_e_r = (q + g_rafter) * B_strip * A ** 2 / 8.0  # kNm

    if n == 0:
        M_e_s = q * 1.0 * (B ** 2) / 8.0
    else:
        M_e_s = q * 1.0 * (B_strip) ** 2 / 10.0  # uvažováno jako spojitý nosník, je brán maximální moment v absolutní hodnotě - tedy nad podporou

    util_c = N_e / N_r_c
    util_r = M_e_r / M_r_r
    util_s = M_e_s / M_r_s
    
    return util_c, util_r, util_s

def calculate_constraints(params):
    """
    Constraints to ensure utilizations do not exceed 1.0.
    """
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
bounds = [(0.1, None), (0.1, None), (0.04, None)]

# Define constraints for trust-constr method
constraints = [{'type': 'ineq', 'fun': lambda x, i=i: calculate_constraints(x)[i]} for i in range(3)]


options = {
    'maxiter': 1000,  # Zvýšení počtu iterací
    'gtol': 1e-6,     # Gradient tolerance
    'xtol': 1e-6      # Parameter tolerance
}

# Čítač pro sledování iterací
iteration_counter = 0

def callback(xk, res=None):
    global iteration_counter
    iteration_counter += 1
    # if iteration_counter % 100 == 0:  # Každá 100. iterace
    a_c, a_r, a_s = xk
    print(f"Iterace {iteration_counter}: a_c = {a_c:.4f}, a_r = {a_r:.4f}, a_s = {a_s:.4f}")

# Definice nulového Hessianu
def hessian_zero(x):
    n = len(x)  # Počet parametrů
    return np.zeros((n, n))  # Nulová matice n x n

result = minimize(
    objective,
    initial_params,
    method='trust-constr',
    bounds=bounds,
    constraints=constraints,
    # hess=hessian_zero,  # Použití nulového Hessianu
    # options=options,
    # callback=callback
)

# if result.success:
a_c_opt, a_r_opt, a_s_opt = result.x
util_c_opt, util_r_opt, util_s_opt = calculate_utilizations(result.x)

# print(f"""
# Optimized dimensions:
# - Column: {a_c_opt:.2f} x {a_c_opt:.2f} m
# - Rafter: {a_r_opt:.2f} x {a_r_opt / 3:.2f} m
# - Slab thickness: {a_s_opt:.4f} m

# Objective function: {result.fun:.2f} kg
# Utilizations:
# - Column: {util_c_opt:.2f}
# - Rafter: {util_r_opt:.2f}
# - Slab: {util_s_opt:.2f}
# """)
if util_c_opt > 1.0:
    print(f'Column utilization exceeds limit: {util_c_opt:.2f}')
if util_r_opt > 1.0:
    print(f'Rafter utilization exceeds limit: {util_r_opt:.2f}')
if util_s_opt > 1.0:
    print(f'Slab utilization exceeds limit: {util_s_opt:.2f}')
# else:
#     print("Optimization failed:", result.message)
