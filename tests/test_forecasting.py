import pandas as pd
import pytest
from src.forecasting import build_scenarios

def test_fixed_store_cost_is_separate_and_horizon_based():
    result, baseline, _ = build_scenarios(pd.Series([10]*28), 20, 2, 100, 28, (0,))
    row = result.iloc[0]
    assert baseline == 10
    assert row["Projected orders"] == 280
    assert row["Fixed store-night cost (INR)"] == 5600
    assert row["Total contribution (INR)"] == 0

def test_empty_series_rejected():
    with pytest.raises(ValueError):
        build_scenarios(pd.Series(dtype=float), 20, 1, 100)
