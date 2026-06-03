from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PACKAGE_ROOT / "data" / "steam_lab.sqlite3"
DEFAULT_CSV_PATH = PACKAGE_ROOT / "data" / "steam_dataset.csv"
