import numpy as np
import pandas as pd
# Initialize the random number generator for reproducibility
rng = np.random.default_rng(42)

# Total number of individuals in the simulated cohort
N = 100000
# Use Table 2 in paper to generate Dataframe
# Divide all persons to 3 groups: prospective purchasers in current ltc underwriting,
# cunrrent nonpurchasers but prospective purchasers in minimal underwriting and nonpurchasers in both underwriting
Targets = {
    "A_curr_prospective": {
        "n": int(N * 0.771),
        "p_m": 0.437, "p_f": 0.563,
        "surv": 19.5,   # given in paper
        "p_adl2": 0.690, "dur2": 1.5,
        "p_adl4": 0.516, "dur4": 0.7,
    },
    "B_curr_non_min_prospective": {           # calculated according to nonpurchasers in current LTC and minimal underwriting
        "n": int(N * 0.209),
        "p_m": 0.556, "p_f": 0.444,
        "surv": 12.3,
        "p_adl2": 0.636, "dur2": 1.09,
        "p_adl4": 0.452, "dur4": 0.47,
    },
    "C_min_non": {
        "n": int(N * 0.020),
        "p_m": 0.551, "p_f": 0.449,
        "surv": 5.9,                 # mean of minimal underwriting pool
        "p_adl2": 1.0, "dur2": 5.8,
        "p_adl4": 0.742, "dur4": 2.0,
    },
}
def generate_standard_group(n, target, rng, group_name, p_m):
    g = pd.DataFrame({"group": group_name, "age_purchase": 65}, index=range(n))
    g["gender"] = rng.choice(["Female", "Male"], size=n, p=[1-p_m, p_m])

    # Generate survival years (Using lognormal for longevity tail)
    # Adjust the parameter to offset the mean reduction caused by clip()
    mu = np.log(target["surv"]) - 0.65**2/2
    g["survival_years"] = rng.lognormal(mu*1.02, 0.65, n).clip(0.5, 45)
    g["death_age"] = g["age_purchase"] + g["survival_years"]

    # Generate 2+ ADL
    # To get a net payout duration of ~1.5 years,the total duration from onset to death should be ~1.5 + 0.33 = ~1.83 years
    g["has_adl2"] = rng.random(n) < target["p_adl2"]
    wait_years_2 = 120/365
    # Target total duration = net duration + wait_years
    total_dur2 = target["dur2"] + wait_years_2
    # exponential distributioan
    # Adjust the parameter to offset the mean reduction caused by clip()
    actual_total_dur2 = rng.exponential(total_dur2*0.98,n)

    # Ensure no remaining survival years exists
    actual_total_dur2 = np.minimum(actual_total_dur2, g["survival_years"])
    # Onset = death - actual total duration
    g["adl2_onset_age"] = np.where(
        g["has_adl2"],
        g["death_age"] - actual_total_dur2,
        np.nan
    )
    g["adl2_duration"] = np.where(
        g["has_adl2"],
        g["death_age"] - actual_total_dur2,
        0.0
    )
    # Ensure onset not earlier than purchase
    g["adl2_onset_age"] = g["adl2_onset_age"].clip(lower=g["age_purchase"])
    # Net payout duration = death - wait period - onset
    g["adl2_duration"] = np.where(
        g["has_adl2"],
        (g["death_age"] - wait_years_2 - g["adl2_onset_age"]).clip(lower=0),
        0.0
    )

    # Generate 4+ADL（subgroup of 2+ADL）
    p4_given_2 = target["p_adl4"] / target["p_adl2"] if target["p_adl2"] > 0 else 0.0
    g["has_adl4"] = g["has_adl2"] & (rng.random(n) < p4_given_2)
    wait_years_4 = 90 / 365
    # Target total duration = net duration + wait_years
    total_dur4 = target["dur4"] + wait_years_4
    # exponential distributioan
    # Adjust the parameter to offset the mean reduction caused by clip()
    actual_total_dur4 = rng.exponential(total_dur4*1.93, n)
    # Ensure no remaining survival years exists
    actual_total_dur4 = np.minimum(actual_total_dur4, g["survival_years"])
    # Onset = death - actual total duration
    g["adl4_onset_age"] = np.where(
        g["has_adl4"],
        g["death_age"] - actual_total_dur4,
        np.nan
    )
    # Ensure 4+ onset not earlier than 2+ onset
    g.loc[g["has_adl4"], "adl4_onset_age"] = g.loc[g["has_adl4"], ["adl2_onset_age", "adl4_onset_age"]].max(axis=1)
    g["adl4_onset_age"] = g["adl4_onset_age"].clip(lower=g["age_purchase"])
    # Net payout duration = death - wait period - onset
    g["adl4_duration"] = np.where(
        g["has_adl4"],
        (g["death_age"] - wait_years_4 - g["adl4_onset_age"]).clip(lower=0),
        0.0
    )

    return g

