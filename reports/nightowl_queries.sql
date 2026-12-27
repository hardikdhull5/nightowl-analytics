-- ZIPTTO NIGHT OWL — REPRODUCIBLE BUSINESS QUERIES
-- Run with: python -m src.run_sql

CREATE OR REPLACE VIEW orders AS
SELECT *,
       CAST(created_at AS TIMESTAMPTZ) AS order_ts,
       EXTRACT(HOUR FROM CAST(created_at AS TIMESTAMPTZ) AT TIME ZONE 'Asia/Kolkata') AS order_hour
FROM read_csv_auto('data/processed/delivered_orders.csv', header=true);

CREATE OR REPLACE VIEW refunds AS
SELECT *
FROM read_csv_auto('data/processed/refunds.csv', header=true);

CREATE OR REPLACE VIEW stores AS
SELECT *
FROM read_csv_auto('data/processed/stores_clean.csv', header=true);

CREATE OR REPLACE VIEW rider_costs AS
SELECT *
FROM read_csv_auto('data/processed/rider_costs_clean.csv', header=true);

CREATE OR REPLACE VIEW experiment AS
SELECT *
FROM read_csv_auto('data/processed/experiment_clean.csv', header=true);

CREATE OR REPLACE VIEW launch_orders AS
SELECT *,
       order_hour BETWEEN 0 AND 3 AS is_night
FROM orders
WHERE order_ts >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30';

CREATE OR REPLACE VIEW linked_refunds AS
SELECT r.*, o.city AS original_city,
       o.is_night AS original_is_night,
       o.order_ts AS original_order_ts
FROM refunds r
JOIN launch_orders o
  ON r.original_order_id = o.order_id;

-- Q1: Delivered orders after cleaning, all 16 weeks
SELECT COUNT(*) AS delivered_orders_all_weeks
FROM orders;

-- Q2: Net GMV by city since launch
WITH city_gmv AS (
    SELECT city, SUM(gmv) AS delivered_gmv
    FROM launch_orders
    GROUP BY city
),
city_refunds AS (
    SELECT original_city AS city, SUM(gmv) AS refund_gmv
    FROM linked_refunds
    GROUP BY original_city
)
SELECT g.city,
       g.delivered_gmv,
       COALESCE(r.refund_gmv, 0) AS refund_gmv,
       g.delivered_gmv + COALESCE(r.refund_gmv, 0) AS net_gmv
FROM city_gmv g
LEFT JOIN city_refunds r USING (city)
ORDER BY net_gmv DESC;

-- Q3: Night order share since launch
SELECT
    100.0 * COUNT(*) FILTER (WHERE is_night) / COUNT(*) AS night_order_share_pct
FROM launch_orders;

-- Q4: Average GMV, night vs day
SELECT
    CASE WHEN is_night THEN 'night' ELSE 'day' END AS segment,
    AVG(gmv) AS average_gmv,
    COUNT(*) AS order_count
FROM launch_orders
GROUP BY is_night
ORDER BY is_night DESC;

-- Q5: On-time delivery percentage, night vs day
SELECT
    CASE WHEN is_night THEN 'night' ELSE 'day' END AS segment,
    100.0 * AVG(
        CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END
    ) AS on_time_pct
FROM launch_orders
GROUP BY is_night
ORDER BY is_night DESC;

-- Q6: Contribution margin per order, night vs day
-- Store cost includes every night-enabled store for every calendar night
-- from launch through the final observed order date, including zero-order nights.
WITH bounds AS (
    SELECT DATE_DIFF(
        'day',
        DATE '2026-09-28',
        MAX(CAST(order_ts AT TIME ZONE 'Asia/Kolkata' AS DATE))
    ) + 1 AS night_count
    FROM launch_orders
),
store_cost AS (
    SELECT COUNT(*) * (SELECT night_count FROM bounds) * 2300.0 AS total_cost
    FROM stores
    WHERE night_enabled = TRUE
),
economics AS (
    SELECT
        o.is_night,
        COUNT(*) AS orders,
        SUM(0.22 * (o.gmv - o.discount) + o.delivery_fee) AS revenue,
        SUM(rc.rider_cost_per_order) AS rider_cost,
        COUNT(*) * 7.0 AS packaging_cost
    FROM launch_orders o
    JOIN rider_costs rc ON o.order_hour = rc.hour
    GROUP BY o.is_night
),
refund_economics AS (
    SELECT original_is_night,
           SUM(0.22 * (gmv - COALESCE(discount, 0))
               + COALESCE(delivery_fee, 0)) AS refund_revenue
    FROM linked_refunds
    GROUP BY original_is_night
)
SELECT
    CASE WHEN e.is_night THEN 'night' ELSE 'day' END AS segment,
    e.orders,
    (e.revenue + COALESCE(r.refund_revenue, 0)
      - e.rider_cost - e.packaging_cost
      - CASE WHEN e.is_night THEN sc.total_cost ELSE 0 END) AS total_contribution,
    (e.revenue + COALESCE(r.refund_revenue, 0)
      - e.rider_cost - e.packaging_cost
      - CASE WHEN e.is_night THEN sc.total_cost ELSE 0 END) / e.orders
      AS contribution_per_order
