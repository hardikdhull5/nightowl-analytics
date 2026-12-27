"""Customer-level intention-to-treat analysis for the free-delivery experiment."""
import numpy as np
import pandas as pd
from scipy import stats

def analyse_experiment(assignments, delivered_orders, launch_date="2026-09-28", bootstrap_iterations=5000, seed=42):
    a = assignments[["customer_id", "experiment_group"]].copy()
    if a.customer_id.duplicated().any():
        raise ValueError("Experiment assignment must contain exactly one row per customer.")
    groups = set(a.experiment_group.dropna().unique())
    if not {"control", "free_delivery"}.issubset(groups):
        raise ValueError("Expected control and free_delivery experiment groups.")
    o = delivered_orders.copy()
    o["created_at"] = pd.to_datetime(o["created_at"], errors="coerce", utc=True).dt.tz_convert("Asia/Kolkata")
    launch = pd.Timestamp(launch_date, tz="Asia/Kolkata")
    o = o[(o.created_at >= launch) & o.created_at.dt.hour.between(0, 3)]
    counts = o.groupby("customer_id").size().rename("night_orders")
    users = a.merge(counts, on="customer_id", how="left", validate="one_to_one")
    users["night_orders"] = users.night_orders.fillna(0).astype(int)
    treatment = users.loc[users.experiment_group.eq("free_delivery"), "night_orders"].to_numpy(dtype=float)
    control = users.loc[users.experiment_group.eq("control"), "night_orders"].to_numpy(dtype=float)
    if not len(treatment) or not len(control):
        raise ValueError("Both experiment arms must contain assigned customers.")
    tm, cm = treatment.mean(), control.mean()
    diff = tm - cm
    test = stats.ttest_ind(treatment, control, equal_var=False)
    v1, v0 = treatment.var(ddof=1), control.var(ddof=1)
    se = np.sqrt(v1 / len(treatment) + v0 / len(control))
    df = (v1 / len(treatment) + v0 / len(control))**2 / ((v1 / len(treatment))**2/(len(treatment)-1) + (v0 / len(control))**2/(len(control)-1))
    crit = stats.t.ppf(0.975, df)
    rng = np.random.default_rng(seed)
    # Vectorised in bounded batches: avoids thousands of Python-level sampling loops
    # without allocating a massive iterations × customers matrix.
    boot = np.empty(bootstrap_iterations, dtype=float)
    batch_size = min(100, bootstrap_iterations)
    offset = 0
    while offset < bootstrap_iterations:
        batch = min(batch_size, bootstrap_iterations - offset)
        treatment_draws = rng.choice(treatment, size=(batch, len(treatment)), replace=True)
        control_draws = rng.choice(control, size=(batch, len(control)), replace=True)
        treatment_means = treatment_draws.mean(axis=1)
        control_means = control_draws.mean(axis=1)
        boot[offset:offset + batch] = np.where(
            control_means != 0, (treatment_means / control_means - 1) * 100, np.nan
        )
        offset += batch
    lo, hi = np.nanpercentile(boot, [2.5, 97.5])
    return {
        "randomisation_unit": "customer", "analysis_unit": "assigned customer",
        "treatment_users": int(len(treatment)), "control_users": int(len(control)),
        "treatment_night_orders": int(treatment.sum()), "control_night_orders": int(control.sum()),
        "treatment_mean": float(tm), "control_mean": float(cm),
        "absolute_difference": float(diff), "relative_lift_percent": float((tm / cm - 1) * 100),
        "welch_t_statistic": float(test.statistic), "welch_degrees_freedom": float(df),
        "welch_p_value": float(test.pvalue),
        "difference_ci_low": float(diff - crit * se), "difference_ci_high": float(diff + crit * se),
        "bootstrap_lift_ci_low": float(lo), "bootstrap_lift_ci_high": float(hi),
        "bootstrap_iterations": int(bootstrap_iterations), "seed": int(seed),
        "interpretation": "Statistically significant positive behavioural effect" if test.pvalue < 0.05 and diff > 0 else "No statistically significant positive behavioural effect",
        "users": users,
    }
