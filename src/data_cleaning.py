"""NIGHTOWL: validated, reproducible data-cleaning pipeline."""

from pathlib import Path
import json
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

CITY_ALIASES = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}

REQUIRED = [
    "order_id", "customer_id", "store_id", "rider_id",
    "city", "created_at", "source_system", "status",
    "gmv", "discount", "delivery_fee", "promo_code",
    "promised_minutes", "delivered_minutes", "is_test",
]


def normalize_city(value):
    if pd.isna(value):
        return "Unknown"
    key = str(value).strip().lower()
    return CITY_ALIASES.get(key, str(value).strip().title())


def normalize_timestamp(value, source):
    """App timestamps are IST; legacy_pos timestamps are UTC."""
    if pd.isna(value):
        return pd.NaT

    ts = pd.Timestamp(value)

    if source == "legacy_pos":
        if ts.tzinfo is None:
            ts = ts.tz_localize("UTC")
        return ts.tz_convert("Asia/Kolkata")

    if source == "app":
        if ts.tzinfo is None:
            return ts.tz_localize("Asia/Kolkata")
        return ts.tz_convert("Asia/Kolkata")

    raise ValueError("Unknown timestamp source: {}".format(source))


def parse_boolean(series):
    mapping = {
        "true": True, "1": True, "yes": True,
        "false": False, "0": False, "no": False,
    }
    result = series.map(
        lambda x: x if isinstance(x, bool)
        else mapping.get(str(x).strip().lower())
    )
    if result.isna().any():
        raise ValueError("Invalid or missing is_test values.")
    return result.astype(bool)


def validate_duplicates(df):
    """Only remove repeated IDs after validating business-field equality."""

    duplicate_mask = df.duplicated("order_id", keep=False)
    repeated = df.loc[duplicate_mask].copy()

    if repeated.empty:
        return df.copy(), 0, 0

    # Source system is intentionally excluded: one order may be
    # represented in both app and legacy POS.
    compare_cols = [
        c for c in df.columns
        if c not in ("source_system", "city_original",)
    ]

    conflicts = []

    for order_id, group in repeated.groupby("order_id", sort=False):
        if len(group[compare_cols].drop_duplicates()) > 1:
            conflicts.append(order_id)

    if conflicts:
        conflict_data = repeated[
            repeated["order_id"].isin(conflicts)
        ]
        conflict_data.to_csv(
            OUT / "duplicate_conflicts.csv", index=False
        )
        raise ValueError(
            "{} order IDs have conflicting business records. "
            "See data/processed/duplicate_conflicts.csv. "
            "No duplicate orders were removed.".format(len(conflicts))
        )

    # Prefer the app representation after timestamp normalisation.
    result = df.copy()
    result["_source_priority"] = (
        result["source_system"].str.lower().ne("app").astype(int)
    )
    result = result.sort_values(
        ["order_id", "_source_priority"],
        kind="stable"
    )
    result = result.drop_duplicates("order_id", keep="first")
    result = result.drop(columns="_source_priority")

    return result, len(repeated), len(conflicts)


def load_dimension(filename, required_columns):
    path = RAW / filename
    data = pd.read_csv(path)

    missing = set(required_columns) - set(data.columns)
    if missing:
        raise ValueError(
            "{} is missing columns: {}".format(filename, sorted(missing))
        )

    if "city" in data.columns:
        data["city"] = data["city"].map(normalize_city)

    return data