FROM economics e
CROSS JOIN store_cost sc
LEFT JOIN refund_economics r ON e.is_night = r.original_is_night
ORDER BY e.is_night DESC;

-- Q7: City with the most negative night contribution per order
WITH night_orders AS (
    SELECT o.city, COUNT(*) AS orders,
           SUM(0.22 * (o.gmv - o.discount) + o.delivery_fee) AS revenue,
           SUM(rc.rider_cost_per_order) AS rider_cost
    FROM launch_orders o
    JOIN rider_costs rc ON o.order_hour = rc.hour
    WHERE o.is_night
    GROUP BY o.city
),
night_refunds AS (
    SELECT original_city AS city,
           SUM(0.22 * (gmv - COALESCE(discount, 0))
               + COALESCE(delivery_fee, 0)) AS refund_revenue
    FROM linked_refunds
    WHERE original_is_night
    GROUP BY original_city
),
city_store_cost AS (
    SELECT city, COUNT(*) * 56 * 2300.0 AS store_cost
    FROM stores
    WHERE night_enabled = TRUE
    GROUP BY city
)
SELECT n.city, n.orders,
       (n.revenue + COALESCE(r.refund_revenue, 0)
        - n.rider_cost - n.orders * 7.0
        - COALESCE(s.store_cost, 0)) / n.orders AS contribution_per_order
FROM night_orders n
LEFT JOIN night_refunds r USING (city)
LEFT JOIN city_store_cost s USING (city)
ORDER BY contribution_per_order ASC;

-- Q8: Night repeat rate
WITH customer_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM launch_orders
    WHERE is_night
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS customers_with_night_order,
    COUNT(*) FILTER (WHERE night_orders >= 2) AS repeat_customers,
    100.0 * COUNT(*) FILTER (WHERE night_orders >= 2) / COUNT(*) AS repeat_rate_pct
FROM customer_orders;

-- Q9: Refund GMV rate, by original order segment
SELECT
    CASE WHEN o.is_night THEN 'night' ELSE 'day' END AS segment,
    SUM(o.gmv) AS delivered_gmv,
    ABS(COALESCE(SUM(r.gmv), 0)) AS refunded_gmv,
    100.0 * ABS(COALESCE(SUM(r.gmv), 0)) / SUM(o.gmv) AS refund_rate_pct
FROM launch_orders o
LEFT JOIN linked_refunds r ON o.order_id = r.original_order_id
GROUP BY o.is_night
ORDER BY o.is_night DESC;

-- Q10: Duplicate rows removed (cleaning report)
SELECT duplicate_rows_removed
FROM read_json_auto('data/processed/cleaning_report.json');

-- Q11: Raw rows with UTC-stamped timestamps
SELECT COUNT(*) AS utc_timestamp_rows
FROM read_csv('data/raw/orders.csv', header=true, all_varchar=true)
WHERE right(created_at, 1) = 'Z';

-- Q12: Night orders per assigned user and percentage lift
WITH group_users AS (
    SELECT experiment_group, COUNT(DISTINCT customer_id) AS assigned_users
    FROM experiment
    GROUP BY experiment_group
),
group_orders AS (
    SELECT e.experiment_group, COUNT(*) AS night_orders
    FROM launch_orders o
    JOIN experiment e USING (customer_id)
    WHERE o.is_night
    GROUP BY e.experiment_group
),
rates AS (
    SELECT u.experiment_group, u.assigned_users,
           COALESCE(o.night_orders, 0) AS night_orders,
           1.0 * COALESCE(o.night_orders, 0) / u.assigned_users AS orders_per_user
    FROM group_users u
    LEFT JOIN group_orders o USING (experiment_group)
)
SELECT *,
       100.0 * (
           (SELECT orders_per_user FROM rates WHERE experiment_group = 'free_delivery')
           / NULLIF((SELECT orders_per_user FROM rates WHERE experiment_group = 'control'), 0)
           - 1
       ) AS lift_pct
FROM rates
ORDER BY experiment_group;
