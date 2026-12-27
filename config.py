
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
