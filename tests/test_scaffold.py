import numpy as np
import pandas as pd
from components.theme import COLORS
from src.experiments import analyse_experiment

def test_brand_palette():
    assert {"paper", "ink", "vermilion", "sage", "brass"} <= set(COLORS)

def test_experiment_uses_assigned_users_and_detects_lift():
    assignments = pd.DataFrame({"customer_id": ["a", "b", "c", "d"], "experiment_group": ["free_delivery", "free_delivery", "control", "control"]})
    orders = pd.DataFrame({"customer_id": ["a", "a", "a", "b", "c", "d", "d"], "created_at": ["2026-09-28T00:10:00+05:30", "2026-09-29T01:10:00+05:30", "2026-09-30T01:10:00+05:30", "2026-09-28T02:10:00+05:30", "2026-09-28T02:10:00+05:30", "2026-09-28T03:10:00+05:30", "2026-09-29T03:20:00+05:30"]})
    result = analyse_experiment(assignments, orders, bootstrap_iterations=100)
    assert result["treatment_users"] == 2
    assert result["control_users"] == 2
    assert result["treatment_night_orders"] == 4
    assert result["control_night_orders"] == 3
    assert result["relative_lift_percent"] > 0
