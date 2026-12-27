# NIGHTOWL — Zippto Night Owl Business Intelligence

Decision-support dashboard for India AI Open Round 2.

## Quick start (macOS)
```bash
cd nightowl-analytics
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m src.data_cleaning
python -m src.metrics
python -m src.experiment_validation
python -m pytest -q
streamlit run app.py
```

## Methodology
- Night: 00:00–03:59 IST.
- Launch period: 28 September 2026 onward.
- Population: delivered, non-test orders.
- Net revenue per supplied cost sheet: 22% × (GMV − discount) + delivery fee.
- Contribution subtracts hourly rider cost and ₹7 packaging per delivered order.
- Fixed night store cost: ₹2,300 per enabled store per calendar night, including zero-order nights.
- Refunds are negative transactions linked to original delivered orders and attributed to original city and night/day segment.

## Dashboard
Executive Overview; Night vs Day; City Performance; Unit Economics; Experiment Analysis; Customer Insights; Forecast & Scenarios; AI Assistant.

## Interpretation limits
Contribution is a modelled estimate, not audited operating profit. Refund GMV rate is value-based, not refund-order incidence. Experiment lift is behavioural, not proof of incremental profit. Forecast is a scenario sensitivity, not a predictive model. The local assistant answers only from generated reports and needs no API key.

Raw files in `data/raw/` are treated as immutable. Derived files are written to `data/processed/` and `reports/`. Exclude `.venv`, secrets and caches from submission.

## Links
- GitHub Repository: https://github.com/hardikdhull5/nightowl-analytics
- Live Dashboard: https://nightowl-analytics-2c44b6yxqbjypuotadevbg.streamlit.app/

## Deployment
The Streamlit application automatically generates missing processed datasets from the raw files on startup. No manual preprocessing is required for the deployed application.
