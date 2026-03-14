import numpy as np

# ÚKOL 3 - Reakce tuhe rovinné desky (přednášející Lepš)
### KOEFICIENTY

a = 1.2
b = 1.4
c = 0.7

### ZADÁNÍ
## Rozměry tělesa

h1 = 2*a
h2 = 2*a
h3 = a
h4 = 3*a

v1 = 3*b
v2 = 3*b

odvesna_f1 = np.sqrt((h1+h2)**2 + v1**2)
odvesna_f2 = np.sqrt(h4**2 + (v1+v2)**2)

#zatížení
F = 30*a
M = 40*b
f1 = 10*c
f2 = 20*c

### ŘEŠENÍ
## Výpočet úhlů
# Prut A
c_alfa_b = v1 / odvesna_f1              # kosín mezi svislou složkou a reakcí B
c_beta_b = (h1+h2) / odvesna_f1         # kosín mezi vodorovnou složkou a reakcí B

# Prut C, síla F a troůhelníkové zatížení f
c_alfa_c = h4 / odvesna_f2              # kosín mezi svislou složkou a reakcí C
c_beta_c = (v1+v2) / odvesna_f2         # kosín mezi vodorvnou složkou a reakcí C

# Výpočet polohy náhradního břemene pro f2
x_f2 = (odvesna_f2 / 3) * c_alfa_c
z_f2 = (odvesna_f2 / 3) * c_beta_c

## Výpočet bodu pro moment - průsečík podpory B a A
x = ((h1 + h2) * ((v1 + v2) / v1)) - (h1 + h2)

# ramena
r_h1 = h1
r_h2 = h1 + h2
r_h3 = h1 + h2 + h3
r_h4 = h1 + h2 + h3 + h4
r_v1 = v1
r_v2 = v1 + v2

# rozpočítání jednotlivých složek
F_x = F * c_alfa_c
F_z = F * c_beta_c
Q1 = f1 * odvesna_f1
Q2_x = f2/2 * odvesna_f2 * c_beta_c
Q2_z = f2/2 * odvesna_f2 * c_alfa_c

# moment ve spočteném bodu - Získání reakce A
C = ((F_z * (x + r_h2) - F_x * r_v2 - M + Q1 * (v1 + v2/2) - Q2_x * z_f2 - Q2_z * (x + r_h3 + x_f2)) /
     (c_beta_c * r_v2 + c_alfa_c * (x + r_h4)))

C_z = C * c_alfa_c

if C < 0:
    odpoved = 'tah'
else:
    odpoved = 'tlak'

# Silová podmínka v z (ze shora dolů)
B = (C * c_alfa_c - F_z + Q2_z) / (- c_alfa_b)

if B < 0:
    odpoved = 'tah'
else:
    odpoved = 'tlak'

# Silová podmínka v x (kladně z prava do leva)
A = - B * c_beta_b + C * c_beta_c + F_x - Q1 + Q2_x

print()
