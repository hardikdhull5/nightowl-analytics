from pathlib import Path

pages = {}

pages["components/nightowl_ui.py"] = r'''
from pathlib import Path
import json
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

PAPER = "#F3EFE5"
INK = "#20231F"
RED = "#D65A38"
SAGE = "#849078"
BRASS = "#B99A58"
MUTED = "#77766F"
LINE = "#D9D3C7"

def setup(title):
    st.set_page_config(page_title=f"NIGHTOWL | {title}", page_icon="◒",
                       layout="wide")
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
    .stApp {{background:{PAPER}; color:{INK};}}
    [data-testid="stHeader"] {{background:transparent;}}
    [data-testid="stSidebar"] {{background:#EAE4D8;border-right:1px solid {LINE};}}
    [data-testid="stSidebar"] * {{color:{INK} !important;}}
    .block-container {{max-width:1450px;padding-top:2.1rem;padding-bottom:4rem;}}
    h1,h2,h3,h4 {{color:{INK} !important;}}
    h1,h2 {{font-family:'Playfair Display',serif !important;}}
    h1 {{font-size:2.8rem !important;}}
    h2 {{font-size:1.8rem !important;}}
    p,li,label {{color:{INK};}}
    .eyebrow {{color:{RED};font-size:.72rem;font-weight:700;letter-spacing:2px;text-transform:uppercase;}}
    .sub {{color:{MUTED};font-size:.92rem;margin-top:-10px;}}
    .kpi {{background:#FAF8F2;border:1px solid {LINE};border-radius:10px;padding:19px;min-height:120px;}}
    .kpi-label {{color:{MUTED};font-size:.7rem;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;}}
    .kpi-value {{font-family:'Playfair Display',serif;font-size:2rem;font-weight:600;margin-top:8px;color:{INK};}}
    .kpi-note {{color:{MUTED};font-size:.78rem;margin-top:5px;}}
    .insight {{background:{INK};color:{PAPER};padding:22px 25px;border-radius:10px;margin:18px 0;}}
    .insight * {{color:{PAPER} !important;}}
    .insight .eyebrow {{color:#D7B978 !important;}}
    div[data-testid="stMetric"] {{background:#FAF8F2;border:1px solid {LINE};border-radius:9px;padding:14px;}}
    [data-testid="stMetricLabel"] {{color:{MUTED} !important;}}
    [data-testid="stMetricValue"] {{color:{INK} !important;}}
    div[data-testid="stAlert"] {{color:{INK};}}
    hr {{border-color:{LINE};}}
    </style>
    """, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("<div style='font-family:Playfair Display;font-size:2rem;font-weight:700'>NIGHTOWL<span style='color:#D65A38'>.</span></div>", unsafe_allow_html=True)
        st.caption("ZIPTTO / BUSINESS INTELLIGENCE")
        st.divider()
        st.markdown("**ANALYSIS WINDOW**")
        st.write("28 Sep – 22 Nov 2026")
        st.markdown("**SCOPE**")
        st.write("4 cities · 16 weeks of source data")
        st.markdown("**CURRENCY**")
        st.write("Indian Rupee (₹)")
        st.divider()
        st.caption("INDIA AI OPEN / NIGHT OWL")

@st.cache_data
def data():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    orders["created_at"] = pd.to_datetime(orders["created_at"], errors="coerce")
    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    for c in ["is_night", "is_launch_period"]:
        orders[c] = orders[c].astype(str).str.lower().isin(["true","1","yes"])
    orders["city"] = orders["city"].astype(str)
    orders["gmv"] = pd.to_numeric(orders["gmv"], errors="coerce")
    orders["delivered_minutes"] = pd.to_numeric(orders["delivered_minutes"], errors="coerce")
    orders["promised_minutes"] = pd.to_numeric(orders["promised_minutes"], errors="coerce")
    answers = json.loads((REPORTS / "answers.json").read_text())
    city_path = REPORTS / "city_night_contribution.csv"
    city = pd.read_csv(city_path) if city_path.exists() else pd.DataFrame()
    return orders, answers, city

def q(n):
    return data()[1][str(n)]["answer"]

def money(x, d=2):
    return f"₹{x:,.{d}f}"

def kpi(label, value, note="", accent=INK):
    st.markdown(f"""<div class="kpi"><div class="kpi-label">{label}</div>
    <div class="kpi-value" style="color:{accent}">{value}</div>
    <div class="kpi-note">{note}</div></div>""", unsafe_allow_html=True)

def heading(no, label, title, subtitle=None):
    st.markdown(f'<div class="eyebrow">{no} / {label}</div>', unsafe_allow_html=True)
    st.title(title)
    if subtitle:
        st.markdown(f'<p class="sub">{subtitle}</p>', unsafe_allow_html=True)

def chart_theme(fig, height=370):
    fig.update_layout(
        height=height, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color=INK),
        margin=dict(l=12,r=20,t=30,b=15),
        legend=dict(orientation="h",y=1.12,x=0),
        xaxis=dict(showgrid=False,zerolinecolor=LINE),
        yaxis=dict(showgrid=True,gridcolor=LINE,zerolinecolor=LINE),
    )
    return fig

def launch_orders():
    orders = data()[0]
    return orders[orders["is_launch_period"]].copy()
'''

