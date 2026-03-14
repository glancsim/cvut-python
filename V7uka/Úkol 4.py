import numpy as np

# ÚKOL 4 - Obecna prostorová soustava sil a momentů (přednášející Lepš)
### KOEFICIENTY

a = 0.7
b = 1.5
c = 0.7

### ZADÁNÍ
## Rozměry tělesa
x = 2*a     # hloubka
y = 4*b     # šířka
z = 3*c     # výška

## Síly
F1 = 40*a
F2 = 20*b
F3 = 50*c
F4 = 30*a

## Momenty
M1 = 60*b
M2 = 10*c

## Body
A = [y, x, 0]
B = [y, 0, 0]
C = [0, x, z]

### ŘEŠENÍ
## Rozklad sil a momentů
F1_odvesna = np.sqrt(x**2 + z**2)
F1x = F1 * x/F1_odvesna
F1z = F1 * z/F1_odvesna

F2x = F2

F3y = F3

F4_odvesna = np.sqrt(x**2 + y**2 + z**2)
F4x = F4 * x/F4_odvesna
F4y = F4 * y/F4_odvesna
F4z = F4 * z/F4_odvesna

M1_odvesna = np.sqrt(x**2 + y**2)
M1x = M1 * x/M1_odvesna
M1y = M1 * y/M1_odvesna

M2z = M2

### ČÁST 1 - redukce k bodu A
## Silová podmínky
Fx_A = F1x + F2 + F4x
Fy_A = F3y + F4y
Fz_A = - F1z - F4z

# Výslednice
Fv = np.sqrt(Fx_A**2 + Fy_A**2 + Fz_A**2)

# Směrové kosíny výslednice
cx_Fv = Fx_A / Fv
cy_Fv = Fy_A / Fv
cz_Fv = Fz_A / Fv

## Momentové podmínky
Mx_A = F1z * y - F3 * z - F4y * z + F4z * y - M1x
My_A = F1x * z - F1z * x + F2x * z + F4x * z - F4z * x + M1y
Mz_A = F1x * y - F3y * x + F4x * y - F4y * x + M2z

# Výslednice - moment
Mv = np.sqrt(Mx_A**2 + My_A**2 + Mz_A**2)

# Směrové kosíny výslednice
cx_Mv = Mx_A / Mv
cy_Mv = My_A / Mv
cz_Mv = Mz_A / Mv

uhel = np.degrees(np.arccos(cx_Fv * cx_Mv + cy_Fv * cy_Mv + cz_Fv * cz_Mv))

## ČÁST 2. - redokce k ose O
# Výpočet vektoru mezi body BC a jeho směrových kosínů
vek_BC = (C[0] - B[0], C[1] - B[1], C[2] - B[2])
vel_vek_BC = np.sqrt(vek_BC[0]**2 + vek_BC[1]**2 + vek_BC[2]**2)

cy_vekBC = vek_BC[0] / vel_vek_BC
cx_vekBC = vek_BC[1] / vel_vek_BC
cz_vekBC = vek_BC[2] / vel_vek_BC

# moment k bodu B
Mx_B = F1z * y - F3y * z - F4y * z + F4z * y - M1x
My_B = F1x * z + F2x * z + F4x * z + M1y
Mz_B = F1x * y + F4x * y + M2z

# moment k bodu B
Mx_C = - M1x
My_C = - F1z * x - F4z * x + M1y
Mz_C = - F2x * y - F3y * x - F4y * x + M2z

# Moment k ose o podle B a C
M_o_B = Mx_B * cx_vekBC + My_B * cy_vekBC + Mz_B * cz_vekBC
M_o_C = Mx_C * cx_vekBC + My_C * cy_vekBC + Mz_C * cz_vekBC

print()
