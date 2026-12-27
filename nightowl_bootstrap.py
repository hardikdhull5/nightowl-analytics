from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parent
FILES = {
'requirements.txt': 'pandas>=2.2\nnumpy>=1.26\nduckdb>=1.1\nplotly>=5.24\nstreamlit>=1.40\nscipy>=1.14\nstatsmodels>=0.14\npython-dotenv>=1.0\npytest>=8.0\n',
'.gitignore': '.venv/\n__pycache__/\n.pytest_cache/\n.env\n.DS_Store\ndata/processed/*\n!data/processed/.gitkeep\n',
'.env.example': 'GEMINI_API_KEY=\n',
'config.py': '''
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = ROOT / "reports"
ORDERS_FILE = RAW_DIR / "orders.csv"
CUSTOMERS_FILE = RAW_DIR / "customers.csv"
STORES_FILE = RAW_DIR / "stores.csv"
RIDERS_FILE = RAW_DIR / "riders.csv"
EXPERIMENT_FILE = RAW_DIR / "experiment_assignment.csv"
RIDER_COST_FILE = RAW_DIR / "cost_rider_by_hour.csv"
COST_SHEET_FILE = RAW_DIR / "cost_sheet.json"
LAUNCH_DATE_IST = "2026-09-28 00:00:00"
TIMEZONE = "Asia/Kolkata"
''',
'src/__init__.py': '',
'src/audit.py': '''
import json
import pandas as pd
from config import (ORDERS_FILE, CUSTOMERS_FILE, STORES_FILE, RIDERS_FILE,
                    EXPERIMENT_FILE, RIDER_COST_FILE, COST_SHEET_FILE)

def run_audit():
    paths = [ORDERS_FILE, CUSTOMERS_FILE, STORES_FILE, RIDERS_FILE,
             EXPERIMENT_FILE, RIDER_COST_FILE, COST_SHEET_FILE]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing data files:\\n" + "\\n".join(missing))
    orders = pd.read_csv(ORDERS_FILE)
    print("\\n=== ZIPTTO NIGHT OWL: RAW AUDIT ===")
    print(f"Orders: {len(orders):,} rows / {len(orders.columns)} columns")
    print("\\nColumns:", ", ".join(orders.columns))
    for col in ["source_system", "status", "is_test", "city"]:
        print(f"\\n{col}:")
        print(orders[col].value_counts(dropna=False).head(30).to_string())
    dup = orders["order_id"].duplicated(keep=False)
    print("\\nDuplicate diagnostics")
    print("Exact duplicate rows:", f"{orders.duplicated().sum():,}")
    print("Rows with repeated order_id:", f"{dup.sum():,}")
    print("Distinct repeated order_ids:", f"{orders.loc[dup, 'order_id'].nunique():,}")
    for name, path in [("customers", CUSTOMERS_FILE), ("stores", STORES_FILE),
                       ("riders", RIDERS_FILE), ("experiment", EXPERIMENT_FILE),
                       ("rider_costs", RIDER_COST_FILE)]:
        frame = pd.read_csv(path)
        print(f"\\n{name}: {len(frame):,} rows | {list(frame.columns)}")
    print("\\nCost sheet:", json.dumps(json.loads(COST_SHEET_FILE.read_text()), indent=2))
    print("\\nTimestamp samples by source:")
    for source, frame in orders.groupby("source_system"):
        print(f"\\n{source}:")
        print(frame["created_at"].head(4).to_string(index=False))
    print("\\nAudit complete. No source data was modified.")

if __name__ == "__main__":
    run_audit()
''',
'src/data_cleaning.py': '''
import pandas as pd
from config import ORDERS_FILE

def load_raw_orders():
    return pd.read_csv(ORDERS_FILE)

def duplicate_diagnostics(df):
    repeated = df["order_id"].duplicated(keep=False)
    return {
        "raw_rows": len(df),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "rows_with_repeated_order_id": int(repeated.sum()),
        "distinct_repeated_order_ids": int(df.loc[repeated, "order_id"].nunique()),
    }

# No records are dropped until duplicate patterns are verified.
''',
'src/metrics.py': '"""Validated business metrics will be implemented after cleaning."""\n',
'src/experiments.py': '"""Experiment analysis will be implemented after assignment checks."""\n',
'src/forecasting.py': '"""Four-week night-demand forecast."""\n',
'src/ai_assistant.py': '"""Optional AI interface; answers must use computed metrics."""\n',
'components/__init__.py': '',
'components/theme.py': '''
COLORS = {
    "paper": "#F3EFE5", "ink": "#20231F", "vermilion": "#D65A38",
    "sage": "#849078", "brass": "#D7B978", "muted": "#77766F",
    "line": "#D9D3C7",
}
''',
'app.py': '''
import streamlit as st
from components.theme import COLORS
st.set_page_config(page_title="NIGHTOWL | Zippto Intelligence", page_icon="◒", layout="wide")
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
.stApp {{ background: {COLORS["paper"]}; color: {COLORS["ink"]}; }}
html, body, [class*="css"] {{ font-family: 'DM Sans', sans-serif; }}
h1, h2, h3 {{ color: {COLORS["ink"]}; }}
h1 {{ font-family: 'Playfair Display', serif; letter-spacing: -1px; }}
[data-testid="stSidebar"] {{ background: #EAE4D8; }}
[data-testid="stMetric"] {{ background: #FBF9F4; padding: 18px; border: 1px solid {COLORS["line"]}; border-radius: 8px; }}
</style>
""", unsafe_allow_html=True)
st.caption("ZIPTTO / BUSINESS INTELLIGENCE / INDIA AI OPEN")
st.title("NIGHTOWL")
st.subheader("The economics of the hours after midnight.")
st.write("A decision-grade view of night delivery performance, customer behaviour and contribution economics.")
st.info("Initial scaffold is ready. Run `python -m src.audit` in Terminal to inspect the source data.")
''',
'pages/01_Executive_Overview.py': 'import streamlit as st\nst.title("Executive overview")\nst.caption("Validated KPIs will appear after cleaning is approved.")\n',
'pages/02_Night_vs_Day.py': 'import streamlit as st\nst.title("Night versus day")\n',
'pages/03_City_Performance.py': 'import streamlit as st\nst.title("City performance")\n',
'pages/04_Unit_Economics.py': 'import streamlit as st\nst.title("Unit economics")\n',
'pages/05_Experiment_Analysis.py': 'import streamlit as st\nst.title("Free-delivery experiment")\n',
'pages/06_Customer_Insights.py': 'import streamlit as st\nst.title("Customer insights")\n',
'pages/07_Forecast.py': 'import streamlit as st\nst.title("Night demand forecast")\n',
'reports/CFO_Memo.md': '# CFO decision memo\n\n_To be completed from validated results._\n\n## Decision\n## Evidence\n## Risks and caveats\n## Recommended next steps\n',
'tests/test_scaffold.py': '''
from components.theme import COLORS
def test_brand_palette():
    assert {"paper", "ink", "vermilion", "sage", "brass"} <= set(COLORS)
''',
'README.md': '''
# NIGHTOWL — Zippto Business Intelligence

## Run locally
```bash
python -m pip install -r requirements.txt
python -m src.audit
streamlit run app.py
```
Raw data in `data/raw/` is immutable. Derived files belong in `data/processed/`.
Every submitted metric must be reproducible from source data.
''',
'data/processed/.gitkeep': '',
'assets/.gitkeep': '',
'reports/.gitkeep': '',
}

for relative, body in FILES.items():
    target = ROOT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        target.write_text(dedent(body).lstrip("\\n"), encoding="utf-8")
        print("Created", relative)
    else:
        print("Kept existing", relative)

print("\\nNIGHTOWL scaffold created. Next run: python -m src.audit")
