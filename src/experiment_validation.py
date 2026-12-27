"""Run and save the customer-level free-delivery experiment validation."""
import json
from pathlib import Path
import pandas as pd
from src.experiments import analyse_experiment

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

def main():
    assignments = pd.read_csv(DATA / "experiment_clean.csv")
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    result = analyse_experiment(assignments, orders)
    users = result.pop("users")
    REPORTS.mkdir(exist_ok=True)
    users.to_csv(REPORTS / "experiment_user_level.csv", index=False)
    (REPORTS / "experiment_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print("EXPERIMENT VALIDATION")
    for key, value in result.items(): print(f"{key}: {value}")
    print("\nSaved reports/experiment_validation.json and reports/experiment_user_level.csv")

if __name__ == "__main__":
    main()
