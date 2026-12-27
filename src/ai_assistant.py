
"""Report-grounded NIGHTOWL business analyst."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


def load_metrics():
    path = REPORTS / "answers.json"

    if not path.exists():
        raise FileNotFoundError(
            "Reports are missing. Run python -m src.metrics first."
        )

    with path.open(encoding="utf-8") as file:
        return json.load(file)


def answer_question(question):
    q = (question or "").strip().lower()

    if not q:
        return "Please enter a business question."

    try:
        data = load_metrics()
    except (FileNotFoundError, json.JSONDecodeError) as error:
        return str(error)

    def metric(key):
        return data[str(key)]["answer"]

    def money(value):
        return f"₹{value:,.2f}"

    sections = []

    # Retrieve the source metrics.
    profitability = metric(6)
    cities = metric(7)
    repeat_rate = metric(8)
    gmv = metric(4)
    delivery = metric(5)
    refunds = metric(9)
    experiment = metric(12)
    night_share = metric(3)

    night_contribution = profitability["night"]
    day_contribution = profitability["day"]

    # 1. Profitability and business recommendations.
    profit_keywords = (
        "profit", "profitable", "losing money", "loss",
        "contribution", "margin", "unit economics",
        "recommendation", "improve", "repeat customer",
        "repeat rate", "business model", "scale", "scaling"
    )

    if any(word in q for word in profit_keywords):

        gap = day_contribution - night_contribution
        cost_per_night = (
            profitability["night_cost_total"]
            / profitability["nights_included"]
        )

        sections.append(
            "BUSINESS PROFITABILITY ANALYSIS\n\n"
            f"Night contribution is {money(night_contribution)} "
            "per delivered order, compared with "
            f"{money(day_contribution)} during the day.\n\n"
            f"The contribution gap is {money(gap)} per order. "
            f"Night repeat rate is {repeat_rate:.2f}%, "
            "which indicates strong repeat behaviour but "
            "does not establish profitability.\n\n"
            f"Allocated night store costs total "
            f"{money(profitability['night_cost_total'])} "
            f"across {profitability['nights_included']} nights, "
            f"or {money(cost_per_night)} per calendar night.\n\n"
            "Interpretation: Strong repeat demand and negative "
            "contribution can coexist. The current night model "
            "needs better order-level economics."
        )

    # 2. Three evidence-based recommendations.
    recommendation_keywords = (
        "recommendation", "recommend", "improve",
        "what should", "how to", "action plan",
        "suggest", "strategy", "next step"
    )

    if any(word in q for word in recommendation_keywords) or (
        "losing money" in q
    ):

        sections.append(
            "THREE DATA-BACKED RECOMMENDATIONS\n\n"

            "1. IMPROVE ORDER DENSITY AND CONTROL FIXED COSTS\n"
            f"Allocated night store costs are "
            f"{money(profitability['night_cost_total'])} "
            f"over {profitability['nights_included']} nights. "
            "Test demand concentration by operating area and "
            "time window. Measure contribution per order and "
            "orders per store-night before changing capacity. "
            "The current reports do not isolate the individual "
            "cost drivers, so investigate them before making "
            "staffing or closure decisions.\n\n"

            "2. PRIORITISE THE WEAKEST CITY\n"
            f"{cities['city']} has the weakest reported night "
            f"contribution at "
            f"{money(cities['contribution_per_order'])} "
            "per delivered order. Run a targeted city-level "
            "pilot to improve order density, fulfilment "
            "efficiency and contribution. Compare results "
            "against the existing operating baseline before "
            "expanding the change.\n\n"

            "3. IMPROVE BASKET ECONOMICS AND REFUND PERFORMANCE\n"
            f"Night average GMV is {money(gmv['night'])}, "
            f"versus {money(gmv['day'])} during the day. "
            f"Night refund GMV rate is {refunds['night']:.2f}%, "
            f"versus {refunds['day']:.2f}% during the day. "
            "Investigate basket composition, discounting and "
            "refund reasons. Test ways to increase basket value "
            "without adding excessive fulfilment costs.\n\n"

            "SUCCESS METRIC\n"
            "Evaluate each intervention using contribution "
            "per delivered order, total contribution per "
            "operating night and contribution per assigned "
            "customer. Higher order frequency alone is not "
            "proof of improved profitability."
        )

    # 3. Experiment analysis.
    if any(word in q for word in (
        "experiment", "free delivery", "promotion",
        "treatment", "control", "lift"
    )):
        sections.append(
            "EXPERIMENT RESULTS\n\n"
            f"Free-delivery group: "
            f"{experiment['free_delivery_per_user']:.4f} "
            "night orders per assigned user "
            f"({experiment['free_delivery_users']:,} users).\n"
            f"Control group: "
            f"{experiment['control_per_user']:.4f} "
            "night orders per assigned user "
            f"({experiment['control_users']:,} users).\n"
            f"Observed lift: {experiment['lift_percent']:.2f}%.\n\n"
            "This demonstrates a behavioural increase in "
            "order frequency, not necessarily incremental "
            "profit. Assess subsidy and fulfilment costs "
            "before deciding whether to expand the promotion."
        )

    # 4. City performance.
    if any(word in q for word in (
        "city", "hyderabad", "bengaluru",
        "bangalore", "mumbai", "gurugram", "weakest"
    )):
        city_gmv = metric(2)

        ranking = sorted(
            city_gmv.items(),
            key=lambda item: item[1],
            reverse=True
        )

        city_text = "\n".join(
            f"{index}. {city}: {money(value)} net GMV"
            for index, (city, value) in enumerate(ranking, 1)
        )

        sections.append(
            "CITY PERFORMANCE\n\n"
            f"{city_text}\n\n"
            f"Weakest night contribution: {cities['city']} "
            f"at {money(cities['contribution_per_order'])} "
            "per order."
        )

    # 5. Refund analysis.
    if any(word in q for word in (
        "refund", "returned", "return"
    )):
        sections.append(
            "REFUND ANALYSIS\n\n"
            f"Night refund GMV rate: {refunds['night']:.2f}%.\n"
            f"Day refund GMV rate: {refunds['day']:.2f}%.\n\n"
            "The night rate is higher. These are value-based "
            "refund rates, not the percentage of orders "
            "that received refunds. Investigate refund reasons "
            "before attributing the difference to service quality."
        )

    # 6. Night versus day.
    if any(word in q for word in (
        "night vs day", "compare", "difference",
        "day versus night"
    )):
        sections.append(
            "NIGHT VS DAY\n\n"
            f"Average GMV: Night {money(gmv['night'])}; "
            f"Day {money(gmv['day'])}.\n"
            f"On-time delivery: Night {delivery['night']:.2f}%; "
            f"Day {delivery['day']:.2f}%.\n"
            f"Contribution: Night {money(night_contribution)}; "
            f"Day {money(day_contribution)}.\n"
            f"Night order share: {night_share:.2f}%."
        )

    # 7. Customer insights.
    if any(word in q for word in (
        "customer", "retention", "repeat"
    )):
        sections.append(
            "CUSTOMER INSIGHTS\n\n"
            f"Night repeat rate: {repeat_rate:.2f}%.\n"
            "This is the share of night customers who placed "
            "two or more night orders among customers with "
            "at least one night order.\n"
            "High repeat behaviour indicates retention, "
            "but must be evaluated alongside contribution."
        )

    if not sections:
        return (
            "I could not identify a supported topic in your "
            "question. Try asking about profitability, "
            "city performance, refunds, night versus day, "
            "customers or the free-delivery experiment."
        )

    return "\n\n" + ("\n\n" + "=" * 55 + "\n\n").join(sections)


if __name__ == "__main__":
    print(answer_question(
        "Why is the night business losing money despite "
        "having an 85.72% repeat customer rate? "
        "Give me three data-backed recommendations."
    ))
