from components.nightowl_ui import *
setup("Unit Economics")
d = launch_orders()
n = d[d.is_night]
day = d[~d.is_night]
night_cm = q(6)["night"]
day_cm = q(6)["day"]

heading("03","PROFITABILITY","The unit economics problem",
        "A high repeat rate cannot compensate for negative contribution on every night order.")

a,b,c,dcol = st.columns(4)
with a: kpi("Night contribution",money(night_cm),"Per delivered night order",RED)
with b: kpi("Day contribution",money(day_cm),"Per delivered day order",SAGE)
with c: kpi("Contribution gap",money(day_cm-night_cm),"Day advantage per order",RED)
with dcol: kpi("Allocated night store cost",money(q(6)["night_cost_total"],0),f"{q(6)['nights_included']} nights")

st.divider()
st.subheader("Contribution per delivered order")
fig = go.Figure()
fig.add_trace(go.Bar(x=["Night","Day"],y=[night_cm,day_cm],
                     marker_color=[RED,SAGE],text=[money(night_cm),money(day_cm)],
                     textposition="outside"))
fig.add_hline(y=0,line_color=INK,line_width=1)
fig.update_layout(yaxis_title="Contribution (₹)",showlegend=False)
plot(fig, 390)

st.subheader("What the contribution result means")
st.markdown(f"""
- A night order currently contributes **{money(abs(night_cm))} less than zero**.
- A day order contributes **{money(day_cm)} positive contribution**.
- The night/day contribution gap is **{money(day_cm-night_cm)} per order**.
- The model includes allocated night-store costs across the 56-night analysis period.
""")
st.caption("Contribution estimate includes supplied gross margin, delivery fees, linked refund adjustments, hourly rider costs, packaging and allocated fixed store-night costs. It is not audited operating profit; see the CFO memo for exclusions and assumptions.")

st.divider()
st.subheader("City-level night contribution")
city = data()[2]
if not city.empty:
    st.dataframe(city.sort_values("contribution_per_order"),hide_index=True,width="stretch")
    fig = px.bar(city.sort_values("contribution_per_order"),
                 x="contribution_per_order",y="city",orientation="h",
                 color="contribution_per_order",
                 color_continuous_scale=["#B84D35","#D7B978","#849078"],
                 color_continuous_midpoint=0)
    fig.update_layout(coloraxis_showscale=False,xaxis_title="Contribution per night order (₹)",yaxis_title="")
    plot(fig)

st.markdown("""<div class="insight"><div class="eyebrow">CFO INTERPRETATION</div>
<h3>Fix the cost structure before buying more demand.</h3>
<p>Prioritise order density per active store-night, rider cost per completed order,
and store coverage. Reassess free delivery only after measuring its incremental
contribution—not just its effect on order frequency.</p></div>""",unsafe_allow_html=True)
