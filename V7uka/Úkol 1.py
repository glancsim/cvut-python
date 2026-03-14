import numpy as np

# ÚKOL 1 - prostorový svazek sil (přednášející Lepš)
### KOEFICIENTY

a = 0.8
b = 0.7
c = 0.7

### ZADÁNÍ
# Body
P1 = (-4*a, 2*b, c)
P3 = (3*b, 3*a, -2*c)
P4 = (4*a, 0, -2*c)

A = (3*b, -2*a, -c)
B = (-4*a, -b, 0)
C = (0, 3*a, -4*c)

# Úhly
phi2 = 40*a
phi5 = 50*b
phi6 = 50*a

tau2 = 30*c
tau5 = 50*c
tau6 = 30*c

# Síly

F1 = 40*c
F2 = 20*a
F3 = 50*c
F4 = 70*b
F5 = 30*c
F6 = 80*b

### ČÁST 1

# Rozložení sil
# Síla F1
F1_odvesna = np.sqrt(P1[0]**2 + P1[1]**2 + P1[2]**2)
F1x = F1 * abs(P1[0])/F1_odvesna
F1y = F1 * abs(P1[1])/F1_odvesna
F1z = F1 * abs(P1[2])/F1_odvesna

# Síla F2
F2x = F2 * np.sin(np.radians(phi2)) * np.cos(np.radians(tau2))
F2y = F2 * np.cos(np.radians(phi2)) * np.cos(np.radians(tau2))
F2z = F2 * np.sin(np.radians(tau2))

# Síla F3
F3_odvesna = np.sqrt(P3[0]**2 + P3[1]**2 + P3[2]**2)
F3x = F3 * abs(P3[0])/F3_odvesna
F3y = F3 * abs(P3[1])/F3_odvesna
F3z = F3 * abs(P3[2])/F3_odvesna

# Síla F4
F4_odvesna = np.sqrt(P4[0]**2 + P4[1]**2 + P4[2]**2)
F4x = F4 * abs(P4[0])/F4_odvesna
F4y = F4 * abs(P4[1])/F4_odvesna
F4z = F4 * abs(P4[2])/F4_odvesna

# Síla F5
F5x = F5 * np.cos(np.radians(phi5)) * np.cos(np.radians(tau5))
F5y = F5 * np.sin(np.radians(phi5)) * np.cos(np.radians(tau5))
F5z = F5 * np.sin(np.radians(tau5))

# Síla F6
F6x = F6 * np.cos(np.radians(phi6)) * np.sin(np.radians(tau6))
F6y = F6 * np.sin(np.radians(phi6)) * np.sin(np.radians(tau6))
F6z = F6 * np.cos(np.radians(tau6))

# ŘEŠENÍ - výslednice
# Složky výslednice
Fv_x = F1x + F2x + F3x - F4x + F5x + F6x
Fv_y = - F1y - F2y + F3y + F4y - F5y + F6y
Fv_z = - F1z + F2z - F3z + F4z + F5z - F6z

# Výslednice
Fv = np.sqrt(Fv_x**2 + Fv_y**2 + Fv_z**2)

# Kosíny výslednice
cx_Fv = Fv_x / np.sqrt(Fv_x**2 + Fv_y**2 + Fv_z**2)
cy_Fv = Fv_y / np.sqrt(Fv_x**2 + Fv_y**2 + Fv_z**2)
cz_Fv = Fv_z / np.sqrt(Fv_x**2 + Fv_y**2 + Fv_z**2)

### ČÁST 2

# Kosíny pro reakce
# Reakce 1
RA_odvesna = np.sqrt(A[0]**2 + A[1]**2 + A[2]**2)
cx_RAx = abs(A[0])/RA_odvesna
cy_RAy = abs(A[1])/RA_odvesna
cz_RAz = abs(A[2])/RA_odvesna

# Reakce 2
RB_odvesna = np.sqrt(B[0]**2 + B[1]**2 + B[2]**2)
cx_RBx = abs(B[0])/RB_odvesna
cy_RBy = abs(B[1])/RB_odvesna
cz_RBz = abs(B[2])/RB_odvesna

# Reakce 3
RC_odvesna = np.sqrt(C[0]**2 + C[1]**2 + C[2]**2)
cx_RCx = abs(C[0])/RC_odvesna
cy_RCy = abs(C[1])/RC_odvesna
cz_RCz = abs(C[2])/RC_odvesna

# Sestavení podmínky rovnováhy

# směr x ... RAx - RBx + RCx + Fv_x = 0
# směr y ... - RAy - RBy + RCy + Fv_y = 0
# směr z ... - RAz + RBz - RCz + Fv_z = 0
# pro složky výslednice uvažuji skutečná znaménka z výpočtu

# matice kosínu
MAT_kosíny = np.array([[cx_RAx, - cx_RBx, cx_RCx],
                        [- cy_RAy, - cy_RBy, cy_RCy],
                        [- cz_RAz, cz_RBz, - cz_RCz]])

# vektor zatížení - vkládám jako převod na druhou stranu proto mínus (znaménko hodnoty zde podle skutečného výsledku)
VEK_zatizeni = np.array([- Fv_x, - Fv_y, - Fv_z])

### ŘEŠENÍ
# Řešení reakcí se znaménky
VEK_reakcí = np.linalg.solve(MAT_kosíny, VEK_zatizeni)

RA = VEK_reakcí[0]
RB = VEK_reakcí[1]
RC = VEK_reakcí[2]

### ČÁST 3

# výpočet jako cos(A) = cosíny Fv * cosíny R / |cosiny Fv| * |cosiny R|
# |cosiny Fv| * |cosiny R| = 1 * 1
# dát si pozor na to v jakém jsme kvadrantu, abychom správně určili jestli odečíst nebo neodečíct od 180°

#cosiny_Fv = np.sqrt((Fv_x/Fv)**2 + (Fv_y/Fv)**2 + (Fv_z/Fv)**2)
#cosiny_RA = np.sqrt((A[0]/RA_odvesna)**2 + (A[1]/RA_odvesna)**2 + ( A[2]/RA_odvesna)**2)

úhel_A = 180 - np.degrees(np.arccos(Fv_x/Fv * A[0]/RA_odvesna + Fv_y/Fv * A[1]/RA_odvesna + Fv_z/Fv * A[2]/RA_odvesna))
úhel_B =  np.degrees(np.arccos(Fv_x/Fv * B[0]/RB_odvesna + Fv_y/Fv * B[1]/RB_odvesna + Fv_z/Fv * B[2]/RB_odvesna))
úhel_C = 180 - np.degrees(np.arccos(Fv_x/Fv * C[0]/RC_odvesna + Fv_y/Fv * C[1]/RC_odvesna + Fv_z/Fv * C[2]/RC_odvesna))

### ČÁST 4

#Podmínky rovnováhy s úhly
Podm_rovnováhy = RA * np.cos(np.radians(úhel_A)) + abs(RB) * np.cos(np.radians(úhel_B)) + abs(RC) * np.cos(np.radians(úhel_C)) + Fv

print()