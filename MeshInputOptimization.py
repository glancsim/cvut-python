import pandas as pd
from concurrent.futures import ProcessPoolExecutor
from StructureOptimization import objective, calculate_utilizations, minimize, bounds, constraints

# Funkce pro zpracování jednoho řádku
def process_row(row_index, row):
    A, B, n = row['A'], row['B'], int(row['n'])

    # Počáteční parametry na základě vstupů
    a_c = max(0.1, 0.02 * (A * B)**0.5)
    a_r = max(0.1, 0.1 * A)
    a_s = max(0.04, 0.02 * B * (n + 1))
    initial_params = [a_c, a_r, a_s]

    # Optimalizace
    result = minimize(
        objective,
        initial_params,
        method='trust-constr',
        bounds=bounds,
        constraints=constraints
    )

    # Výpočet utilizací
    util_c, util_r, util_s = calculate_utilizations(result.x)

    # Zkontroluj, zda jsou všechny utilizace <= 1
    initial_conditions_met = all(u <= 1 for u in [util_c, util_r, util_s])

    # Výpis aktuální iterace a vstupních hodnot
    print(f"Iterace {row_index + 1}: A = {A:.2f}, B = {B:.2f}, n = {n}, Conditions: {initial_conditions_met}")

    if initial_conditions_met:
        return {
            "A": A,
            "B": B,
            "n": n,
            "a_c": result.x[0],
            "a_r": result.x[1],
            "a_s": result.x[2],
            "util_c": util_c,
            "util_r": util_r,
            "util_s": util_s,
            "objective": result.fun
        }
    return None

# Hlavní blok pro spuštění kódu
if __name__ == "__main__":
    # Načtení testovací sady
    test_data = pd.read_csv("test_data.csv")

    # Paralelní zpracování s iterací
    results = []
    with ProcessPoolExecutor() as executor:
        # Vytvoření úkolů s indexem a řádkem
        futures = [executor.submit(process_row, index, row) for index, row in test_data.iterrows()]
        for future in futures:
            result = future.result()
            if result is not None:
                results.append(result)

    # Uložení výsledků do CSV
    results_df = pd.DataFrame(results)
    results_df.to_csv("optimization_results.csv", index=False)

    print("Optimalizace dokončena. Výsledky byly uloženy do 'optimization_results.csv'.")
