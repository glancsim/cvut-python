import matplotlib.pyplot as plt
import pandas as pd
from collections import Counter

# Data z obrázku
data = [
    "HiStruct Storage Demo",
    "HiStruct Buildings Demo",
    "HiStruct Modular Demo",
    "HiStruct Buildings Demo",
    "HiStruct Buildings Demo",
    "HiStruct Meeting",
    "HiStruct Storage Demo",
    "HiStruct Meeting",
    "HiStruct Buildings Demo",
    "HiStruct Storage Demo",
    "HiStruct Buildings Demo",
    "HiStruct Roofs Demo",
    "HiStruct Roofs Demo",
    "HiStruct Meeting",
    "HiStruct Buildings Demo",
    "HiStruct Roofs Demo",
    "HiStruct Roofs Demo",
    "HiStruct Buildings Demo",
    "HiStruct Buildings Demo",
    "HiStruct Buildings Demo",
    "HiStruct Roofs Demo",
    "HiStruct Buildings Demo",
    "HiStruct Custom Development Demo",
    "HiStruct Roofs Demo",
    "HiStruct Buildings Demo",
    "HiStruct Modular Demo",
    "HiStruct Roofs Demo",
    "HiStruct Roofs Demo",
    "HiStruct Buildings Demo",
    "HiStruct Roofs Demo",
    "HiStruct Storage Demo",
    "HiStruct Buildings Demo",
    "HiStruct Buildings Demo",
    "HiStruct Buildings Demo",
    "HiStruct Meeting",
    "HiStruct Storage Demo",
    "HiStruct Buildings Demo",
    "HiStruct Storage Demo",
    "HiStruct Buildings Demo",
    "HiStruct Roofs Demo",
    "HiStruct Meeting",
    "HiStruct Buildings Demo",
    "HiStruct Roofs Demo",
    "HiStruct Roofs Demo",
    "HiStruct Buildings Demo",
    "HiStruct Roofs Demo",
    "HiStruct Roofs Demo",
    "HiStruct Roofs Demo",
    "HiStruct Buildings Demo",
    "HiStruct Buildings Demo",
    "HiStruct Custom Development Demo",
    "HiStruct Buildings Demo",
    "HiStruct Modular Demo",
    "HiStruct Buildings Demo",
    "HiStruct Buildings Demo",
    "HiStruct Roofs Demo",
    "HiStruct Modular Demo",
    "HiStruct Modular Demo",
]
# Spočítání výskytů
pocty = Counter(data)

# Seřazení podle počtu (od největšího)
sorted_data = dict(sorted(pocty.items(), key=lambda x: x[1], reverse=True))

# Příprava popisků s počty
labels_s_pocty = [f"{nazev}\n({pocet}x)" for nazev, pocet in sorted_data.items()]

# Vytvoření koláčového grafu
plt.figure(figsize=(14, 10))
colors = plt.cm.Set3(range(len(sorted_data)))

# autopct nyní zobrazí jen procenta, počty máme v labels
plt.pie(sorted_data.values(), 
        labels=labels_s_pocty, 
        autopct='%1.1f%%',
        startangle=90,
        colors=colors,
        textprops={'fontsize': 9})

plt.title('Rozdělení HiStruct projektů podle typu\n(celkem: {} projektů)'.format(len(data)), 
          fontsize=14, fontweight='bold', pad=20)
plt.axis('equal')
plt.tight_layout()
plt.savefig('C:/GitHub/python/FemCAD/bordylek/histruct_kolac.png', dpi=300, bbox_inches='tight')
plt.show()

# Výpis statistik
print("Počet výskytů jednotlivých typů projektů:")
print("="*50)
for nazev, pocet in sorted_data.items():
    procento = (pocet / len(data)) * 100
    print(f"{nazev:45s}: {pocet:2d} ({procento:5.1f}%)")
print("="*50)
print(f"Celkem projektů: {len(data)}")