def clean_dataset():
    print("\n" + "=" * 55)
    print("NIGHTOWL | DATA CLEANING PIPELINE")
    print("=" * 55)

    # 1. Load raw orders.
    orders = pd.read_csv(RAW / "orders.csv")

    missing = set(REQUIRED) - set(orders.columns)
    if missing:
        raise ValueError("Missing order columns: {}".format(sorted(missing)))

    raw_count = len(orders)
    exact_duplicates = int(orders.duplicated().sum())

    # 2. Normalise text fields.
    for col in [
        "order_id", "customer_id", "store_id", "rider_id",
        "city", "source_system", "status"
    ]:
        orders[col] = orders[col].astype("string").str.strip()

    orders["source_system"] = orders["source_system"].str.lower()
    orders["status"] = orders["status"].str.upper()
    orders["city_original"] = orders["city"]
    orders["city"] = orders["city"].map(normalize_city)

    # 3. Validate timestamps and convert to IST.
    if not orders["source_system"].isin(["app", "legacy_pos"]).all():
        raise ValueError("Unexpected source_system value found.")

    orders["created_at"] = pd.to_datetime(
        [
            normalize_timestamp(value, source)
            for value, source in zip(
                orders["created_at"], orders["source_system"]
            )
        ],
        errors="coerce",
        utc=True,
    ).tz_convert("Asia/Kolkata")

    if orders["created_at"].isna().any():
        raise ValueError("Invalid order timestamps detected.")

    # 4. Validate numeric fields.
    numeric_cols = [
        "gmv", "discount", "delivery_fee",
        "promised_minutes", "delivered_minutes"
    ]

    for col in numeric_cols:
        orders[col] = pd.to_numeric(orders[col], errors="coerce")

    if orders[["gmv", "discount", "delivery_fee"]].isna().any().any():
        raise ValueError("Missing or invalid financial values detected.")

    orders["is_test"] = parse_boolean(orders["is_test"])

    # 5. Validate and remove duplicate order IDs.
    orders, repeated_rows, conflicts = validate_duplicates(orders)

    # 6. Add analytical time dimensions.
    orders["order_date"] = orders["created_at"].dt.date.astype(str)
    orders["order_hour"] = orders["created_at"].dt.hour
    orders["is_night"] = orders["order_hour"].between(0, 3)
    orders["is_launch_period"] = (
        orders["created_at"]
        >= pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
    )
    orders["original_order_id"] = orders["order_id"].str.replace(
        r"-R$", "", regex=True
    )

    # 7. Separate business populations.
    delivered = orders[
        (orders["status"] == "DELIVERED") &
        (~orders["is_test"])
    ].copy()

    refunds = orders[
        orders["status"] == "REFUNDED"
    ].copy()

    cancelled = orders[
        orders["status"] == "CANCELLED"
    ].copy()

    test_orders = orders[orders["is_test"]].copy()

    # Refunds should be negative transactions.
    if (refunds["gmv"] > 0).any():
        raise ValueError("Positive GMV found in refund records.")

    # 8. Load and normalise dimension tables.
    customers = load_dimension(
        "customers.csv", ["customer_id", "city", "signup_date"]
    )
    stores = load_dimension(
        "stores.csv", ["store_id", "city", "night_enabled"]
    )
    riders = load_dimension(
        "riders.csv", ["rider_id", "city"]
    )
    experiment = load_dimension(
        "experiment_assignment.csv",
        ["customer_id", "experiment_group", "assigned_at"]
    )
    rider_costs = load_dimension(
        "cost_rider_by_hour.csv", ["hour", "rider_cost_per_order"]
    )

    # 9. Check referential integrity.
    reference_checks = {
        "unknown_customers": int(
            (~delivered["customer_id"].isin(customers["customer_id"])).sum()
        ),
        "unknown_stores": int(
            (~delivered["store_id"].isin(stores["store_id"])).sum()
        ),
        "unknown_riders": int(
            (~delivered["rider_id"].isin(riders["rider_id"])).sum()
        ),
    }

    # 10. Save all cleaned datasets.
    datasets = {
        "orders_clean.csv": orders,
        "delivered_orders.csv": delivered,
        "refunds.csv": refunds,
        "cancelled_orders.csv": cancelled,
        "test_orders.csv": test_orders,
        "customers_clean.csv": customers,
        "stores_clean.csv": stores,
        "riders_clean.csv": riders,
        "experiment_clean.csv": experiment,
        "rider_costs_clean.csv": rider_costs,
    }

    for filename, data in datasets.items():
        data.to_csv(OUT / filename, index=False)
        print("Saved:", filename, "|", len(data), "rows")

    # 11. Generate audit report.
    report = {
        "raw_order_rows": raw_count,
        "exact_duplicate_rows": exact_duplicates,
        "repeated_order_rows": repeated_rows,
        "duplicate_rows_removed": raw_count - len(orders),
        "clean_order_rows": len(orders),
        "delivered_non_test_orders": len(delivered),
        "refund_transactions": len(refunds),
        "cancelled_orders": len(cancelled),
        "test_orders": len(test_orders),
        "city_distribution": {
            str(k): int(v)
            for k, v in delivered["city"].value_counts().items()
        },
        "reference_checks": reference_checks,
        "duplicate_conflicts": conflicts,
        "timestamp_timezone": "Asia/Kolkata",
        "raw_files_modified": False,
    }

    with open(OUT / "cleaning_report.json", "w") as f:
        json.dump(report, f, indent=2)

    print("\n" + "=" * 55)
    print("CLEANING SUMMARY")
    print("=" * 55)
    print(json.dumps(report, indent=2))
    print("\nCleaning pipeline completed successfully.")


if __name__ == "__main__":
    clean_dataset()
