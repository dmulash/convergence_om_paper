"""
Convergence assessment via Standard Error of the Mean (SEM) vs. number of
stochastic runs, following the Central Limit Theorem-based approach
(SEM_n = s_n / sqrt(n)) rather than the deviation-from-final-mean metric.

KPIs assessed:
  1. Time_Availability
  2. O&M cost = OM_Tech + OM_Crane + OM_Tug + OM_CTV + OM_CLV + OM_DSV + OM_AHV

Input:  wombat_base.xlsx, sheet "Project" (one row per stochastic seed/run)
Output: convergence_sem.png
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# 1. Load data
# ---------------------------------------------------------------------------
INPUT_CSV = "wombat_base.csv"

df = pd.read_csv(INPUT_CSV)

# Order runs by seed (assumes seed order == run order; adjust if a different
# run-order column should be used instead)
df = df.sort_values("seed").reset_index(drop=True)

om_cols = ["OM_Tech", "OM_Crane", "OM_Tug", "OM_CTV", "OM_CLV", "OM_DSV", "OM_AHV"]
df["OM_Cost_Sum"] = df[om_cols].sum(axis=1)

kpis = {
    "Time_Availability": "Time-based availability",
    "OM_Cost_Sum": "O&M cost (Tech+Crane+Tug+CTV+CLV+DSV+AHV)",
}

n_runs = len(df)


# ---------------------------------------------------------------------------
# 2. Compute cumulative SEM_n = s_n / sqrt(n) for n = 2 ... N
#    (relative SEM expressed as % of the cumulative mean, for comparability
#    with a %-deviation-style plot)
# ---------------------------------------------------------------------------
def cumulative_sem(values):
    """Return arrays (n_list, sem_abs, sem_rel_pct) for n = 2..len(values)."""
    n_list, sem_abs, sem_rel = [], [], []
    for n in range(2, len(values) + 1):
        sample = values[:n]
        mean_n = np.mean(sample)
        std_n = np.std(sample, ddof=1)  # sample std, ddof=1
        sem_n = std_n / np.sqrt(n)
        n_list.append(n)
        sem_abs.append(sem_n)
        sem_rel.append(100.0 * sem_n / mean_n if mean_n != 0 else np.nan)
    return np.array(n_list), np.array(sem_abs), np.array(sem_rel)


results = {}
for col in kpis:
    n_list, sem_abs, sem_rel = cumulative_sem(df[col].values)
    results[col] = {"n": n_list, "sem_abs": sem_abs, "sem_rel": sem_rel}


# ---------------------------------------------------------------------------
# 3. Plot: relative SEM (%) vs. number of runs, one panel per KPI
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharex=True)

for ax, (col, label) in zip(axes, kpis.items()):
    r = results[col]
    ax.plot(r["n"], r["sem_rel"], marker="o", linewidth=1.8, markersize=5)
    ax.set_title(label)
    ax.set_xlabel("Number of stochastic runs (n)")
    ax.set_ylabel("Relative SEM (%)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.set_xticks(range(2, n_runs + 1, 2))

fig.suptitle("Convergence assessment: relative standard error of the mean vs. n", y=1.02)
fig.tight_layout()

out_path = "convergence_sem.png"
fig.savefig(out_path, dpi=200, bbox_inches="tight")
print(f"Saved figure to {out_path}")

# ---------------------------------------------------------------------------
# 4. Print a small summary table (useful for citing exact numbers in text)
# ---------------------------------------------------------------------------
for col, label in kpis.items():
    r = results[col]
    print(f"\n{label}")
    print(f"{'n':>3} | {'SEM (abs)':>12} | {'SEM (rel %)':>12}")
    for n, a, rel in zip(r["n"], r["sem_abs"], r["sem_rel"]):
        print(f"{n:>3} | {a:12.4f} | {rel:12.3f}")