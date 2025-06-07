import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from tensorflow.keras.models import load_model

# 1. Načtení modelu a škálovačů
print("Načítání modelu a škálovačů...")
loaded_model = load_model('optModel_v2.keras')
scaler_X = joblib.load('scaler_X_v2.pkl')
scaler_y = joblib.load('scaler_y_v2.pkl')
print("Model a škálovače úspěšně načteny.")

# 2. Načtení a příprava dat
print("Načítání původních dat...")
file_path = 'optimization_data.xlsx'
sheet_name = 'optimization_results'
data = pd.read_excel(file_path, sheet_name=sheet_name)

# Příprava vstupů a výstupů - podle upravené struktury
X = data[['A', 'B', 'n']].values  # Vstupy nyní zahrnují A, B a n
y = data[['a_c', 'a_r', 'a_s']].values  # Výstupy jsou a_c, a_r a a_s

# Rozdělení dat se stejným random_state jako při trénování
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"Data načtena. Počet testovacích vzorků: {len(X_test)}")

# 3. Predikce na testovacích datech
print("Provádění predikcí na testovacích datech...")
X_test_scaled = scaler_X.transform(X_test)
predictions_scaled = loaded_model.predict(X_test_scaled)
predictions = scaler_y.inverse_transform(predictions_scaled)
print("Predikce dokončeny.")

# 4. Výpočet metrik a vyhodnocení modelu
print("\n--- Vyhodnocení modelu ---")
output_names = ['a_c', 'a_r', 'a_s']  # Upravené názvy výstupů
metrics = {}

for i, name in enumerate(output_names):
    mse = mean_squared_error(y_test[:, i], predictions[:, i])
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_test[:, i], predictions[:, i])
    r2 = r2_score(y_test[:, i], predictions[:, i])
    
    metrics[name] = {
        'MSE': mse,
        'RMSE': rmse,
        'MAE': mae,
        'R²': r2
    }
    
    print(f"\nMetriky pro {name}:")
    print(f"  MSE: {mse:.6f}")
    print(f"  RMSE: {rmse:.6f}")
    print(f"  MAE: {mae:.6f}")
    print(f"  R²: {r2:.6f}")

# 5. Vizualizace výsledků - Scatter ploty pro všechny výstupy
plt.figure(figsize=(15, 5))
plt.subplot(1, 3, 1)
plt.scatter(y_test[:, 0], predictions[:, 0], alpha=0.7)
plt.xlabel('Skutečná hodnota (a_c)')
plt.ylabel('Předpověď (a_c)')
plt.title('a_c: Predikce vs. skutečnost')
plt.plot([min(y_test[:, 0].min(), predictions[:, 0].min()), 
          max(y_test[:, 0].max(), predictions[:, 0].max())], 
         [min(y_test[:, 0].min(), predictions[:, 0].min()), 
          max(y_test[:, 0].max(), predictions[:, 0].max())], 
         'k--')

plt.subplot(1, 3, 2)
plt.scatter(y_test[:, 1], predictions[:, 1], alpha=0.7)
plt.xlabel('Skutečná hodnota (a_r)')
plt.ylabel('Předpověď (a_r)')
plt.title('a_r: Predikce vs. skutečnost')
plt.plot([min(y_test[:, 1].min(), predictions[:, 1].min()), 
          max(y_test[:, 1].max(), predictions[:, 1].max())], 
         [min(y_test[:, 1].min(), predictions[:, 1].min()), 
          max(y_test[:, 1].max(), predictions[:, 1].max())], 
         'k--')

plt.subplot(1, 3, 3)
plt.scatter(y_test[:, 2], predictions[:, 2], alpha=0.7)
plt.xlabel('Skutečná hodnota (a_s)')
plt.ylabel('Předpověď (a_s)')
plt.title('a_s: Predikce vs. skutečnost')
plt.plot([min(y_test[:, 2].min(), predictions[:, 2].min()), 
          max(y_test[:, 2].max(), predictions[:, 2].max())], 
         [min(y_test[:, 2].min(), predictions[:, 2].min()), 
          max(y_test[:, 2].max(), predictions[:, 2].max())], 
         'k--')

plt.tight_layout()
plt.show()

