from pathlib import Path
import duckdb

root = Path(__file__).resolve().parent.parent
con = duckdb.connect(":memory:")
statements = [x.strip() for x in (root / "reports/nightowl_queries.sql").read_text().split(";") if x.strip()]

question = 0
for statement in statements:
    if "CREATE OR REPLACE VIEW" in statement.upper():
        con.execute(statement)
        continue
    question += 1
    result = con.execute(statement)
    print("\n" + "=" * 60)
    print("QUESTION", question)
    print(result.df().to_string(index=False))

con.close()
print("\nAll SQL queries completed.")
