from components.nightowl_ui import *
setup("Night versus Day")
d = launch_orders()
night = d[d.is_night]
day = d[~d.is_night]

heading("01","OPERATING PERFORMANCE","Night versus day",
        "Compare order value, service quality, refunds and demand patterns.")

a,b,c,dcol = st.columns(4)
with a: kpi("Night orders",f"{len(night):,}",f"{len(night)/len(d)*100:.2f}% of delivered orders",RED)
with b: kpi("Night average GMV",money(night.gmv.mean()),"Per delivered night order")
with c: kpi("Day average GMV",money(day.gmv.mean()),"Per delivered day order",SAGE)
with dcol: kpi("Night repeat rate",f"{q(8):.2f}%","Customers with 2+ night orders",SAGE)

st.divider()
left,right = st.columns([1.15,1])
with left:
    st.subheader("Hourly order distribution")
    hourly = d.groupby("order_hour").size().rename("Orders").reset_index()
    hourly["Period"] = hourly.order_hour.apply(lambda h: "Night" if h < 4 else "Day")
    fig = px.bar(hourly,x="order_hour",y="Orders",color="Period",
                 color_discrete_map={"Night":RED,"Day":SAGE})
    fig.update_layout(xaxis_title="Hour of day (IST)",yaxis_title="Delivered orders")
    plot(fig)
with right:
    st.subheader("Night and day scorecard")
    score = pd.DataFrame({
        "Metric":["Average GMV (₹)","On-time delivery (%)","Refund GMV rate (%)","Contribution / order (₹)"],
        "Night":[q(4)["night"],q(5)["night"],q(9)["night"],q(6)["night"]],
        "Day":[q(4)["day"],q(5)["day"],q(9)["day"],q(6)["day"]]
    })
    st.dataframe(score.round(2),hide_index=True,width="stretch")

st.divider()
st.subheader("Daily demand trend")
daily = d.groupby(["order_date","is_night"]).size().reset_index(name="Orders")
daily["Period"] = daily.is_night.map({True:"Night",False:"Day"})
fig = px.line(daily,x="order_date",y="Orders",color="Period",
              color_discrete_map={"Night":RED,"Day":SAGE})
fig.update_layout(xaxis_title="Date",yaxis_title="Orders")
plot(fig, 420)

st.markdown(f"""<div class="insight"><div class="eyebrow">THE OPERATING GAP</div>
<h3>Night service is stronger on punctuality, but weaker on order economics.</h3>
<p>Night on-time delivery is {q(5)['night']:.2f}% versus {q(5)['day']:.2f}% during the day.
However, night AOV is {money(q(4)['night'])} and contribution is {money(q(6)['night'])} per order.
The service advantage does not currently translate into profitability.</p></div>""",unsafe_allow_html=True)
