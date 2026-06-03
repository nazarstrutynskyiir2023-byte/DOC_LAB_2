from __future__ import annotations

import argparse
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from steam_lab.config import DEFAULT_CSV_PATH, DEFAULT_DB_PATH
from steam_lab.container import build_default_container


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Імпорт єдиного CSV у базу (ORM + репозиторії).")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV_PATH)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    args = parser.parse_args(argv)

    service = build_default_container(db_path=args.db)
    count = service.import_from_csv(Path(args.csv))
    print(f"Імпортовано рядків: {count}. База: {args.db.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
