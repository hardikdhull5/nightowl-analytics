# NIGHTOWL — Final submission package notes

## Included deliverables
- Streamlit source code and all 8 dashboard pages.
- Raw competition data and reproducible processed data.
- Cleaning, metric-generation and experiment-validation pipelines.
- 12 business answers (`reports/answer_table.md`, `reports/answers.json`).
- Reproducible SQL (`reports/nightowl_queries.sql`).
- CFO memo in Markdown and PDF (`reports/CFO_Memo.md`, `reports/CFO_Memo.pdf`).
- AI judgment statement (`reports/AI_Judgment.md`).
- Forecast and report-grounded assistant.

## Verification performed on this package
- ZIP integrity check passed.
- Data-cleaning pipeline completed: 340,249 raw order rows; 336,547 cleaned unique orders; 316,981 delivered non-test orders; 10,005 refund transactions; 8,691 cancelled orders; 900 test orders; 3,702 duplicate rows removed; zero duplicate conflicts and zero unknown customer/store/rider links.
- Metrics pipeline completed and regenerated all 12 answers.
- Experiment validation completed: 5,000 customer-level bootstrap iterations; Welch p-value approximately 1.66e-10.
- Automated tests: 4 passed.
- Python compilation passed for app, components, pages, source modules and tests.
- A live Streamlit browser render was not performed in this packaging environment.
- The SQL runner was not executed in this packaging environment because DuckDB is not installed there. DuckDB is listed in requirements.txt; run `python -m src.run_sql` after installing requirements if SQL execution is required.

## Run locally (macOS)
```bash
cd NIGHTOWL_FINAL_SUBMISSION
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.data_cleaning
python -m src.metrics
python -m src.experiment_validation
python -m pytest -q
streamlit run app.py
```
Open the local URL printed by Streamlit (normally http://localhost:8501).

## Important submission steps outside this ZIP
This archive cannot itself create a public GitHub repository or hosted dashboard URL. Upload the extracted project to a public GitHub repository, then deploy that repository using Streamlit Community Cloud (or the platform specified by the competition). Set the app entry point to `app.py`. Add the resulting public repository URL and live dashboard URL to the competition form.

## Honest limitations to disclose
- Contribution is a modelled estimate using the supplied cost sheet, not audited operating profit.
- The free-delivery result is behavioural lift, not proof of incremental profit.
- Novelty/persistence cannot be established from the available experiment summary alone.
- The AI Assistant is deterministic and report-grounded, not a live generative LLM.
- Dashboard pages are focused views; not every competition-suggested cross-filter/drill-down is implemented.
