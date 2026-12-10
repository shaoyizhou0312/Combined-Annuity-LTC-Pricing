import numpy as np
import pandas as pd
import math
#
def pv_annuity(B_annual, survival_years, i, r=0.06, min_years=10.0):
    # 1. Determine the actual payout period
    payout_years = max(min_years,survival_years)
    # 2. Split into full years and the fractional remainder
    full_years = int(payout_years)
    fraction = payout_years - full_years

    pv = 0.0
    # 3. Discount the full years
    # Paper (Fig. 3): annuity COLA 3%/yr, LTC benefit growth 5%/yr, compounded.
    # r = 6% nominal discount rate applies to BOTH scenarios -> comparable.
    for t in range(full_years):
        pv += B_annual * ((1 + i)/(1 + r)) ** (t)

    # 4. Discount the fractional year
    if fraction > 0:
        pv += B_annual * fraction * ((1 + i)/(1 + r)) ** (full_years)

    return pv

def pv_disability(B_annual, onset_age, duration, age_purchase, wait_days, i, r=0.06):
    # duration: net payout duration (waiting period already deducted in cohort)
    # t_start : time from purchase to the FIRST payout = onset + wait - purchase
    #           (shifts the discounting origin to the end of the waiting period)
    # Payout window = [onset + wait, death], length = duration.
    # 1. Convert wait_days and duration to years
    wait_years = wait_days / 365

    # 2. Calculate actual payout years after the waiting period
    # If the disability duration is shorter than the waiting period, no benefit is paid.
    if pd.isna(duration) or duration <= 0:
        return 0.0
    # 3. Determine the payout start time relative to the purchase date (t=0)
    # Benefits start at onset_age - age_purchase + wait_years
    t_start = max(onset_age + wait_years - age_purchase, 0.0)

    # 4. Split the actual payout into full years and the fraction
    full_years = int(duration)
    fraction = duration - full_years

    pv = 0.0
    # 5. Discount the full years of payout
    # Paper (Fig. 3): annuity COLA 3%/yr, LTC benefit growth 5%/yr, compounded.
    # r = 6% nominal discount rate applies to BOTH scenarios -> comparable.
    # t represents the time from purchase to the payout year
    for t in range(full_years):
        time_from_purchase = t_start + t
        pv += B_annual * ((1 + i)/(1 + r)) ** (time_from_purchase)

    # 6. Discount the fractional year
    if fraction > 0:
        time_from_purchase = t_start + full_years
        pv += B_annual * fraction * ((1 + i)/(1 + r)) ** (time_from_purchase)

    return pv

def calculate_pool_premium(pool_df, total_n, inflation):
    # 1. Filter the pool by gender and purchase age
    sub_df = pool_df.copy()
    if len(sub_df) == 0:
        return None

    i_ann = 0.03 if inflation else 0.0
    i_dis = 0.05 if inflation else 0.0
    # 2. Vectorize calculation using apply
    # Annuity: $1000/month = $12000/year, minimum 10 years guarantee
    sub_df["pv_annuity"] = sub_df.apply(
        lambda row: pv_annuity(B_annual=12000, survival_years = row["survival_years"],i=i_ann, r=0.06, min_years=10.0), axis=1)

    # 2+ADL Disability: $2000/month = $24000/year, 120 days wait
    sub_df["pv_adl2"] = sub_df.apply(
        lambda row: pv_disability(B_annual=24000, onset_age = row["adl2_onset_age"],
                                  duration=row["adl2_duration"], age_purchase = row["age_purchase"],
                                  wait_days=120, i=i_dis, r=0.06), axis=1)
    # 4+ADL Disability: $1000/month = $12000/year, 90 days wait
    sub_df["pv_adl4"] = sub_df.apply(
        lambda row: pv_disability(B_annual=12000, onset_age = row["adl4_onset_age"],
                                duration=row["adl4_duration"], age_purchase = row["age_purchase"],
                                wait_days=90, i=i_dis, r=0.06), axis=1)

    # 3. Calculate the mean of the present values
    mean_annuity = sub_df["pv_annuity"].mean()
    mean_adl2 = sub_df["pv_adl2"].mean()
    mean_adl4 = sub_df["pv_adl4"].mean()

    # 4. apply Expense Loading
    # Annuity loading: 3.5%, Disability Loading: 18%
    loaded_annuity = mean_annuity * 1.035
    loaded_adl2 = mean_adl2 * 1.18
    loaded_adl4 = mean_adl4 * 1.18

    # 5. Calculate Combined Premium
    combined = loaded_annuity + loaded_adl2 + loaded_adl4

    return{"inflation":inflation,
           "pool_size":len(sub_df)/total_n,
           "annuity":loaded_annuity,
           "adl2":loaded_adl2,
           "adl4":loaded_adl4,
           "combined":combined}

