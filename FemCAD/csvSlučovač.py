import pandas as pd
import glob
import os

# Cesta ke složce se soubory
slozka = "C:\GitHub\python\FemCAD\data"  # např. "C:/data"

# Najde všechny CSV soubory ve složce
csv_soubory = glob.glob(os.path.join(slozka, "*.csv"))

# Načte všechny CSV soubory do seznamu datových rámců
df_list = [pd.read_csv(soubor) for soubor in csv_soubory]

# Sloučí je do jednoho datového rámce
spojeny_df = pd.concat(df_list, ignore_index=True)

# Uloží výsledek do nového CSV
spojeny_df.to_csv(os.path.join(slozka, "slouceny_soubor.csv"), index=False)

print("Hotovo! Výstup uložen jako slouceny_soubor.csv")
