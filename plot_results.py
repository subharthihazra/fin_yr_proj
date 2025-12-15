import matplotlib.pyplot as plt
import numpy as np

# --- DATA FROM YOUR LOGS ---
# Scenario 1: Unoptimized (The run that gave ~911ms)
# Scenario 2: Your Current Firefly Run (382ms)
# Scenario 3: Theoretical Optimal (If Calculator was on Fog)

labels = ['Unoptimized\n(Cloud Only)', 'Firefly Algo\n(Your Result)', 'Target\n(Ideal Fog)']
latency_values = [911.9, 382.2, 85.0]  # ms
energy_cloud   = [2664000, 3049756, 1500000] # Joules
energy_fog     = [166866,  214247,  450000]  # Joules

x = np.arange(len(labels))
width = 0.35

fig, ax1 = plt.subplots(figsize=(10, 6))

# --- PLOT 1: LATENCY (Bar Chart) ---
color = 'tab:red'
ax1.set_xlabel('Optimization Strategy', fontweight='bold')
ax1.set_ylabel('Loop Delay (ms)', color=color, fontweight='bold')
bars = ax1.bar(x, latency_values, width, color=color, alpha=0.7, label='Latency')
ax1.tick_params(axis='y', labelcolor=color)

# Add value labels on top of bars
for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
             f'{height} ms',
             ha='center', va='bottom', color='black', fontweight='bold')

# --- PLOT 2: FOG USAGE (Line Chart) ---
ax2 = ax1.twinx()  # Create a second y-axis sharing the same x-axis
color = 'tab:blue'
ax2.set_ylabel('Fog Node Energy Usage (Joules)', color=color, fontweight='bold')
ax2.plot(x, energy_fog, color=color, marker='o', linewidth=3, markersize=10, label='Fog Usage')
ax2.tick_params(axis='y', labelcolor=color)

# Formatting
plt.title('Performance Comparison: Firefly Algorithm in iFogSim', fontsize=14)
ax1.set_xticks(x)
ax1.set_xticklabels(labels)
plt.grid(axis='y', linestyle='--', alpha=0.5)

fig.tight_layout()
plt.savefig("results.png", dpi=300, bbox_inches="tight")
# plt.show()


