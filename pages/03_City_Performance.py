from components.nightowl_ui import *
setup("City Performance")
d = launch_orders()
n = d[d.is_night].copy()
heading("02","GEOGRAPHIC PERFORMANCE","Four cities. Four different economics.",
        "Separate demand scale from the economics of serving each market.")

gmv = q(2)
city_orders = n.groupby("city").agg(
    Night_orders=("order_id","count"),
    Night_GMV=("gmv","sum"),
    Night_AOV=("gmv","mean"),
    Customers=("customer_id","nunique")
).reset_index()
city_orders["Net_GMV_since_launch"] = city_orders.city.map(gmv)
if not data()[2].empty:
    econ = data()[2].copy()
    econ.columns = [c.lower() for c in econ.columns]
    if "city" in econ and "contribution_per_order" in econ:
        city_orders = city_orders.merge(econ[["city","contribution_per_order"]],on="city",how="left")

a,b,c,dcol = st.columns(4)
for col,city_name in zip([a,b,c,dcol],["Bengaluru","Mumbai","Gurugram","Hyderabad"]):
    row = city_orders[city_orders.city.str.lower()==city_name.lower()]
    with col:
        if len(row):
            kpi(city_name,f"{int(row.Night_orders.iloc[0]):,}","Night delivered orders")
        else:
            kpi(city_name,"—","No matching city rows")

st.divider()
left,right = st.columns(2)
with left:
    st.subheader("Net GMV since launch")
    g = pd.DataFrame({"City":list(gmv.keys()),"Net GMV":list(gmv.values())}).sort_values("Net GMV")
    fig = px.bar(g,x="Net GMV",y="City",orientation="h",text="Net GMV",
                 color_discrete_sequence=[RED])
    fig.update_traces(texttemplate="₹%{x:,.0f}",textposition="outside")
    fig.update_layout(xaxis_title="Net GMV (₹)",yaxis_title="")
    plot(fig)
with right:
    st.subheader("Night contribution per order")
    city_file = data()[2]
    if not city_file.empty and {"city","contribution_per_order"}.issubset(city_file.columns):
        fig = px.bar(city_file.sort_values("contribution_per_order"),
                     x="contribution_per_order",y="city",orientation="h",
                     color="contribution_per_order",
                     color_continuous_scale=["#B84D35","#D7B978","#849078"],
                     color_continuous_midpoint=0)
        fig.update_traces(texttemplate="₹%{x:.2f}",textposition="outside")
        fig.update_layout(coloraxis_showscale=False,xaxis_title="₹ per night order",yaxis_title="")
        plot(fig)
    else:
        st.info("City contribution file is not available.")

st.divider()
st.subheader("City operating table")
show = city_orders.copy()
show["Night_GMV"] = show["Night_GMV"].map(lambda x: round(x,2))
show["Night_AOV"] = show["Night_AOV"].map(lambda x: round(x,2))
st.dataframe(show,width="stretch",hide_index=True)

st.markdown(f"""<div class="insight"><div class="eyebrow">MARKET PRIORITY</div>
<h3>{q(7)['city']} is the weakest night market.</h3>
<p>Its night contribution is {money(q(7)['contribution_per_order'])} per delivered order.
Do not expand night coverage there until rider cost, store density, demand concentration
and operating hours have been investigated.</p></div>""",unsafe_allow_html=True)
