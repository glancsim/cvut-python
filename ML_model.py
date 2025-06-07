
# tohle je potřeba si naimportovat, pandas pro čtení dat, sklearn obsahuje spoustu užitečných funkcí pro ML, tensorflow se hodí k natrénování modelu
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense

# Načtení dat
file_path = 'optimization_data.xlsx'  # můžete si uložit kamkoliv, tohle je relativní cesta
sheet_name = 'optimization_results'
data = pd.read_excel(file_path, sheet_name=sheet_name)  # tímto se data načtou

# Příprava vstupů a výstupů
X = data[['A', 'B','n']].values  # Vstupy
y = data[['a_c', 'a_r', 'a_s']].values  # Výstupy


# Rozdělení na trénovací a testovací sadu
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)  # tady se train/test rozdělí v poměru 80:20, random state může být 0 a pak se vždy trénuje na datech vstupujících do modelu během trénování v různém pořadí, ale když se napíše konkrétní číslo (třeba 42, to se běžně používá, ani nevím proč 🙂), lze opakovat trénování modelu a natrénuje se úplně stejně; to je dobré pro testování jiných parametrů, aby zde nebyl vliv náhody

# Normalizace dat
scaler_X = StandardScaler()
scaler_y = StandardScaler()

X_train_scaled = scaler_X.fit_transform(X_train)
X_test_scaled = scaler_X.transform(X_test)

y_train_scaled = scaler_y.fit_transform(y_train)
y_test_scaled = scaler_y.transform(y_test)

# Vytvoření modelu - v tom sequential modelu se jednoduše za sebou nadefinují jednotlivé vrstvy; tady se jedná o 3 vrstvy, přičemž poslední vrstva poskytne výsledky
model = Sequential([
    Dense(64, activation='relu', input_shape=(X_train_scaled.shape[1],)),
    Dense(64, activation='relu'),
    Dense(y_train_scaled.shape[1])  # Počet neuronů odpovídá počtu výstupů
])

# Kompilace modelu
model.compile(optimizer='adam', loss='mse')

# Trénování modelu
history = model.fit(X_train_scaled, y_train_scaled, epochs=100, validation_split=0.2, verbose=1)  # verbose může být 0, 1 nebo 2 a jen říká kolik se toho má vypisovat do konzole; 100 epoch může být málo; validation split znamená, že se posuzuje performance modelu na 20% vzorků, nelze ověřovat na datech, na které se trénuje, protože by se model přetrénoval: https://www.investopedia.com/terms/o/overfitting.asp

# Vyhodnocení modelu
loss = model.evaluate(X_test_scaled, y_test_scaled)
print(f'Test Loss: {loss}')

# Předpovědě na nových, pro model neznámých datech (= testovacích)
predictions_scaled = model.predict(X_test_scaled)

# Invertování škálování (tady se to zase musí naškálovat z toho intervalu <0,1> do původní škály hodnot vstupních dat 
predictions = scaler_y.inverse_transform(predictions_scaled)

# Zobrazení několika předpovědí (to je jen takový nástřel toho jak si ověřit výsledky, ale spíše náhled, než analýza...)
for i in range(5):
    print(f'Vstupy: {X_test[i]}, Skutečné výstupy: {y_test[i]}, Předpověď: {predictions[i]}')

# Uložení modelu
model.save('optModel_v2.keras')

# Uložení škálovačů
joblib.dump(scaler_X, 'scaler_X_v2.pkl')
joblib.dump(scaler_y, 'scaler_y_v2.pkl')

print("Model a škálování uloženy.")