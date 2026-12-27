import json
from pathlib import Path

import numpy as np
import pandas as pd

from config import RAW_DIR, PROCESSED_DIR, REPORTS_DIR

LAUNCH = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")


def load_data():
    def read(name):
        return pd.read_csv(PROCESSED_DIR / name)

    orders = read("delivered_orders.csv")
    refunds = read("refunds.csv")
    stores = read("stores_clean.csv")
    rider_costs = read("rider_costs_clean.csv")
    experiment = read("experiment_clean.csv")

    for df in [orders, refunds]:
        df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True).dt.tz_convert("Asia/Kolkata")
        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

    orders["order_date"] = orders["created_at"].dt.date
    orders["order_hour"] = orders["created_at"].dt.hour
    orders["is_night"] = orders["order_hour"].between(0, 3)
    orders["is_launch_period"] = orders["created_at"] >= LAUNCH

    return orders, refunds, stores, rider_costs, experiment


def run():
    REPORTS_DIR.mkdir(exist_ok=True)

    orders, refunds, stores, rider_costs, experiment = load_data()
    cost_sheet = json.loads((RAW_DIR / "cost_sheet.json").read_text())
    margin = float(cost_sheet["gross_margin_on_goods"])
    packaging_per_order = float(cost_sheet["packaging_cost_per_order"])
    store_cost_per_night = float(cost_sheet["night_store_cost_per_store_per_night_inr"])

    # Competition analysis population: delivered, non-test orders since launch.
    since = orders[orders["is_launch_period"]].copy()
    if since.empty:
        raise ValueError("No delivered orders found since launch.")

    # Attach each refund to its original delivered order.
    order_lookup = orders[
        ["order_id", "city", "created_at", "order_hour", "is_night", "is_launch_period"]
    ].rename(columns={
        "city": "original_city",
        "created_at": "original_created_at",
        "order_hour": "original_order_hour",
        "is_night": "original_is_night",
        "is_launch_period": "original_is_launch_period",
    })

    refund_data = refunds.merge(
        order_lookup,
        left_on="original_order_id",
        right_on="order_id",
        how="left",
        validate="many_to_one"
    )
    refund_data = refund_data[
        refund_data["original_is_launch_period"] == True
    ].copy()

    # Net GMV by city: delivered GMV plus negative refund GMV.
    city_gmv = since.groupby("city")["gmv"].sum().rename("delivered_gmv")
    city_refunds = refund_data.groupby("original_city")["gmv"].sum().rename("refund_gmv")
    city_net = pd.concat([city_gmv, city_refunds], axis=1).fillna(0)
    city_net["net_gmv"] = city_net["delivered_gmv"] + city_net["refund_gmv"]
    city_net = city_net.sort_values("net_gmv", ascending=False)

    # Night/day order metrics.
    # Calculate order-level economics BEFORE splitting into night/day copies.
    rider_lookup = rider_costs.set_index("hour")["rider_cost_per_order"]
    since["rider_cost"] = since["order_hour"].map(rider_lookup)
    if since["rider_cost"].isna().any():
        raise ValueError("Missing rider cost for one or more order hours.")

    since["net_revenue"] = (
        margin * (since["gmv"] - since["discount"]) + since["delivery_fee"]
    )

    night = since[since["is_night"]].copy()
    day = since[~since["is_night"]].copy()
    total_orders = len(since)

    # On-time delivery.
    since["on_time"] = since["delivered_minutes"] <= since["promised_minutes"]
    on_time = since.groupby("is_night")["on_time"].mean() * 100

    # Refunds attributed to the original order's city and day/night segment.
    refund_by_segment = refund_data.groupby("original_is_night")["gmv"].sum()

    # Refund revenue is attributed to the original delivered order.
    refund_data["refund_revenue"] = (
        margin * (refund_data["gmv"] - refund_data["discount"].fillna(0))
        + refund_data["delivery_fee"].fillna(0)
    )

    # Store-night cost includes every night-enabled store, even with zero orders.
    last_date = since["created_at"].max().normalize()
    number_of_nights = (last_date - LAUNCH).days + 1
    enabled_stores = stores[stores["night_enabled"] == True].copy()
    total_store_night_cost = (
        len(enabled_stores) * number_of_nights * store_cost_per_night
    )

    # Global contribution by segment.
    refund_revenue_by_segment = refund_data.groupby("original_is_night")["refund_revenue"].sum()

    def contribution(frame, is_night):
        count = len(frame)
        revenue = frame["net_revenue"].sum()
        refund_revenue = refund_revenue_by_segment.get(is_night, 0.0)
        rider = frame["rider_cost"].sum()
        packaging = count * packaging_per_order
        store_cost = total_store_night_cost if is_night else 0.0
        total = revenue + refund_revenue - rider - packaging - store_cost
        return {
            "orders": count,
            "net_revenue": revenue + refund_revenue,
            "rider_cost": rider,
            "packaging_cost": packaging,
            "night_store_cost": store_cost,
            "total_contribution": total,
            "contribution_per_order": total / count if count else np.nan,
        }

    night_contribution = contribution(night, True)
    day_contribution = contribution(day, False)

    # City-level night contribution, including each city's enabled-store costs.
    city_night = night.groupby("city").agg(
        orders=("order_id", "count"),
        revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
    )
    city_refund_revenue = (
        refund_data[refund_data["original_is_night"]]
        .groupby("original_city")["refund_revenue"].sum()
    )
    city_night["refund_revenue"] = city_refund_revenue
    city_night["refund_revenue"] = city_night["refund_revenue"].fillna(0)

    city_store_counts = (
        enabled_stores.groupby("city")["store_id"].nunique()
    )
    city_night["enabled_stores"] = city_store_counts
    city_night["enabled_stores"] = city_night["enabled_stores"].fillna(0)
    city_night["store_cost"] = (
        city_night["enabled_stores"] * number_of_nights * store_cost_per_night
    )
    city_night["packaging_cost"] = city_night["orders"] * packaging_per_order
    city_night["contribution"] = (
        city_night["revenue"] + city_night["refund_revenue"]
        - city_night["rider_cost"] - city_night["packaging_cost"]
        - city_night["store_cost"]
    )
    city_night["contribution_per_order"] = (
        city_night["contribution"] / city_night["orders"]
    )
    worst_city = city_night["contribution_per_order"].idxmin()

    # Night repeat rate.
    customer_night_orders = night.groupby("customer_id")["order_id"].count()
    repeat_rate = (
        (customer_night_orders >= 2).sum() / len(customer_night_orders) * 100
        if len(customer_night_orders) else np.nan
    )

    # Refund rate by original order's night/day segment.
    delivered_gmv = since.groupby("is_night")["gmv"].sum()
    refunded_gmv = refund_data.groupby("original_is_night")["gmv"].sum().abs()
    night_refund_rate = (
        refunded_gmv.get(True, 0) / delivered_gmv.get(True, 0) * 100
    )
    day_refund_rate = (
        refunded_gmv.get(False, 0) / delivered_gmv.get(False, 0) * 100
    )

    # Experiment: night orders per assigned user.
    experiment_orders = night.merge(
        experiment[["customer_id", "experiment_group"]],
        on="customer_id",
        how="inner"
    )
    assigned_users = experiment.groupby("experiment_group")["customer_id"].nunique()
    group_orders = experiment_orders.groupby("experiment_group")["order_id"].count()

    free_users = int(assigned_users.get("free_delivery", 0))
    control_users = int(assigned_users.get("control", 0))
    free_rate = group_orders.get("free_delivery", 0) / free_users if free_users else np.nan
    control_rate = group_orders.get("control", 0) / control_users if control_users else np.nan
    lift = ((free_rate / control_rate) - 1) * 100 if control_rate else np.nan

    # Raw UTC timestamp rows: explicit UTC suffix or +00:00 offset.
    raw_orders = pd.read_csv(RAW_DIR / "orders.csv", usecols=["created_at"])
    utc_mask = raw_orders["created_at"].astype(str).str.contains(
        r"(?:Z|\+00:00)$", case=False, regex=True, na=False
    )
    utc_rows = int(utc_mask.sum())

    # Cleaning report provides the authoritative duplicate-removal count.
    cleaning_report = json.loads(
        (PROCESSED_DIR / "cleaning_report.json").read_text()
    )

    # Store answer values and calculation descriptions together.
    answers = [
        ("1. Delivered orders after cleaning (all 16 weeks)",
         int(len(orders)), "COUNT(*) FROM delivered_orders"),
        ("2. Net GMV by city since launch (ranked)",
         city_net["net_gmv"].round(2).to_dict(),
         "SUM(delivered.gmv) + SUM(linked_refunds.gmv), GROUP BY city"),
        ("3. Night orders share since launch (%)",
         round(len(night) / total_orders * 100, 2),
         "COUNT(night orders) / COUNT(all delivered orders) * 100"),
        ("4. Average GMV: night vs day since launch",
         {"night": round(night["gmv"].mean(), 2),
          "day": round(day["gmv"].mean(), 2)},
         "AVG(gmv), GROUP BY night/day"),
        ("5. On-time delivery (%)",
         {"night": round(on_time.get(True, np.nan), 2),
          "day": round(on_time.get(False, np.nan), 2)},
         "AVG(delivered_minutes <= promised_minutes) * 100"),
        ("6. Contribution margin per order",
         {"night": round(night_contribution["contribution_per_order"], 2),
          "day": round(day_contribution["contribution_per_order"], 2),
          "night_cost_total": round(total_store_night_cost, 2),
          "nights_included": int(number_of_nights)},
         "Net revenue + refund revenue - rider - packaging - all night-enabled store-night costs; divide by delivered orders"),
        ("7. City with most negative night contribution per order",
         {"city": worst_city,
          "contribution_per_order": round(city_night.loc[worst_city, "contribution_per_order"], 2)},
         "City night contribution / city night delivered orders"),
        ("8. Night repeat rate (%)",
         round(repeat_rate, 2),
         "Customers with 2+ night orders / customers with 1+ night order * 100"),
        ("9. Refund GMV rate: night vs day (%)",
         {"night": round(night_refund_rate, 2),
          "day": round(day_refund_rate, 2)},
         "ABS(linked refund GMV) / delivered GMV * 100, by original order segment; this is a value-based rate, not refunded-order incidence"),
        ("10. Duplicate order rows removed",
         int(cleaning_report["duplicate_rows_removed"]),
         "Raw rows - cleaned unique order rows after duplicate resolution"),
        ("11. Raw rows with UTC timestamps",
         utc_rows,
         "COUNT(*) WHERE created_at ends with Z or +00:00"),
        ("12. Experiment night orders per assigned user and lift",
         {"free_delivery_orders": int(group_orders.get("free_delivery", 0)),
          "free_delivery_users": free_users,
          "free_delivery_per_user": round(free_rate, 5),
          "control_orders": int(group_orders.get("control", 0)),
          "control_users": control_users,
          "control_per_user": round(control_rate, 5),
          "lift_percent": round(lift, 2)},
         "Night delivered orders per assigned customer; lift = (treatment rate / control rate - 1) * 100"),
    ]

    # Save detailed supporting tables.
    city_net.to_csv(REPORTS_DIR / "city_net_gmv.csv")
    city_night.to_csv(REPORTS_DIR / "city_night_contribution.csv")
    pd.DataFrame([
        {"segment": "night", **night_contribution},
        {"segment": "day", **day_contribution},
    ]).to_csv(REPORTS_DIR / "contribution_detail.csv", index=False)

    lines = [
        "# Zippto Night Owl — 12 Business Answers",
        "",
        f"Analysis window: {LAUNCH.date()} to {last_date.date()} (IST)",
        f"Delivered orders since launch: {total_orders:,}",
        "",
        "| # | Business question | Answer | Calculation query / logic |",
        "|---|---|---|---|",
    ]
    for i, (question, answer, query) in enumerate(answers, 1):
        answer_text = json.dumps(answer, ensure_ascii=False)
        query_text = query.replace("|", "\\|")
        lines.append(f"| {i} | {question} | {answer_text} | {query_text} |")

    (REPORTS_DIR / "answer_table.md").write_text("\n".join(lines) + "\n")
    (REPORTS_DIR / "answers.json").write_text(
        json.dumps(
            {str(i): {"question": q, "answer": a, "query": sql}
             for i, (q, a, sql) in enumerate(answers, 1)},
            indent=2, ensure_ascii=False, default=str
        )
    )

    print("\n" + "=" * 72)
    print("ZIPTTO NIGHT OWL — 12 BUSINESS ANSWERS")
    print("=" * 72)
    for i, (question, answer, query) in enumerate(answers, 1):
        print(f"\n{question}\nANSWER: {json.dumps(answer, ensure_ascii=False)}")
    print("\nSaved:")
    print("- reports/answer_table.md")
    print("- reports/answers.json")
    print("- reports/city_net_gmv.csv")
    print("- reports/city_night_contribution.csv")
    print("- reports/contribution_detail.csv")


if __name__ == "__main__":
    run()