pages["pages/02_Night_vs_Day.py"] = r'''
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
    st.plotly_chart(chart_theme(fig),width="stretch")
with right:
    st.subheader("Night and day scorecard")
    score = pd.DataFrame({
        "Metric":["Average GMV (₹)","On-time delivery (%)","Refund rate (%)","Contribution / order (₹)"],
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
st.plotly_chart(chart_theme(fig,420),width="stretch")

st.markdown(f"""<div class="insight"><div class="eyebrow">THE OPERATING GAP</div>
<h3>Night service is stronger on punctuality, but weaker on order economics.</h3>
<p>Night on-time delivery is {q(5)['night']:.2f}% versus {q(5)['day']:.2f}% during the day.
However, night AOV is {money(q(4)['night'])} and contribution is {money(q(6)['night'])} per order.
The service advantage does not currently translate into profitability.</p></div>""",unsafe_allow_html=True)
'''

pages["pages/03_City_Performance.py"] = r'''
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
    st.plotly_chart(chart_theme(fig),width="stretch")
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
        st.plotly_chart(chart_theme(fig),width="stretch")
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
'''

pages["pages/04_Unit_Economics.py"] = r'''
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
st.plotly_chart(chart_theme(fig,390),width="stretch")

st.subheader("What the contribution result means")
st.markdown(f"""
- A night order currently contributes **{money(abs(night_cm))} less than zero**.
- A day order contributes **{money(day_cm)} positive contribution**.
- The night/day contribution gap is **{money(day_cm-night_cm)} per order**.
- The model includes allocated night-store costs across the 56-night analysis period.
""")
st.warning("Do not multiply the per-order loss by all night orders as a precise total loss without checking whether every cost and refund allocation is on the same accounting basis.")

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
    st.plotly_chart(chart_theme(fig),width="stretch")

st.markdown("""<div class="insight"><div class="eyebrow">CFO INTERPRETATION</div>
<h3>Fix the cost structure before buying more demand.</h3>
<p>Prioritise order density per active store-night, rider cost per completed order,
and store coverage. Reassess free delivery only after measuring its incremental
contribution—not just its effect on order frequency.</p></div>""",unsafe_allow_html=True)
'''

pages["pages/05_Experiment_Analysis.py"] = r'''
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
st.plotly_chart(chart_theme(fig,380),width="stretch")

st.subheader("Experiment readout")
st.markdown(f"""
| Measure | Result |
|---|---:|
| Free-delivery users | {e['free_delivery_users']:,} |
| Control users | {e['control_users']:,} |
| Free-delivery night orders | {e['free_delivery_orders']:,} |
| Control night orders | {e['control_orders']:,} |
| Relative lift | **+{e['lift_percent']:.2f}%** |
""")
st.success("The supplied experiment validation reports a statistically significant difference (Welch p-value below 0.001).")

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
'''

