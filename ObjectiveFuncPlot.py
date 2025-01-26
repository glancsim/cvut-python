import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Dimensions of the hall
A = 15.0  # width of the hall
B = 30.0  # length of the hall
H = 3.0  # height of the hall
n = 0     # number of intermediate frames

# Material properties
E = 200.0 * 10 ** 6  # kPa
G = 80.0  * 10 ** 6  # Pa
rho = 2000.0         # kg/m3
g = 9.81    # m/s2 - gravitational acceleration
rho_g = rho * g * 10 ** -3  # kN/m3
f_t = 20.0 * 10 ** 3 # kPa
f_c = 20.0 * 10 ** 3 # kPa

# Load
f = 10.0  # kN/m2 zatížení na střeše

# Nastavení rozsahu hodnot pro každou proměnnou
a_c_vals = np.linspace(0.01, 0.1, 10)
a_r_vals = np.linspace(0.01, 0.1, 10)
a_s_vals = np.linspace(0.001, 0.1, 10)
fixed_a_s = 5.0  # Fixní hodnota pro a_s

# Function to calculate the weight of the structure
def objective(params):
    a_c, a_r, a_s = params
    b_c = a_c  # square cross-section
    b_r = a_r / 3  # width of the rafter
    W = A * B * a_s + (2 + n) * (a_r * b_r * A) + (2 + n) * (a_c * b_c * H) * 2
    obj = W * rho
    return obj

# Vytvoření mřížky pro hodnoty
A_c, A_r, A_s = np.meshgrid(a_c_vals, a_r_vals, a_s_vals)
Z = objective([A_c, A_r, fixed_a_s])

# Vykreslení 3D grafu
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.scatter(A_c, A_r, Z, c=Z, cmap='viridis')
ax.set_xlabel('a_c')
ax.set_ylabel('a_r')
ax.set_zlabel('Objective function value')
plt.title('Prostor prohledávání')
plt.show()

