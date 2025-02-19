import numpy as np
import pandas as pd

# Definujeme rozsahy parametrů
A_values = np.linspace(2, 100, 100)  # Šířka haly od 2m do 100m (100 kroků)
B_values = np.linspace(2, 200, 100)  # Délka haly od 2m do 200m (100 kroků)

# Funkce pro výpočet možných hodnot n na základě B
def calculate_n_values(B):
    return np.arange(int(B / 15), int(B / 2) + 1)  # n od B/15 do B/2

# Generujeme kombinace A a B
A, B = np.meshgrid(A_values, B_values)
A = A.flatten()
B = B.flatten()

# Vytvoříme prázdný seznam pro ukládání všech kombinací
data = []

# Pro každou kombinaci A a B přidáme odpovídající hodnoty n
for a, b in zip(A, B):
    n_values = calculate_n_values(b)
    for n in n_values:
        data.append([a, b, n])

# Převedeme data na DataFrame
df = pd.DataFrame(data, columns=['A', 'B', 'n'])

# Rovnoměrné vzorkování z datového souboru
desired_points = 100000  # Počet požadovaných bodů
if len(df) > desired_points:
    step = len(df) // desired_points
    df = df.iloc[::step]  # Vybíráme rovnoměrně rozmístěné řádky

# Výstup
print(df.head())
print(f"Počet datových bodů: {len(df)}")

# Uložíme dataset do CSV
df.to_csv("test_data.csv", index=False)