def generate_min_non(n, target, rng, p_m):
    g = pd.DataFrame({"group": "C_min_non", "age_purchase": 65}, index=range(n))
    g["gender"] = rng.choice(["Female", "Male"], size=n, p=[1-p_m, p_m])

    # Generate survival years：~5.9 years
    # Adjust the parameter to offset the mean reduction caused by clip()
    mu = np.log(target["surv"]) - 0.5**2 / 2
    g["survival_years"] = rng.lognormal(mu*0.92, 0.7, n).clip(0.5, 45.0)
    g["death_age"] = g["age_purchase"] + g["survival_years"]

    # Group C is already disabled at purchase
    g["has_adl2"] = True
    g["adl2_onset_age"] = g["age_purchase"]
    # Assumption: chronic already confirmed at purchase; 30-day waiting period starts at purchase.
    # Net payout duration = death - wait peroid - purchase age
    wait_years_2 = 30/365
    g["adl2_duration"] = (g["death_age"] - wait_years_2 - g["adl2_onset_age"]).clip(lower=0)

    # Generate 4+ ADL
    g["has_adl4"] = rng.random(n) < target["p_adl4"]
    # Target 4+ total duration ~2.0 with 90 wait days
    wait_years_4 = 90/365
    total_dur4 = target["dur4"] + wait_years_4
    # exponential distribution
    # Adjust the parameter to offset the mean reduction caused by clip()
    actual_total_dur4 = rng.exponential(total_dur4*1.4, n)
    actual_total_dur4 = np.minimum(actual_total_dur4, g["survival_years"])

    # Onset = death - actual total duration
    g["adl4_onset_age"] = np.where(
        g["has_adl4"],
        g["death_age"] - actual_total_dur4,
        np.nan
    )
    # Ensure 4+ onset not earlier than purchase
    g["adl4_onset_age"] = g["adl4_onset_age"].clip(lower=g["age_purchase"])
    # Net payout duration = death - wait period - onset
    g["adl4_duration"] = np.where(
        g["has_adl4"],
        (g["death_age"] - wait_years_4 - g["adl4_onset_age"]).clip(lower=0),
        0.0
    )

    return g

# Generate group A,B and C
g_A = generate_standard_group(Targets["A_curr_prospective"]["n"], Targets["A_curr_prospective"], rng, "A_curr_prospective", Targets["A_curr_prospective"]["p_m"])
g_B = generate_standard_group(Targets["B_curr_non_min_prospective"]["n"], Targets["B_curr_non_min_prospective"], rng, "B_curr_non_min_prospective", Targets["B_curr_non_min_prospective"]["p_m"])
g_C = generate_min_non(Targets["C_min_non"]["n"], Targets["C_min_non"], rng, Targets["C_min_non"]["p_m"])

df = pd.concat([g_A, g_B, g_C], ignore_index=True)

def summarize(sub):
    return {
        "n": len(sub),
        "pool_size": np.round(len(sub) / len(df),3),
        "mean_surv": sub["survival_years"].mean().round(3),
        "p_adl2": sub["has_adl2"].mean().round(3),
        "dur2": sub.loc[sub["has_adl2"], "adl2_duration"].mean().round(3) if sub["has_adl2"].any() else np.nan,
        "p_adl4": sub["has_adl4"].mean().round(3),
        "dur4": sub.loc[sub["has_adl4"], "adl4_duration"].mean().round(3) if sub["has_adl4"].any() else np.nan,
    }

for grp in ["A_curr_prospective", "B_curr_non_min_prospective", "C_min_non"]:
    print(grp, summarize(df[df["group"] == grp]))

print("\n=== Current nonpurchasers (B+C) ===")
print(summarize(df[df["group"].isin(["B_curr_non_min_prospective", "C_min_non"])]))

print("\n=== Minimal purchasers (A+B) ===")
print(summarize(df[df["group"].isin(["A_curr_prospective", "B_curr_non_min_prospective"])]))

print("\n=== All Persons (A+B+C) ===")
print(summarize(df))

# Save Output
output_filename = "synthetic_cohort.csv"
df.to_csv(output_filename, index = False)
print(f"\nData successfully saved to {output_filename}!")
