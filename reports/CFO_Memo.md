# ZIPTTO NIGHT OWL — CFO DECISION MEMO

**Decision window:** 28 September–22 November 2026 (56 calendar nights)  
**Population:** delivered, non-test orders; night is 00:00–03:59 IST  
**Currency:** INR

## Decision

**Do not scale the current night model uniformly. Keep the service in a controlled optimisation phase, prioritising store-night density and city-level cost-to-serve.** Night demand and repeat behaviour are meaningful, but the current fully allocated contribution is negative. Growth in orders alone would not demonstrate value creation.

## Evidence

- **316,981** delivered, non-test orders remain after cleaning across the source period. The post-launch population contains **173,726** delivered orders, of which **29,343 (16.89%)** fall between midnight and 04:00 IST.
- Night average GMV is **₹475.08**, versus **₹575.30** during the day.
- Night on-time delivery is **80.31%**, above the daytime **66.58%**. Service reliability is therefore not the obvious reason to stop; it is an operational strength to preserve.
- The value-based refund measure is **2.72%** at night versus **1.81%** by day. This is absolute refunded GMV divided by delivered GMV; it is not the percentage of orders refunded.
- Estimated contribution is **-₹24.36 per delivered night order**, versus **+₹94.88** per day order. The night/day gap is **₹119.25 per order** (rounding may cause a one-paise difference).
- The night contribution calculation includes **₹2,060,800** of fixed store-night cost: 16 night-enabled stores × 56 nights × ₹2,300. It also includes rider cost by order-hour, ₹7 packaging per delivered order, 22% gross margin on goods after discount, delivery fee revenue, and linked refund revenue adjustments.
- **Hyderabad (-₹54.67/order)** is the weakest city, narrowly worse than Gurugram (-₹53.49/order). Bengaluru is closest to break-even at **-₹4.69/order**; Mumbai is **-₹12.34/order**. This points to a differentiated city strategy, not a blanket all-city shutdown.
- **85.72%** of customers with at least one night order placed at least two night orders during the observation window. Repeat behaviour is promising, but does not establish customer-level profitability.
- In the customer-randomised free-delivery test, treatment averaged **0.7467** night orders per assigned user versus **0.6501** in control: **+14.85%** observed lift. Welch two-sided p-value is approximately **1.66 × 10⁻¹⁰**; the 95% CI for the absolute difference is approximately **0.067–0.126** orders per assigned user. This is a behavioural effect, not a profit result.

## Recommended actions

1. **Run store-night contribution reviews.** Track orders per enabled store-night, contribution per order and contribution per store-night. Identify stores with low density and test consolidation or narrower operating windows.
2. **Prioritise Bengaluru and Mumbai for optimisation tests.** They are closer to break-even. Do not expand Hyderabad or Gurugram until a credible route to positive contribution is demonstrated.
3. **Reduce night cost-to-serve.** Test rider scheduling, batching, zone radius and store coverage while protecting the stronger night on-time performance.
4. **Re-test free delivery on economics.** Measure incremental contribution per assigned customer after delivery-fee subsidy, rider, packaging, refund and store costs. Retain the offer only if incremental contribution improves.
5. **Use a gated scale decision.** Require sustained non-negative contribution per order and per store-night, with service and refund guardrails, before adding capacity or marketing spend.

## Risks and caveats

- Contribution is a **modelled contribution estimate**, not audited operating profit. The supplied cost sheet specifies a 22% gross margin, ₹7 packaging per order, hour-level rider cost and ₹2,300 per night-enabled store per night. Other potential costs (central overhead, technology, payment processing, taxes, shrinkage and marketing) are not represented unless embedded in the supplied inputs.
- Fixed store-night cost is allocated over all 56 calendar nights, including nights with no orders. This is appropriate to the supplied cost-sheet instruction; per-order contribution will move materially with density.
- Refunds are linked to original delivered orders and attributed to the original order's city and day/night segment. The refund metric shown is value-based, not order-incidence-based.
- The experiment analysis uses assigned customers as the unit and Welch's unequal-variance t-test with customer-level bootstrap intervals. Interpretation still depends on the competition assignment being properly randomised and exposure being analysed as assigned.
- The four-week forecast page is a scenario sensitivity holding current unit economics constant. It is not a predictive model and does not infer seasonality, capacity constraints or future cost changes.

## CFO conclusion

**Preserve the demand signal; redesign the operating model.** Night delivery has evidence of demand, repeat usage and better on-time performance, but the current average unit economics are negative after the required fixed store-night allocation. The next investment should be in density, scheduling and targeted experiments—not broad geographic expansion.
