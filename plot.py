import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Data Preparation
df = pd.read_csv("plot_data.csv")
df_base = df[df["Scenario"] == "base"]
df_infl = df[df["Scenario"] == "infl"]

def get_val(dataframe, pool, source, metric):
    """Helper function to dynamically extract values from the dataframe."""
    return dataframe[(dataframe["Pool"] == pool) & (dataframe["Source"] == source)][metric].values[0]

# Plot styling
plt.rcParams['font.sans-serif'] = ['Arial']
plt.rcParams['axes.unicode_minus'] = False
width = 0.35
x = np.arange(2)
labels = ["Current", "Minimal"]

# Canvas 1: Four Underwriting Conclusions (2x2)
fig, axes = plt.subplots(2, 2, figsize=(15, 11))
fig.suptitle('Comprehensive Analysis: Current vs. Minimal Underwriting (No Inflation)', fontsize=16, fontweight='bold', y=0.98)

# Chart 1 (Top-Left): Annuity
ax1 = axes[0, 0]
paper_ann = [get_val(df_base, "Current", "Paper", "Annuity"), get_val(df_base, "Minimal", "Paper", "Annuity")]
sim_ann = [get_val(df_base, "Current", "Simulation", "Annuity"), get_val(df_base, "Minimal", "Simulation", "Annuity")]
ax1.bar(x - width/2, paper_ann, width, label='Paper', color='#4C72B0')
ax1.bar(x + width/2, sim_ann, width, label='Simulation', color='#85A5D6')
ax1.set_title('1. Annuity Premium (Decreases due to shorter survival)', fontsize=11)
ax1.set_ylabel('Premium (USD)')
ax1.set_xticks(x); ax1.set_xticklabels(labels)
ax1.legend(); ax1.grid(axis='y', linestyle='--', alpha=0.7)
for i in range(2):
    ax1.text(i - width/2, paper_ann[i] + 2000, f"${paper_ann[i]:,.0f}", ha='center', fontsize=9)
    ax1.text(i + width/2, sim_ann[i] + 2000, f"${sim_ann[i]:,.0f}", ha='center', fontsize=9)
p_drop = (paper_ann[1]/paper_ann[0]-1)*100
s_drop = (sim_ann[1]/sim_ann[0]-1)*100
ax1.text(0.5, max(paper_ann)*0.9, f"Drop: Paper {p_drop:.1f}% | Sim {s_drop:.1f}%", color='red', ha='center', fontweight='bold', bbox=dict(facecolor='white', alpha=0.8))

# Chart 2 (Top-Right): LTC
ax2 = axes[0, 1]
paper_adl2 = [get_val(df_base, "Current", "Paper", "2+ADL"), get_val(df_base, "Minimal", "Paper", "2+ADL")]
sim_adl2 = [get_val(df_base, "Current", "Simulation", "2+ADL"), get_val(df_base, "Minimal", "Simulation", "2+ADL")]
paper_adl4 = [get_val(df_base, "Current", "Paper", "4+ADL"), get_val(df_base, "Minimal", "Paper", "4+ADL")]
sim_adl4 = [get_val(df_base, "Current", "Simulation", "4+ADL"), get_val(df_base, "Minimal", "Simulation", "4+ADL")]
ax2.bar(x - width/2, paper_adl2, width, label='Paper 2+ADL', color='#DD8452')
ax2.bar(x - width/2, paper_adl4, width, bottom=paper_adl2, label='Paper 4+ADL', color='#EAA27A')
ax2.bar(x + width/2, sim_adl2, width, label='Sim 2+ADL', color='#55A868')
ax2.bar(x + width/2, sim_adl4, width, bottom=sim_adl2, label='Sim 4+ADL', color='#8CD49D')
ax2.set_title('2. LTC Premium (Remains stable - worst 2% excluded)', fontsize=11)
ax2.set_ylabel('LTC Premium (USD)')
ax2.set_xticks(x); ax2.set_xticklabels(labels)
ax2.legend(loc='upper right', fontsize=8); ax2.grid(axis='y', linestyle='--', alpha=0.7)

# Chart 3 (Bottom-Left): Combined
ax3 = axes[1, 0]
paper_comb = [get_val(df_base, "Current", "Paper", "Combined"), get_val(df_base, "Minimal", "Paper", "Combined")]
sim_comb = [get_val(df_base, "Current", "Simulation", "Combined"), get_val(df_base, "Minimal", "Simulation", "Combined")]
ax3.bar(x - width/2, paper_comb, width, label='Paper', color='#8172B3')
ax3.bar(x + width/2, sim_comb, width, label='Simulation', color='#A699D6')
ax3.set_title('3. Combined Premium (Minimal is cheaper than Current)', fontsize=11)
ax3.set_ylabel('Combined Premium (USD)')
ax3.set_xticks(x); ax3.set_xticklabels(labels)
ax3.legend(); ax3.grid(axis='y', linestyle='--', alpha=0.7)
for i in range(2):
    ax3.text(i - width/2, paper_comb[i] + 2000, f"${paper_comb[i]:,.0f}", ha='center', fontsize=9)
    ax3.text(i + width/2, sim_comb[i] + 2000, f"${sim_comb[i]:,.0f}", ha='center', fontsize=9)
