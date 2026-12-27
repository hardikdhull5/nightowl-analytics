from components.nightowl_ui import *
setup("Customer Insights")
d = launch_orders()
n = d[d.is_night].copy()
heading("05","CUSTOMER BEHAVIOUR","The night customer",
        "Understand repeat behaviour, customer concentration and the role of night demand.")

night_customer = n.groupby("customer_id").agg(
    Night_orders=("order_id","count"),
    Night_GMV=("gmv","sum"),
    Average_basket=("gmv","mean"),
    First_night_order=("order_date","min"),
    Last_night_order=("order_date","max")
).reset_index()
repeat = night_customer[night_customer.Night_orders>=2]
one_time = night_customer[night_customer.Night_orders==1]

a,b,c,dcol = st.columns(4)
with a: kpi("Night customers",f"{len(night_customer):,}","At least one night order")
with b: kpi("Repeat customers",f"{len(repeat):,}",f"{len(repeat)/max(len(night_customer),1)*100:.2f}% with 2+ orders",SAGE)
with c: kpi("One-time customers",f"{len(one_time):,}","Exactly one night order")
with dcol: kpi("Reported repeat rate",f"{q(8):.2f}%","Competition metric",SAGE)

st.divider()
left,right = st.columns(2)
with left:
    st.subheader("Night orders per customer")
    dist = night_customer.Night_orders.value_counts().sort_index().reset_index()
    dist.columns=["Night orders","Customers"]
    dist = dist[dist["Night orders"]<=10]
    fig = px.bar(dist,x="Night orders",y="Customers",color_discrete_sequence=[RED])
    plot(fig)
with right:
    st.subheader("Customer value distribution")
    fig = px.histogram(night_customer,x="Night_GMV",nbins=30,
                       color_discrete_sequence=[SAGE])
    fig.update_layout(xaxis_title="Night GMV per customer (₹)",yaxis_title="Customers")
    plot(fig)

st.divider()
st.subheader("Highest-frequency night customers")
top = night_customer.sort_values(["Night_orders","Night_GMV"],ascending=False).head(15).copy()
top = top.drop(columns=["customer_id"])
top.insert(0, "Rank", range(1, len(top) + 1))
top["Night_GMV"] = top["Night_GMV"].round(2)
st.dataframe(top,width="stretch",hide_index=True)
st.caption("Customer identifiers are intentionally omitted from the dashboard.")

st.markdown("""<div class="insight"><div class="eyebrow">CUSTOMER STRATEGY</div>
<h3>Retention is a strength—but retention must be profitable.</h3>
<p>Use repeat behaviour to identify valuable customer segments, then test targeted
offers that protect basket economics. Avoid blanket discounts until incremental
contribution per customer is positive.</p></div>""",unsafe_allow_html=True)
