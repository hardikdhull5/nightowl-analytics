"""Transparent four-week night operating scenarios; sensitivity, not prediction."""
import pandas as pd


def build_scenarios(daily_orders, variable_contribution_per_order, enabled_store_count,
                    store_cost_per_store_night, horizon_days=28,
                    growth_rates=(-0.10, 0.0, 0.10, 0.20)):
    if daily_orders.empty:
        raise ValueError("daily_orders must contain at least one observation.")
    if horizon_days <= 0 or enabled_store_count < 0:
        raise ValueError("horizon_days must be positive and store count non-negative.")
    recent = daily_orders.tail(min(28, len(daily_orders)))
    baseline = float(recent.mean())
    volatility = float(recent.std(ddof=1)) if len(recent) > 1 else 0.0
    fixed_cost = float(enabled_store_count * horizon_days * store_cost_per_store_night)
    rows = []
    for rate in growth_rates:
        daily = max(0.0, baseline * (1.0 + float(rate)))
        orders = daily * horizon_days
        variable = orders * float(variable_contribution_per_order)
        rows.append({"Scenario": f"{rate:+.0%} demand", "Demand change": float(rate),
                     "Orders per day": daily, "Projected orders": round(orders),
                     "Variable contribution (INR)": variable,
                     "Fixed store-night cost (INR)": fixed_cost,
                     "Total contribution (INR)": variable - fixed_cost,
                     "Break-even orders per day": fixed_cost / (horizon_days * variable_contribution_per_order)
                     if variable_contribution_per_order > 0 else None})
    return pd.DataFrame(rows), baseline, volatility
