import numpy as np

# ÚKOL 4 - Obecna prostorová soustava sil a momentů (přednášející Lepš)
### KOEFICIENTY

a = 1.5
b = 0.9
c = 1.1

#### ČÁST A
### ZADÁNÍ
## Rozměry tělesa
A_x = 5*c     # hloubka
A_y = 3*b     # šířka
A_z = 4*a     # výška

## Síly
A_F1 = 22*b
A_F2 = 28*a
A_F3 = 53*c

## Momenty
A_M1 = 30*a

### ŘEŠENÍ
# Moment ve směru z ve styčníku d - získání reakce A
A_A = (- A_F3 * A_x - A_M1) / (- A_y)

# Moment ve směru x ve styčníku c-d - získání reakce B
A_B = (A_F2 * A_z) / (- A_y)

# Moment ve směru y ve styčníku b-d - získání reakce C
A_C = (A_F1 * A_z + A_A * A_z) / (- A_x)

# Silová podmínka v x - získíní Dx
A_Dx = - A_A - A_F1

# Silová podmínka v y - získíní Dy
A_Dy = A_F2 - A_F3

# Silová podmínka v z - získíní Dz
A_Dz = - A_C + A_B


#### ČÁST B
### ZADÁNÍ
## Rozměry tělesa
B_x = 6*a
B_y = 2*c
B_z = 3*b

## Síly
B_F1 = 25*c
B_F2 = 43*b
B_F3 = 62*a

### ŘEŠENÍ
# Moment ve směru z ve styčníku e - získání reakce A
B_A = (- B_F3 * B_x) / B_y

# Moment ve směru y ve styčníku c-e - získání reakce D
B_D = (- B_F1 * B_x - B_F2 * B_z - B_A * B_z) / (- B_x)

# Moment ve směru x ve styčníku a-b - získání reakce Ez
B_Ez = (- B_F1 * B_y + B_F3 * B_z + B_D * B_y) / (- B_y)

# Silová podmínka v x - získíní Ex
B_Ex = + B_A + B_F2

# Silová podmínka v y - získíní B
B_B = B_F3

# Silová podmínka v z - získíní C
B_C = + B_D + B_Ez - B_F1

print()