p_comb_drop = (paper_comb[1]/paper_comb[0]-1)*100
s_comb_drop = (sim_comb[1]/sim_comb[0]-1)*100
ax3.text(0.5, max(paper_comb)*0.9, f"Drop: Paper {p_comb_drop:.1f}% | Sim {s_comb_drop:.1f}%", color='red', ha='center', fontweight='bold', bbox=dict(facecolor='white', alpha=0.8))

# Chart 4 (Bottom-Right): All vs Minimal
ax4 = axes[1, 1]
# Dynamically fetch data for 'All' and 'Minimal'
paper_all_comb = get_val(df_base, "All", "Paper", "Combined")
sim_all_comb = get_val(df_base, "All", "Simulation", "Combined")
paper_min_comb = get_val(df_base, "Minimal", "Paper", "Combined")
sim_min_comb = get_val(df_base, "Minimal", "Simulation", "Combined")

ax4.bar(x - width/2, [paper_all_comb, paper_min_comb], width, label='Paper', color='#C44E52')
ax4.bar(x + width/2, [sim_all_comb, sim_min_comb], width, label='Simulation', color='#E27C80')
ax4.set_title('4. Entire Cohort (All) vs Expanded Pool (Minimal)', fontsize=11)
ax4.set_ylabel('Combined Premium (USD)')
ax4.set_xticks(x); ax4.set_xticklabels(["All Persons", "Minimal"])
ax4.legend(); ax4.grid(axis='y', linestyle='--', alpha=0.7)
for i, val in enumerate([paper_all_comb, paper_min_comb]):
    ax4.text(i - width/2, val + 2000, f"${val:,.0f}", ha='center', fontsize=9)
for i, val in enumerate([sim_all_comb, sim_min_comb]):
    ax4.text(i + width/2, val + 2000, f"${val:,.0f}", ha='center', fontsize=9)

ax4.text(0.5, max(paper_all_comb, sim_all_comb)*0.9, "Gap is minimal:\nAnnuity savings offset LTC risks",
         color='blue', ha='center', fontweight='bold', bbox=dict(facecolor='white', alpha=0.8))

plt.tight_layout()
plt.savefig("four_conclusions_analysis.png", dpi=300, bbox_inches='tight')
plt.close()


# Canvas 2: Inflation Impact (Amplification Effect)
fig2, ax_infl = plt.subplots(figsize=(10, 6))

# We use the Current pool as an example, calculating the premium increase from no-inflation to inflation.
# Paper note: All Persons: Annuity increased by 27.4%, LTC increased by 123.5%
paper_base_ann = get_val(df_base, "Current", "Paper", "Annuity")
paper_infl_ann = get_val(df_infl, "Current", "Paper", "Annuity")
sim_base_ann = get_val(df_base, "Current", "Simulation", "Annuity")
sim_infl_ann = get_val(df_infl, "Current", "Simulation", "Annuity")

paper_base_ltc = get_val(df_base, "Current", "Paper", "2+ADL") + get_val(df_base, "Current", "Paper", "4+ADL")
paper_infl_ltc = get_val(df_infl, "Current", "Paper", "2+ADL") + get_val(df_infl, "Current", "Paper", "4+ADL")
sim_base_ltc = get_val(df_base, "Current", "Simulation", "2+ADL") + get_val(df_base, "Current", "Simulation", "4+ADL")
sim_infl_ltc = get_val(df_infl, "Current", "Simulation", "2+ADL") + get_val(df_infl, "Current", "Simulation", "4+ADL")

# Calculate percentage increases
p_ann_growth = (paper_infl_ann / paper_base_ann - 1) * 100
s_ann_growth = (sim_infl_ann / sim_base_ann - 1) * 100
p_ltc_growth = (paper_infl_ltc / paper_base_ltc - 1) * 100
s_ltc_growth = (sim_infl_ltc / sim_base_ltc - 1) * 100

# Grouped bar chart
categories = ['Annuity (3% COLA)', 'LTC (5% COLA)']
x_infl = np.arange(len(categories))

ax_infl.bar(x_infl - width/2, [p_ann_growth, p_ltc_growth], width, label='Paper', color='#4C72B0')
ax_infl.bar(x_infl + width/2, [s_ann_growth, s_ltc_growth], width, label='Simulation', color='#55A868')

ax_infl.set_ylabel('Premium Increase (%)', fontsize=12)
ax_infl.set_title('Impact of Inflation Protection on Current Underwriting Pool', fontsize=14, fontweight='bold')
ax_infl.set_xticks(x_infl)
ax_infl.set_xticklabels(categories, fontsize=12)
ax_infl.legend()
ax_infl.grid(axis='y', linestyle='--', alpha=0.7)

# Annotate percentages
for i in range(2):
    ax_infl.text(i - width/2, [p_ann_growth, p_ltc_growth][i] + 2, f"+{p_ann_growth if i==0 else p_ltc_growth:.1f}%", ha='center', fontweight='bold')
    ax_infl.text(i + width/2, [s_ann_growth, s_ltc_growth][i] + 2, f"+{s_ann_growth if i==0 else s_ltc_growth:.1f}%", ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig("inflation_impact.png", dpi=300, bbox_inches='tight')
plt.show()