# ==========================================
# 1. 运行模拟
# ==========================================
df = pd.read_csv("synthetic_cohort.csv")
total_n = len(df)

results_dict = {}
all_pool = df
current_pool = df[df["group"] == "A_curr_prospective"]
current_non = df[df["group"].isin(["B_curr_non_min_prospective", "C_min_non"])]
minimal_pool = df[df["group"].isin(["A_curr_prospective", "B_curr_non_min_prospective"])]
minimal_non = df[df["group"] == "C_min_non"]

pools = [("All", all_pool), ("Current", current_pool),
         ("Current non", current_non), ("Minimal", minimal_pool),
         ("Minimal non", minimal_non)]

for label, pool in pools:
    for infl in [False, True]:
        key = f"{label}_{infl}"
        results_dict[key] = calculate_pool_premium(pool, total_n, infl)

print("--- Simulation Results ---")
for k, v in results_dict.items():
    print(f"{k}: Combined = ${v['combined']:,.2f} (Annuity = ${v['annuity']:,.2f})")

# ==========================================
# 2. 基础输出 (供之前的 premium_chart 画图)
# ==========================================
plot_data_base = []
plot_data_infl = []
for k, v in results_dict.items():
    row = {
        "Pool": k,
        "Annuity": v["annuity"],
        "2+ADL Disability": v["adl2"],
        "4+ADL Disability": v["adl4"],
        "Combined": v["combined"]
    }
    if not v["inflation"]:
        plot_data_base.append(row)
    else:
        plot_data_infl.append(row)

pd.DataFrame(plot_data_base).to_csv("premium_results_base.csv", index=False)
pd.DataFrame(plot_data_infl).to_csv("premium_results_infl.csv", index=False)

# ==========================================
# 3. 导出与论文 Table 3 对比的干净数据
# ==========================================
# 补全论文 Table 3 的数据（加上 All）
paper_data = {
    "base": {
        "All": [139098, 15950, 3155, 158203],
        "Current": [145041, 13900, 2843, 161784],
        "Minimal": [139827, 13723, 2777, 156326]
    },
    "infl": {
        "All": [177238, 35649, 7630, 220517],
        "Current": [187102, 35258, 7791, 230151],
        "Minimal": [178426, 33122, 7220, 218768]
    }
}

plot_rows = []
for scenario in ["False", "True"]:
    scen_key = "base" if scenario == "False" else "infl"
    for pool in ["All", "Current", "Minimal"]:  # 修改这里：加入了 All
        res = results_dict[f"{pool}_{scenario}"]

        # 写入论文数据
        plot_rows.append({
            "Scenario": scen_key,
            "Pool": pool,
            "Source": "Paper",
            "Annuity": paper_data[scen_key][pool][0],
            "2+ADL": paper_data[scen_key][pool][1],
            "4+ADL": paper_data[scen_key][pool][2],
            "Combined": paper_data[scen_key][pool][3]
        })

        # 写入你的模拟数据
        plot_rows.append({
            "Scenario": scen_key,
            "Pool": pool,
            "Source": "Simulation",
            "Annuity": res["annuity"],
            "2+ADL": res["adl2"],
            "4+ADL": res["adl4"],
            "Combined": res["combined"]
        })

df_plot = pd.DataFrame(plot_rows)
df_plot.to_csv("plot_data.csv", index=False)

