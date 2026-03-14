import numpy as np

# ÚKOL 6 - Reakce složených soustav (přednášející Lepš)
### KOEFICIENTY

a = 1.3
b = 1.4
c = 1.4

### PŘÍKLAD A)
## ZADÁNÍ
#Rozměry konstrukce
A_x1 = 6*c
A_x2 = 1
A_x3 = 2*a
A_x4 = 3*b
A_z1 = 4*a
A_z2 = 4*b

A_r1 = A_x1 + A_x2 + A_x3 + A_x4
A_r2 = A_x2 + A_x3 + A_x4
A_r3 = A_x3 + A_x4
A_r4 = A_x4
A_r5 = A_z1 + A_z2
A_r6 = A_z1

# Síly
A_F1 = 10*c
A_F2 = 15*b

# Spojité zatížení
A_f1 = 15*a
A_f2 = 10*b

#Momenty
A_M1 = 3*b

## ŘEŠENÍ
# Deska IV
# moment kolem e
A_C = (A_F1 * A_x2 + A_F2 * (A_x2 + A_x3) + A_M1) / (-(A_x2 + A_x3))
# H
A_E_H = 0
# V
A_E_V = A_C + A_F1 + A_F2

# Deska I
# moment kolem g
A_A = (- A_f1 * A_x1**2 / 2) / (np.cos(np.radians(30)) * A_x1 + np.sin(np.radians(30)) * (A_r5))
# H
A_GI_H = - A_A * np.sin(np.radians(30))
# V
A_GI_V = - A_A * np.cos(np.radians(30)) - A_f1 * A_x1

# Deska III
# Moment g
A_B_H = 0

# Globální
# Moment g
A_B_V = (- A_A * np.cos(np.radians(30)) * A_r1 - A_C * A_r4 - A_F1 * A_r3 - A_F2 * A_r4 + A_M1 -
         (A_f1 * ((A_r1**2) / 2)) - (A_f2 * (A_r5**2) / 2)) / A_r2
# H
A_D_H = - A_A * np.sin(np.radians(30)) - A_B_H + A_f2 * A_r5
# V
A_D_V = - A_A * np.cos(np.radians(30)) - A_B_V - A_C - A_F1 - A_F2 - A_f1 * A_r1

# Deska II
# H
A_GII_H = A_D_H - A_f2 * A_r5
# V
A_GII_V = A_D_V + A_f1 * A_r2

### PŘÍKLAD B)
## ZADÁNÍ
#Rozměry konstrukce
B_x1 = 3*a
B_x2 = b
B_x3 = 3*b
B_x4 = 3*c
B_z1 = 2*a
B_z2 = 2*b
B_z3 = 2*c

# Síly
B_F1 = 20*a
omega = (20+5*b)
B_F2 = 50*b

# Spojité zatížení
B_f1 = 15*b
B_f2 = 15*c

## ŘEŠENÍ
# Deska IV
# Moment e
B_C_H = B_F1 * np.sin(np.radians(omega)) * B_z3 / (B_z1 + B_z2 + B_z3)
# H
B_E_H = B_C_H - B_F1 * np.sin(np.radians(omega))

# Deska II
# Moment d
B_E_V = (B_E_H * B_z3 + (B_f2 * (B_x3 + B_x4)**2)/2) / -(B_x3 + B_x4)
# H
B_DII_H = - B_E_H
# V
B_DII_V = - B_E_V - B_f2 * (B_x3 + B_x4)

# Deska IV
# V
B_C_V = B_E_V - B_F1 * np.cos(np.radians(omega))

# Výpočet reakcí B_H a BV pomocí matice o 2 neznámých
# podímnky - momentová na desce III kolem d, globální momentová v A
# moment IIIv d: B_H*r - B_V*r = F2*r
# moment G v a:  B_H*r - B_V*r = C_V*r + C_H*r + F1z*r - F1x*r + F2*r + f1*l1**2/2) + f2*l2*r2)
B_MAT_nezname = np.array([[ B_z1 + B_z2, - B_x3],
                        [B_z1, - (B_x1 + B_x3)]])

B_VEK_zatizeni = np.array(
    [B_F2 * B_x2,
     B_C_V * (B_x1+B_x3+B_x4) - B_C_H * B_z1 + B_F1 * np.cos(np.radians(omega)) * (B_x1+B_x3+B_x4) -
     B_F1 * np.sin(np.radians(omega)) * B_z2 + B_F2 * (B_x1 + B_x2) + B_f1 * B_x1 * B_x1/2 +
     B_f2 * (B_x3 + B_x4) * (B_x1 + (B_x3 + B_x4)/2)]
    )

VEK_reakce_B = np.linalg.solve(B_MAT_nezname, B_VEK_zatizeni)

B_B_H = VEK_reakce_B[0]
B_B_V = VEK_reakce_B[1]

# Deska III
# H
B_DIII_H = B_B_H
# V
B_DIII_V = B_B_V + B_F2

# Deska I
# H
B_A_H = B_DII_H - B_DIII_H
# V
B_A_V = B_DII_V - B_DIII_V - B_f2 * B_x1

print()