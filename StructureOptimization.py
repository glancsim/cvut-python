import numpy as np

# Dimensions of the hall
A = 5.0  # width of the hall
B = 10.0  # length of the hall
H = 5.0  # height of the hall
n = 0     # number of intermediate frames


# Column cross-section
a_c = 0.1  # height of the column
b_c = a_c  # square cross-section

# Rafter cross-section
a_r = 0.6  # height of the rafter
b_r = 0.2 # width of the rafter

# Slab cross-section
a_s = 0.04  # thickness of the slab
b_s = A     # width of the slab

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
g_slab = rho_g*a_s  # kN/m2
q = f + g_slab # kN/m2

g_rafter = rho_g*b_r  # kN/m

# Calculation

## Column cross-section
### Compressive capacity
A_c = a_c * b_c  # m2
N_r_c = f_c * A_c  # kN

## Rafter cross-section
### Bending capacity
W_r = b_r * a_r**2 / 6.0  # m3
M_r_r = f_t * W_r  # kNm

## Slab cross-section
### Bending capacity
W_s = a_s * 1.0 **2 / 6.0  # m3
M_r_s = f_t * W_s  # kNm

## Reaction calculation
### Strip width
A_strip = A / 2.0
### Strip length
n_strip = 2 + n * 2  # number of strips
if n == 0:
    B_strip = B / n_strip  # width of the strip
else:
    B_strip = 2 * B / n_strip  # width of the strip

### Distribution of normal force
N_e = q * B_strip * A_strip + g_rafter * A_strip  # kN


### Bending moment calculation on the rafter
M_e_r = (q + g_rafter) * B_strip * A ** 2 / 8.0  # kNm

### Bending moment calculation on the slab
if n == 0:
    M_e_s = q * 1.0 * (B ** 2) / 8.0
else:
    M_e_s = q * 1.0 * ( B_strip) ** 2 / 10.0  # uvažováno jako spojitý nosník, je brán maximální moment v absolutní hodnotě - tedy nad podporou
    
# Results
## Utilization of the column
util_c = N_e / N_r_c
## Utilization of the rafter
util_r = M_e_r / M_r_r
## Utilization of the slab
util_s = M_e_s / M_r_s

print('Utilization of the column: {:.2f}'.format(util_c))
print('Utilization of the rafter: {:.2f}'.format(util_r))
print('Utilization of the slab: {:.2f}'.format(util_s))

# Objective function
W = A * B * a_s + (2 + n) * (a_r * b_r * A) + (2 + n) * (a_c * b_c * H) * 2
obj = W * rho
print('Objective function: {:.2f} kg'.format(obj))

# Constraints
## Minimal size of the column
constr_a_c = a_c >= 0.1
## Minimal size of the rafter
constr_a_r = a_r >= 0.1
constr_b_r = b_r >= 0.1
## Minimal size of the slab
constr_a_s = a_s >= 0.04
## Utilization of the column
constr_util_c = util_c <= 1.0
## Utilization of the rafter
constr_util_r = util_r <= 1.0
## Utilization of the slab
constr_util_s = util_s <= 1.0
