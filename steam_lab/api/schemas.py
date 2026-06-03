from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class ImportPathBody(BaseModel):
    """Імпорт CSV за шляхом на диску (лише всередині кореня проєкту)."""

    csv_path: str = Field(..., description="Шлях до .csv відносно кореня проєкту або абсолютний у межах проєкту")

    @field_validator("csv_path")
    @classmethod
    def strip_path(cls, v: str) -> str:
        return v.strip()


class GenerateCsvBody(BaseModel):
    rows: int = Field(1200, ge=1000, le=500_000, description="Кількість рядків (мінімум 1000 за умовою)")


class ImportResult(BaseModel):
    rows_imported: int


class GenerateCsvResult(BaseModel):
    path: str
    rows: int


class DbStats(BaseModel):
    users: int
    games: int
    game_sessions: int
    session_records: int
