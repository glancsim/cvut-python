import pandas as pd

# Načtení dat (přizpůsob cestu k souboru)
df = pd.read_csv("C:\GitHub\python\FemCAD\Kategorie\data.csv", sep="\t", header=None, names=["Name", "Identifiers"])

# Rozdělení identifikátorů podle čárky
df["Identifiers"] = df["Identifiers"].str.split(",")

# Rozložení do řádků
df = df.explode("Identifiers")

# Očištění mezer a odstranění #
df["Identifiers"] = df["Identifiers"].str.strip().str.replace("#", "", regex=False)

# Uložení výsledku
df.to_csv("data_clean.csv", index=False)
print("Hotovo, výsledek uložen do data_clean.csv")
