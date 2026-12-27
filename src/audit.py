
import json
import pandas as pd
from config import (ORDERS_FILE, CUSTOMERS_FILE, STORES_FILE, RIDERS_FILE,
                    EXPERIMENT_FILE, RIDER_COST_FILE, COST_SHEET_FILE)

def run_audit():
    paths = [ORDERS_FILE, CUSTOMERS_FILE, STORES_FILE, RIDERS_FILE,
             EXPERIMENT_FILE, RIDER_COST_FILE, COST_SHEET_FILE]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing data files:\n" + "\n".join(missing))
    orders = pd.read_csv(ORDERS_FILE)
    print("\n=== ZIPTTO NIGHT OWL: RAW AUDIT ===")
    print(f"Orders: {len(orders):,} rows / {len(orders.columns)} columns")
    print("\nColumns:", ", ".join(orders.columns))
    for col in ["source_system", "status", "is_test", "city"]:
        print(f"\n{col}:")
        print(orders[col].value_counts(dropna=False).head(30).to_string())
    dup = orders["order_id"].duplicated(keep=False)
    print("\nDuplicate diagnostics")
    print("Exact duplicate rows:", f"{orders.duplicated().sum():,}")
    print("Rows with repeated order_id:", f"{dup.sum():,}")
    print("Distinct repeated order_ids:", f"{orders.loc[dup, 'order_id'].nunique():,}")
    for name, path in [("customers", CUSTOMERS_FILE), ("stores", STORES_FILE),
                       ("riders", RIDERS_FILE), ("experiment", EXPERIMENT_FILE),
                       ("rider_costs", RIDER_COST_FILE)]:
        frame = pd.read_csv(path)
        print(f"\n{name}: {len(frame):,} rows | {list(frame.columns)}")
    print("\nCost sheet:", json.dumps(json.loads(COST_SHEET_FILE.read_text()), indent=2))
    print("\nTimestamp samples by source:")
    for source, frame in orders.groupby("source_system"):
        print(f"\n{source}:")
        print(frame["created_at"].head(4).to_string(index=False))
    print("\nAudit complete. No source data was modified.")

if __name__ == "__main__":
    run_audit()
