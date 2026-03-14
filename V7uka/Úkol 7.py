import numpy as np

# ÚKOL 7 - Osové síly v příhradové konstrukci (přednášející Lepš)
### KOEFICIENTY

a = 1.3
b = 1.4
c = 1.4

### PŘÍKLAD A)
## ZADÁNÍ
# Rozměry
x = 2*a
z = 3*b
odvesna = np.sqrt(x**2 + z**2)

# Síly
F1 = 15*a
F2 = 10*a
F3 = 20*b
F4 = 15*c
F5 = 10*c
F6 = 20*a   # Horizontální síla

## ŘEŠENÍ
# Předoklady
N13 = N16 = 0
N4 = -F1
N12 = -F5

# Globální silová podmínka (H)
Ah = F6

# Průsečná metoda prutami 8, 9 a 15
# Moment v síle F3 - asi styčník h
Av = (-Ah * z - F1 * 2*x - F2 * x) / (-2*x)

# Globální momentová podmínka v c
B = (Av * 4*x - F1 * 4*x - F2 * 3*x - F3 * 2*x - F4 * x) / (-2*x)

# Globální silová podmínka (V)
C = - Av - B + F1 + F2 + F3 + F4 + F5

# Styčník a
# V
N5 = (- Av - N4) / (z/odvesna)
# H
N1 = - Ah - N5 * x/odvesna

# Styčník d
# H
N7 = N1 / (x/odvesna)
# V
N6 = -N7 * (z/odvesna)

# Styčník g
# H
N14 = N13 + N5 * x/odvesna

# Styčník b
# H
N2 = F6
# V
N8 = -B

# Styčník h
# V
N9 = (- F3 - N8 - N7 * z/odvesna) / (z/odvesna)
# H
N15 = N14 + N7 * x/odvesna - N9 * x/odvesna

# Styčník c
# V
N11 = (- C - N12) / (z/odvesna)
# H
N3 = - N11 * x/odvesna

# Styčník e
# V
N10 = - N9 * z/odvesna


def urceni(x):
    if x > 0:
        urceni = "TAH"
    else:
        urceni = "TLAK"
    return urceni


print(round(N1, 4), urceni(N1))
print(round(N2, 4), urceni(N2))
print(round(N3, 4), urceni(N3))
print(round(N4, 4), urceni(N4))
print(round(N5, 4), urceni(N5))
print(round(N6, 4), urceni(N6))
print(round(N7, 4), urceni(N7))
print(round(N8, 4), urceni(N8))
print(round(N9, 4), urceni(N9))
print(round(N10, 4), urceni(N10))
print(round(N11, 4), urceni(N11))
print(round(N12, 4), urceni(N12))
print(round(N13, 4), urceni(N13))
print(round(N14, 4), urceni(N14))
print(round(N15, 4), urceni(N15))
print(round(N16, 4), urceni(N16))

print()