pages["pages/06_Customer_Insights.py"] = r'''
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
    st.plotly_chart(chart_theme(fig),width="stretch")
with right:
    st.subheader("Customer value distribution")
    fig = px.histogram(night_customer,x="Night_GMV",nbins=30,
                       color_discrete_sequence=[SAGE])
    fig.update_layout(xaxis_title="Night GMV per customer (₹)",yaxis_title="Customers")
    st.plotly_chart(chart_theme(fig),width="stretch")

st.divider()
st.subheader("Highest-frequency night customers")
top = night_customer.sort_values(["Night_orders","Night_GMV"],ascending=False).head(15).copy()
top["Night_GMV"] = top["Night_GMV"].round(2)
st.dataframe(top,width="stretch",hide_index=True)

st.markdown("""<div class="insight"><div class="eyebrow">CUSTOMER STRATEGY</div>
<h3>Retention is a strength—but retention must be profitable.</h3>
<p>Use repeat behaviour to identify valuable customer segments, then test targeted
offers that protect basket economics. Avoid blanket discounts until incremental
contribution per customer is positive.</p></div>""",unsafe_allow_html=True)
'''

pages["pages/07_Forecast.py"] = r'''
from components.nightowl_ui import *
setup("Forecast")
d = launch_orders()
n = d[d.is_night].copy()
heading("06","FORWARD VIEW","What happens if night demand grows?",
        "A transparent scenario model using observed daily night orders. This is a planning sensitivity, not a causal forecast.")

daily = n.groupby("order_date").size().rename("Orders").reset_index()
daily = daily.sort_values("order_date")
if len(daily)<14:
    st.warning("There are not enough daily observations to produce a stable scenario view.")
    st.stop()

baseline = daily.tail(28).Orders.mean()
vol = daily.tail(28).Orders.std()
a,b,c = st.columns(3)
with a: kpi("Recent daily night orders",f"{baseline:,.1f}","Average of latest 28 observed dates")
with b: kpi("Daily volatility",f"{vol:,.1f}","Standard deviation over same period")
with c: kpi("Current contribution",money(q(6)["night"]),"Per night delivered order",RED)

st.divider()
st.subheader("Four-week demand scenarios")
scenarios = {
    "Downside (-10%)": baseline*0.90,
    "Flat": baseline,
    "Growth (+10%)": baseline*1.10,
    "Growth (+20%)": baseline*1.20
}
future_dates = pd.date_range(daily.order_date.max()+pd.Timedelta(days=1),periods=28)
rows=[]
for name,value in scenarios.items():
    for date in future_dates:
        rows.append({"Date":date,"Scenario":name,"Orders per day":value})
forecast = pd.DataFrame(rows)
fig = px.line(forecast,x="Date",y="Orders per day",color="Scenario",
              color_discrete_map={"Downside (-10%)":MUTED,"Flat":SAGE,
                                  "Growth (+10%)":RED,"Growth (+20%)":BRASS})
fig.add_scatter(x=daily.tail(28).order_date,y=daily.tail(28).Orders,
                mode="lines",name="Observed (last 28 days)",
                line=dict(color=INK,width=3))
fig.update_layout(yaxis_title="Night delivered orders")
st.plotly_chart(chart_theme(fig,420),width="stretch")

st.subheader("Contribution sensitivity")
sensitivity=[]
for name,orders_per_day in scenarios.items():
    projected_orders=orders_per_day*28
    sensitivity.append({
        "Scenario":name,
        "Projected 28-day orders":round(projected_orders),
        "Contribution at current economics (₹)":round(projected_orders*q(6)["night"],2)
    })
sens=pd.DataFrame(sensitivity)
st.dataframe(sens,width="stretch",hide_index=True)

st.warning("This projection holds current per-order contribution constant and assumes the recent 28-day average is representative. It does not model seasonality, capacity constraints, changing rider costs, store openings or promotional effects.")

st.markdown("""<div class="insight"><div class="eyebrow">DECISION RULE</div>
<h3>Do not treat demand growth as a success metric on its own.</h3>
<p>Before scaling, require a credible path to non-negative contribution per night
order and monitor the economics under downside demand scenarios.</p></div>""",unsafe_allow_html=True)
'''

for name, content in pages.items():
    path = Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.lstrip(), encoding="utf-8")

print("Created shared NIGHTOWL theme and all six analysis pages.")
