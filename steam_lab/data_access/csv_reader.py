from __future__ import annotations

import csv
from pathlib import Path
from typing import Protocol

from steam_lab.dto.csv_dataset import SteamDatasetRow, row_from_dict


class ICsvSteamDatasetReader(Protocol):
    def read_all(self, path: Path) -> list[SteamDatasetRow]:
        ...


class CsvSteamDatasetReader:
    """Рівень доступу до даних: зчитування єдиного CSV-файлу з датасету."""

    def read_all(self, path: Path) -> list[SteamDatasetRow]:
        path = Path(path)
        with path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                raise ValueError("CSV без заголовка")
            missing = set(SteamDatasetRow.fieldnames()) - set(reader.fieldnames)
            if missing:
                raise ValueError(f"У CSV бракує колонок: {sorted(missing)}")
            return [row_from_dict(dict(r)) for r in reader]
