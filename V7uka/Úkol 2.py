import numpy as np

# ÚKOL 2 - obecná soustava sil v rovině (přednášející Lepš)
### KOEFICIENTY

a = 1.4
b = 0.6
c = 1.4

### ČÁST A)
## ZADÁNÍ
# Síla F1
A_F1 = 64*a
A_A1 = (-4*b, 4*b)
A_B1 = (0, 5*c)

# Síla F2
A_F2 = 35*b
A_A2 = (5*c, -2*a)
A_alfa2 = 30*a + 100

# Síla F3
A_F3 = 29*c
A_A3 = (-2*a, -2.5*b)
A_B3 = (3*b, -6*a)

# Síla F4
A_F4 = 74*b*c
A_A4 = (3*a, -2*c)
A_alfa4 = 30*c + 200

## ŘEŠENÍ ČÁSTI A)
# Výpočet a rozložení sil do jejich složek
# Síla F1 - pomocí bodů
A_vek_F1 = (A_B1[0] - A_A1[0], A_B1[1] - A_A1[1])
A_F1_odvesna = np.sqrt(A_vek_F1[0]**2 + A_vek_F1[1]**2)
A_F1_x = A_F1 * A_vek_F1[0] / A_F1_odvesna
A_F1_z = A_F1 * abs(A_vek_F1[1]) / A_F1_odvesna

# Síla F2 - bod a úhel (90°<)
A_F2_x = A_F2 * np.sin(np.radians(A_alfa2 - 90))
A_F2_z = A_F2 * np.cos(np.radians(A_alfa2 - 90))

# Síla F3 - pomocí bodů
A_vek_F3 = (A_B3[0] - A_A3[0], A_B3[1] - A_A3[1])
A_F3_odvesna = np.sqrt(A_vek_F3[0]**2 + A_vek_F3[1]**2)
A_F3_x = A_F3 * A_vek_F3[0] / A_F3_odvesna
A_F3_z = A_F3 * abs(A_vek_F3[1]) / A_F3_odvesna

# Síla F4 - bod a úhel (180°<)
A_F4_x = A_F4 * np.cos(np.radians(A_alfa4 - 180))
A_F4_z = A_F4 * np.sin(np.radians(A_alfa4 - 180))

# Složky výslednice
if A_vek_F1[1] < 0:
    A_Fv_x = A_F1_x - A_F2_x + A_F3_x - A_F4_x
    A_Fv_z = - A_F1_z + A_F2_z - A_F3_z - A_F4_z
else:
    A_Fv_x = A_F1_x - A_F2_x + A_F3_x - A_F4_x
    A_Fv_z = + A_F1_z + A_F2_z - A_F3_z - A_F4_z

A_Fv = np.sqrt(A_Fv_x**2 + A_Fv_z**2)
A_alfa_Fv = 360 - np.degrees(np.arccos((abs(A_Fv_x) / A_Fv)))


# Moment k bodu 0
if A_vek_F1[1] < 0:
    A_Mr_0 = (A_F1_x * abs(A_A1[1]) - A_F1_z * abs(A_A1[0]) + A_F2_x * abs(A_A2[1]) - A_F2_z * abs(A_A2[0]) -
              A_F3_x * abs(A_A3[1]) - A_F3_z * abs(A_A3[0]) + A_F4_x * abs(A_A4[1]) + A_F4_z * abs(A_A4[0]))
else:
    A_Mr_0 = (A_F1_x * abs(A_A1[1]) + A_F1_z * abs(A_A1[0]) + A_F2_x * abs(A_A2[1]) - A_F2_z * abs(A_A2[0]) -
              A_F3_x * abs(A_A3[1]) - A_F3_z * abs(A_A3[0]) + A_F4_x * abs(A_A4[1]) + A_F4_z * abs(A_A4[0]))

# Souřadnice průsečíku paprsku výslednice s osou x a z
# udělám si rovnici ... M0 = F_x*z - Fz*x
# poté položím x_R = [x,0] a z_r = [0,z]

A_x_R = A_Mr_0 / abs(A_Fv_z)
A_z_R = A_Mr_0 / abs(A_Fv_x)

### ČÁST B)
## ZADÁNÍ
# Body
B_A1 = (3*a, 0)
B_B1 = (7*c, 3*b)

B_A2 = (0, 4*b)
B_alfa2 = 20*c + 100

B_A3 = (-3*c, 0)
B_B3 = (0, -4*a)

## ŘEŠENÍ ČÁSTI B)
# Kosíny pro reakce
# Reakce 1
B_vek_R1 = (B_B1[0] - B_A1[0], B_B1[1] - B_A1[1])
B_R1_odvesna = np.sqrt(B_vek_R1[0]**2 + B_vek_R1[1]**2)
B_cx_R1x = abs(B_vek_R1[0])/B_R1_odvesna
B_cz_R1z = abs(B_vek_R1[1])/B_R1_odvesna

