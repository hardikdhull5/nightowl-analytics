from components.nightowl_ui import *

setup("Executive Overview")
d = launch_orders()
n = d[d.is_night]
day = d[~d.is_night]
e = q(12)

heading("00", "THE DECISION", "The economics of midnight.",
        "A decision-grade view of demand, service quality and contribution economics across four Indian cities.")

a, b, c, e_col = st.columns(4)
with a: kpi("Delivered orders", f"{q(1):,}", "All 16 source weeks · cleaned")
with b: kpi("Night order share", f"{q(3):.2f}%", "Since launch · 00:00–04:00 IST")
with c: kpi("Night contribution / order", money(q(6)["night"]), "After allocated store-night costs", RED)
with e_col: kpi("Night repeat rate", f"{q(8):.2f}%", "Customers with 2+ night orders", SAGE)

st.markdown(f"""<div class="insight"><div class="eyebrow">THE CENTRAL FINDING / 01</div>
<h3>Demand is real. The current night operating model is not yet economically viable.</h3>
<p>Night accounts for <b>{q(3):.2f}%</b> of post-launch delivered orders and <b>{q(8):.2f}%</b> of night customers place repeat orders. But the fully allocated contribution is <b>{money(q(6)['night'])}</b> per night order, versus <b>{money(q(6)['day'])}</b> during the day. The priority is to redesign density and cost-to-serve before scaling demand.</p></div>""", unsafe_allow_html=True)

st.divider()
heading("01", "OPERATING PERFORMANCE", "Night is a different business.", "Since launch · delivered, non-test orders only")
left, right = st.columns(2)
with left:
    st.subheader("Basket value (₹)")
    fig = go.Figure()
    fig.add_bar(name="Night", x=["Average GMV"], y=[q(4)["night"]], marker_color=RED, text=[money(q(4)["night"])], textposition="outside", cliponaxis=False)
    fig.add_bar(name="Day", x=["Average GMV"], y=[q(4)["day"]], marker_color=SAGE, text=[money(q(4)["day"])], textposition="outside", cliponaxis=False)
    fig.update_layout(barmode="group", yaxis_title="Average GMV (₹)")
    plot(fig, 320)
with right:
    st.subheader("Service and refund rates (%)")
    fig = go.Figure()
    fig.add_bar(name="Night", x=["On-time delivery", "Refund GMV rate"], y=[q(5)["night"], q(9)["night"]], marker_color=RED, text=[f"{q(5)['night']:.2f}%", f"{q(9)['night']:.2f}%"], textposition="outside")
    fig.add_bar(name="Day", x=["On-time delivery", "Refund GMV rate"], y=[q(5)["day"], q(9)["day"]], marker_color=SAGE, text=[f"{q(5)['day']:.2f}%", f"{q(9)['day']:.2f}%"], textposition="outside")
    fig.update_layout(barmode="group", yaxis_title="Rate (%)")
    plot(fig, 320)
st.subheader("Contribution per delivered order")
econ_fig = go.Figure()
econ_fig.add_bar(x=["Night", "Day"], y=[q(6)["night"], q(6)["day"]], marker_color=[RED, SAGE], text=[money(q(6)["night"]), money(q(6)["day"])], textposition="outside", cliponaxis=False)
econ_fig.add_hline(y=0, line_color=INK)
econ_fig.update_layout(yaxis_title="Contribution per order (₹)", showlegend=False)
plot(econ_fig, 280)

st.markdown(f"**First market to investigate:** {q(7)['city']} has the weakest night contribution at {money(q(7)['contribution_per_order'])} per order. This is a diagnostic priority, not an automatic city-exit decision.")

st.divider()
heading("03", "EXPERIMENT SIGNAL", "Free delivery increased night-order frequency.")
x, y, z = st.columns(3)
with x: kpi("Free-delivery group", f"{e['free_delivery_per_user']:.3f}", f"{e['free_delivery_users']:,} assigned users")
with y: kpi("Control group", f"{e['control_per_user']:.3f}", f"{e['control_users']:,} assigned users")
with z: kpi("Observed lift", f"+{e['lift_percent']:.2f}%", "Night orders per assigned user", SAGE)
validation_path = REPORTS / "experiment_validation.json"
if validation_path.exists():
    v = json.loads(validation_path.read_text())
    st.success(f"Welch two-sided p = {v['welch_p_value']:.3g}; 95% CI for absolute lift = {v['difference_ci_low']:.3f} to {v['difference_ci_high']:.3f} orders per assigned user.")
st.info("This is a behavioural result—not proof of incremental profit. The promotion should be judged on contribution per assigned user after subsidy and fulfilment costs.")

st.divider()
heading("04", "DATA INTEGRITY", "A reconciled operating dataset.")
x, y, z, w = st.columns(4)
with x: kpi("Duplicate rows removed", f"{q(10):,}", "After duplicate resolution")
with y: kpi("UTC-stamped raw rows", f"{q(11):,}", "Normalised to IST")
with z: kpi("Refund transactions", "10,005", "Linked to original orders")
with w: kpi("Unknown dimension links", "0", "Customer · store · rider", SAGE)
st.caption("NIGHTOWL / Zippto Night Owl dataset v1.1 / INR / Night = 00:00–04:00 IST / Analysis window: 28 Sep–22 Nov 2026.")
