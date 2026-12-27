# Zippto Night Owl — 12 Business Answers

Analysis window: 2026-09-28 to 2026-11-22 (IST)
Delivered orders since launch: 173,726

| # | Business question | Answer | Calculation query / logic |
|---|---|---|---|
| 1 | 1. Delivered orders after cleaning (all 16 weeks) | 316981 | COUNT(*) FROM delivered_orders |
| 2 | 2. Net GMV by city since launch (ranked) | {"Bengaluru": 32123771.74, "Mumbai": 29164027.49, "Gurugram": 17017372.66, "Hyderabad": 16815852.52} | SUM(delivered.gmv) + SUM(linked_refunds.gmv), GROUP BY city |
| 3 | 3. Night orders share since launch (%) | 16.89 | COUNT(night orders) / COUNT(all delivered orders) * 100 |
| 4 | 4. Average GMV: night vs day since launch | {"night": 475.08, "day": 575.3} | AVG(gmv), GROUP BY night/day |
| 5 | 5. On-time delivery (%) | {"night": 80.31, "day": 66.58} | AVG(delivered_minutes <= promised_minutes) * 100 |
| 6 | 6. Contribution margin per order | {"night": -24.36, "day": 94.88, "night_cost_total": 2060800.0, "nights_included": 56} | Net revenue + refund revenue - rider - packaging - all night-enabled store-night costs; divide by delivered orders |
| 7 | 7. City with most negative night contribution per order | {"city": "Hyderabad", "contribution_per_order": -54.67} | City night contribution / city night delivered orders |
| 8 | 8. Night repeat rate (%) | 85.72 | Customers with 2+ night orders / customers with 1+ night order * 100 |
| 9 | 9. Refund GMV rate: night vs day (%) | {"night": 2.72, "day": 1.81} | ABS(linked refund GMV) / delivered GMV * 100, by original order segment; this is a value-based rate, not refunded-order incidence |
| 10 | 10. Duplicate order rows removed | 3702 | Raw rows - cleaned unique order rows after duplicate resolution |
| 11 | 11. Raw rows with UTC timestamps | 102224 | COUNT(*) WHERE created_at ends with Z or +00:00 |
| 12 | 12. Experiment night orders per assigned user and lift | {"free_delivery_orders": 15754, "free_delivery_users": 21098, "free_delivery_per_user": 0.74671, "control_orders": 13589, "control_users": 20902, "control_per_user": 0.65013, "lift_percent": 14.85} | Night delivered orders per assigned customer; lift = (treatment rate / control rate - 1) * 100 |