# Reakce 2
B_cx_R2x = np.sin(np.radians(B_alfa2 - 90))
B_cz_R2z = np.cos(np.radians(B_alfa2 - 90))

# Reakce 3
B_vek_R3 = (B_B3[0] - B_A3[0], B_B3[1] - B_A3[1])
B_R3_odvesna = np.sqrt(B_vek_R3[0]**2 + B_vek_R3[1]**2)
B_cx_R3x = abs(B_vek_R3[0])/B_R3_odvesna
B_cz_R3z = abs(B_vek_R3[1])/B_R3_odvesna

# Sestavení podmínky rovnováhy
# směr x ... R1x - R2x + R3x + Fv_x = 0
# směr z ... R1z + R2z - R3z + Fv_z = 0
# moment 0 ... - R1z * r1 - R2x * r2 - R3z * r3 + M0 = 0
# pro složky výslednice uvažuji skutečná znaménka z výpočtu

# matice kosínu
if B_vek_R1[1] < 0:
    B_MAT_kosiny = np.array([[-B_cx_R1x, - B_cx_R2x, B_cx_R3x],
                            [B_cz_R1z, B_cz_R2z, - B_cz_R3z],
                            [- B_cz_R1z * abs(B_A1[0]), - B_cx_R2x * abs(B_A2[1]), - B_cz_R3z * abs(B_A3[0])]])
else:
    B_MAT_kosiny = np.array([[B_cx_R1x, - B_cx_R2x, B_cx_R3x],
                            [B_cz_R1z, B_cz_R2z, - B_cz_R3z],
                            [- B_cz_R1z * abs(B_A1[0]), - B_cx_R2x * abs(B_A2[1]), - B_cz_R3z * abs(B_A3[0])]])

# vektor zatížení
B_VEK_zatizeni = np.array([A_Fv_x, A_Fv_z, A_Mr_0])

# Výpočet reakcí
B_VEK_reakci = np.linalg.solve(B_MAT_kosiny, B_VEK_zatizeni)

B_R1 = B_VEK_reakci[0]
B_R2 = B_VEK_reakci[1]
B_R3 = B_VEK_reakci[2]

### ČÁST C)
## ZADÁNÍ
# Síla F1
C_F1 = 24*c
C_A1 = (7*b, 4*c)
C_alfa1 = 15*a + 15

# Síla F2
C_F2 = 36*a
C_A2 = (0, 3*b)

# Síla F3
C_F3 = 71*b
C_A3 = (2*c, 0)

# Body reakcí
C_B = (5*c, 0)
C_C = (-2*a, 4*b)

## ŘEŠENÍ ČÁSTI C)
# Výpočet a rozložení sil do jejich složek
# Síla F1
C_F1_x = C_F1 * np.cos(np.radians(C_alfa1))
C_F1_z = C_F1 * np.sin(np.radians(C_alfa1))

# Síla F2
C_F2_x = C_F2

# Síla F3
C_F3_z = C_F3

# sestavení podmínek rovnováhy
# podmínka ve směru x (zjištění R2x)
C_R2x = - C_F1_x - C_F2_x

# momentová podmínka kolem bodu B (zjištění R2z)
C_R2z = (- C_F1_x * (abs(C_A1[1])) + C_F1_z * (abs(C_A1[0]) - abs(C_B[0])) - C_F2_x * abs(C_A2[1])
         + C_F3_z * (abs(C_B[0]) - abs(C_A3[0])) - C_R2x * abs(C_C[1])) / (abs(C_C[0]) + abs(C_B[0]))

# podmínka ve směru z (zjištění R1)

C_R1 = - C_F1_z + C_F3_z - C_R2z

### ČÁST D)
## ZADÁNÍ
# Síla F1
D_F1 = 50*a
D_r1 = 3*b

# Síla F2
D_F2 = 18*b
D_r2 = 3.3*c

# Síla F3
D_F3 = 30*b
D_r3 = 2.7*a

# Síla F4
D_F4 = 10*c
D_r4 = 2.7*b

## ŘEŠENÍ ČÁSTI D)
D_Fv_z = - D_F1 + D_F2 - D_F3 + D_F4

# moment k počátku 0
D_Mr_0 = D_F1 * D_r1 - D_F2 * (D_r1 + D_r2) + D_F3 * (D_r1 + D_r2 + D_r3) - D_F4 * (D_r1 + D_r2 + D_r3 + D_r4)

# Úhel musí být v ve směru z (jde jen o znaménko výslednice)
if D_Fv_z < 0:
    D_alfa = 270
else:
    D_alfa = 90

# Určení ramene výsldnice (stejně jako v části B)
# udělám rovnici ... M0 = F_x*z - Fz*x  --> v mém případě jde o z_r = [0,z]
D_x_R = D_Mr_0 / abs(D_Fv_z)

print()
