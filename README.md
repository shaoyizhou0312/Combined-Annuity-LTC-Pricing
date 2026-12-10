# Combined_Annuity_Simulation

# Combined Annuity & LTC Pricing Simulation
**Author:** Shaoyi, Zhou
**Course/Context:** Personal Project replicating actuarial paper (Wirtschaftsmathematik portfolio)

## 📌 Project Overview
This project replicates the pricing model from a published actuarial paper comparing **Current LTC Underwriting vs. Minimal Underwriting** for a combined Income Annuity and Long-Term Care (LTC) product. 

Using a synthetic cohort of 100,000 individuals, the project simulates mortality, LTC incidence (ADL 2+ and 4+), and applies present-value discounting to calculate premiums. It visualizes the impact of adverse selection and inflation protection.

## 🛠 Methodology
1. **Synthetic Data Generation (`data_gen.py`)**: 
   - Cohort split into 3 groups (Current Purchasers, Minimal Prospective, Minimal Non-purchasers).
   - Survival times modeled using lognormal distributions; ADL onset and durations modeled using exponential distributions calibrated to the paper\'\s Table 2.
2. **Actuarial Pricing (`Premium.py`)**:
   - Discount rate: \(r = 6\%\) (nominal).
   - Annuity: $1,000/mo with a 10-year minimum guarantee.
   - LTC Benefits: $2,000/mo (2+ ADL) and $1,000/mo (4+ ADL).
   - Expense loadings: 3.5% (Annuity) / 18% (LTC).
   - Inflation scenarios: 3% COLA for Annuity, 5% COLA for LTC.
3. **Visualization (`plot_final.py`)**: 
   - Compares simulated premiums with the paper's published Table 3.
   - Analyzes the financial impact of inflation protection.

## 📊 Key Findings & Results

![Four Conclusions Analysis](four_conclusions_analysis.png)

**1. Adverse Selection in LTC is limited:**
Moving from Current to Minimal underwriting expands the pool. While annuity premiums drop (due to shorter life expectancy of the expanded pool), LTC premiums remain stable. The exclusion of the worst 2% risk offsets the inclusion of "poor risks".

**2. Inflation Amplifies Liabilities:**
![Inflation Impact](inflation_impact.png)
Adding inflation protection (3% vs 5%) disproportionately increases the LTC premium compared to the annuity, confirming the compounding leverage effect of the formula \((1+i)/(1+r)^t\).

## ⚠️ Limitations
- **Synthetic Data**: The cohort uses heuristic distributions calibrated to target means, not raw actuarial tables. Hence, absolute premium values differ from the paper.
- **Constant Incidence**: LTC onset probability is modeled independently of age, unlike real age-dependent incidence rates.
- **Relative Accuracy**: The project successfully replicates the *directional trends* and *marginal effects* (e.g., premium drops by ~3.4% when switching to minimal underwriting).

## 🚀 How to Reproduce
Ensure you have Python 3.9+ installed.
```bash
# 1. Install dependencies
pip install numpy pandas matplotlib

# 2. Generate synthetic cohort
python data_gen.py

# 3. Calculate premiums and export data
python Premium.py

# 4. Generate analysis charts
python plot.py
