from components.nightowl_ui import *
setup("Experiment Analysis")
e = q(12)
heading("04","CAUSAL SIGNAL","Does free delivery change night behaviour?",
        "Compare night delivered orders per assigned customer—not just raw order totals.")

a,b,c = st.columns(3)
with a: kpi("Free-delivery group",f"{e['free_delivery_per_user']:.4f}",f"{e['free_delivery_users']:,} assigned users")
with b: kpi("Control group",f"{e['control_per_user']:.4f}",f"{e['control_users']:,} assigned users")
with c: kpi("Observed lift",f"+{e['lift_percent']:.2f}%","Night orders per assigned user",SAGE)

st.divider()
st.subheader("Orders per assigned user")
fig = go.Figure()
fig.add_trace(go.Bar(x=["Control","Free delivery"],
                     y=[e["control_per_user"],e["free_delivery_per_user"]],
                     marker_color=[SAGE,RED],
                     text=[f"{e['control_per_user']:.4f}",f"{e['free_delivery_per_user']:.4f}"],
                     textposition="outside"))
fig.update_layout(yaxis_title="Night orders per assigned user",showlegend=False)
plot(fig, 380)

st.subheader("Experiment readout")
st.markdown(
    f"**Free-delivery users:** {e['free_delivery_users']:,}  \n"
    f"**Control users:** {e['control_users']:,}  \n"
    f"**Observed lift:** +{e['lift_percent']:.2f}%"
)

validation_path = REPORTS / "experiment_validation.json"
if validation_path.exists():
    v = json.loads(validation_path.read_text())
    st.success(f"Welch two-sided p = {v['welch_p_value']:.3g}. The 95% confidence interval for the absolute difference is {v['difference_ci_low']:.3f} to {v['difference_ci_high']:.3f} night orders per assigned user; bootstrap 95% CI for relative lift is {v['bootstrap_lift_ci_low']:.2f}% to {v['bootstrap_lift_ci_high']:.2f}%.")
else:
    st.warning("Run `python -m src.experiment_validation` to generate the statistical validation and confidence intervals.")

st.markdown("""<div class="insight"><div class="eyebrow">IMPORTANT DISTINCTION</div>
<h3>More orders does not automatically mean more profit.</h3>
<p>The result supports a behavioural effect: free delivery is associated with more
night orders per assigned user. It does not establish that the additional orders
cover the delivery subsidy, rider cost, packaging and store-night overhead.</p></div>""",unsafe_allow_html=True)

st.subheader("What should be measured next")
st.write("1. Incremental contribution per assigned user.")
st.write("2. Delivery-fee subsidy and basket-size changes.")
st.write("3. Refunds, cancellations and repeat behaviour by experiment group.")
st.write("4. Whether the lift persists after the promotion ends.")
st.caption("Interpretation is limited to the experiment design and validation supplied with the competition dataset.")