# 6. Detailní scatter ploty s metrikami
plt.figure(figsize=(15, 10))
for i, name in enumerate(output_names):
    plt.subplot(1, 3, i+1)
    plt.scatter(y_test[:, i], predictions[:, i], alpha=0.7)
    plt.xlabel(f'Skutečná hodnota {name}')
    plt.ylabel(f'Předpověď {name}')
    plt.title(f'Predikce vs. skutečnost pro {name}')
    
    # Přidání diagonály (ideální predikce)
    min_val = min(y_test[:, i].min(), predictions[:, i].min())
    max_val = max(y_test[:, i].max(), predictions[:, i].max())
    plt.plot([min_val, max_val], [min_val, max_val], 'k--')
    
    # Přidání informace o metrikách do grafu
    plt.text(0.05, 0.95, f"RMSE: {metrics[name]['RMSE']:.4f}\nR²: {metrics[name]['R²']:.4f}\nMAE: {metrics[name]['MAE']:.4f}", 
             transform=plt.gca().transAxes, verticalalignment='top', 
             bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
plt.tight_layout()
plt.show()

# 7. Analýza reziduí (chyb)
plt.figure(figsize=(15, 10))
for i, name in enumerate(output_names):
    residuals = y_test[:, i] - predictions[:, i]
    
    plt.subplot(1, 3, i+1)
    plt.scatter(y_test[:, i], residuals, alpha=0.7)
    plt.axhline(y=0, color='r', linestyle='-')
    plt.xlabel(f'Skutečná hodnota {name}')
    plt.ylabel(f'Rezidua {name}')
    plt.title(f'Rezidua pro {name}')
    
    # Přidání statistik reziduí
    plt.text(0.05, 0.95, f"Průměr: {np.mean(residuals):.4f}\nStd: {np.std(residuals):.4f}", 
             transform=plt.gca().transAxes, verticalalignment='top',
             bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
plt.tight_layout()
plt.show()

# 8. Histogram reziduí
plt.figure(figsize=(15, 10))
for i, name in enumerate(output_names):
    residuals = y_test[:, i] - predictions[:, i]
    
    plt.subplot(1, 3, i+1)
    plt.hist(residuals, bins=20, alpha=0.7)
    plt.axvline(x=0, color='r', linestyle='-')
    plt.xlabel(f'Chyba predikce {name}')
    plt.ylabel('Četnost')
    plt.title(f'Distribuce chyb pro {name}')
    
plt.tight_layout()
plt.show()

# 9. Relativní chyby (v procentech)
plt.figure(figsize=(15, 10))
for i, name in enumerate(output_names):
    # Vyhneme se dělení nulou
    mask = y_test[:, i] != 0
    rel_errors = np.zeros_like(y_test[:, i])
    rel_errors[mask] = 100 * (predictions[:, i][mask] - y_test[:, i][mask]) / y_test[:, i][mask]
    
    plt.subplot(1, 3, i+1)
    plt.hist(rel_errors[mask], bins=20, alpha=0.7, range=(-50, 50))
    plt.axvline(x=0, color='r', linestyle='-')
    plt.xlabel(f'Relativní chyba {name} (%)')
    plt.ylabel('Četnost')
    plt.title(f'Distribuce relativních chyb pro {name}')
    
    # Výpočet statistik relativních chyb
    mean_rel_error = np.mean(rel_errors[mask])
    median_rel_error = np.median(rel_errors[mask])
    std_rel_error = np.std(rel_errors[mask])
    
    plt.text(0.05, 0.95, f"Průměr: {mean_rel_error:.2f}%\nMedian: {median_rel_error:.2f}%\nStd: {std_rel_error:.2f}%", 
             transform=plt.gca().transAxes, verticalalignment='top',
             bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
plt.tight_layout()
plt.show()

# 10. Analýza vlivu vstupních proměnných
plt.figure(figsize=(15, 15))
input_names = ['A', 'B', 'n']  # Názvy vstupních proměnných

# Pro každý výstup vytvoříme grafy závislosti na vstupech
for i, output_name in enumerate(output_names):
    for j, input_name in enumerate(input_names):
        plt.subplot(3, 3, i*3 + j + 1)
        plt.scatter(X_test[:, j], y_test[:, i], alpha=0.5, label='Skutečné')
        plt.scatter(X_test[:, j], predictions[:, i], alpha=0.5, label='Predikované')
        plt.xlabel(input_name)
        plt.ylabel(output_name)
        plt.title(f'Vliv {input_name} na {output_name}')
        plt.legend()

plt.tight_layout()
plt.show()

print("\nVyhodnocení modelu dokončeno!")