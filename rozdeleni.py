import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

# Set up the figure
plt.figure(figsize=(12, 7))

# Parameters for normal distributions
# Load (usually lower mean value)
mean_load = 200      # mean value of load
std_load = 30        # standard deviation of load

# Resistance (usually higher mean value)
mean_resistance = 600  # mean value of resistance
std_resistance = 30   # standard deviation of resistance

# Create x values
x = np.linspace(50, 900, 1000)

# Calculate probability density functions
pdf_load = stats.norm.pdf(x, mean_load, std_load)
pdf_resistance = stats.norm.pdf(x, mean_resistance, std_resistance)

# Calculate quantiles
load_95_quantile = stats.norm.ppf(0.95, mean_load, std_load)  # 95% kvantil zatížení
resistance_5_quantile = stats.norm.ppf(0.05, mean_resistance, std_resistance)  # 5% kvantil odolnosti

# Plotting with improved styling
plt.plot(x, pdf_load, 'r-', linewidth=3, label='Zatížení S', alpha=0.8)
plt.plot(x, pdf_resistance, 'b-', linewidth=3, label='Odolnost R', alpha=0.8)

# Fill areas under curves with different transparency
plt.fill_between(x, pdf_load, alpha=0.2, color='red')
plt.fill_between(x, pdf_resistance, alpha=0.2, color='blue')

# Add vertical lines for mean values with better styling
plt.axvline(mean_load, color='darkred', linestyle=':', linewidth=2, alpha=0.8, 
           label=f'μ_S = {mean_load}')
plt.axvline(mean_resistance, color='darkblue', linestyle=':', linewidth=2, alpha=0.8, 
           label=f'μ_R = {mean_resistance}')

# Add vertical lines for quantiles
plt.axvline(load_95_quantile, color='red', linestyle='--', linewidth=2.5, alpha=0.9,
           label=f'S_k (95% kvantil) = {load_95_quantile:.1f}')
plt.axvline(resistance_5_quantile, color='blue', linestyle='--', linewidth=2.5, alpha=0.9,
           label=f'R_k (5% kvantil) = {resistance_5_quantile:.1f}')

# Highlight the quantile areas
x_load_tail = x[x >= load_95_quantile]
pdf_load_tail = stats.norm.pdf(x_load_tail, mean_load, std_load)
plt.fill_between(x_load_tail, pdf_load_tail, alpha=0.5, color='red', 
                label='Horních 5% zatížení')

x_resistance_tail = x[x <= resistance_5_quantile]
pdf_resistance_tail = stats.norm.pdf(x_resistance_tail, mean_resistance, std_resistance)
plt.fill_between(x_resistance_tail, pdf_resistance_tail, alpha=0.5, color='blue',
                label='Spodních 5% odolnosti')

# Graph settings
plt.xlabel('Hodnota', fontsize=12)
plt.ylabel('Hustota pravděpodobnosti', fontsize=12)
plt.title('Metoda částečných součinitelů bezpečnosti\nCharakteristické hodnoty zatížení a odolnosti', 
          fontsize=14, fontweight='bold')
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=10)
plt.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)

# Add text annotations for quantiles
plt.annotate(f'S_k = {load_95_quantile:.1f}', 
             xy=(load_95_quantile, stats.norm.pdf(load_95_quantile, mean_load, std_load)),
             xytext=(load_95_quantile + 20, stats.norm.pdf(load_95_quantile, mean_load, std_load) + 0.005),
             arrowprops=dict(arrowstyle='->', color='red', alpha=0.7),
             fontsize=10, color='darkred', fontweight='bold')

plt.annotate(f'R_k = {resistance_5_quantile:.1f}', 
             xy=(resistance_5_quantile, stats.norm.pdf(resistance_5_quantile, mean_resistance, std_resistance)),
             xytext=(resistance_5_quantile - 30, stats.norm.pdf(resistance_5_quantile, mean_resistance, std_resistance) + 0.005),
             arrowprops=dict(arrowstyle='->', color='blue', alpha=0.7),
             fontsize=10, color='darkblue', fontweight='bold')

plt.tight_layout()
plt.show()
