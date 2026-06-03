from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class SteamDatasetRow:
    """Один рядок єдиного CSV: користувач, гра, сесія та знімок прогресу (session record)."""

    user_username: str
    user_email: str
    password_hash: str
    user_role: str
    game_title: str
    game_genre: str
    game_price: float
    game_status: str
    session_external_id: int
    session_start: datetime | None
    session_end: datetime | None
    session_progress: float
    session_state: str
    record_timestamp: datetime
    record_progress: float
    record_checkpoint: str

    @staticmethod
    def fieldnames() -> list[str]:
        return [
            "user_username",
            "user_email",
            "password_hash",
            "user_role",
            "game_title",
            "game_genre",
            "game_price",
            "game_status",
            "session_external_id",
            "session_start",
            "session_end",
            "session_progress",
            "session_state",
            "record_timestamp",
            "record_progress",
            "record_checkpoint",
        ]


def parse_datetime(value: str) -> datetime | None:
    value = value.strip()
    if not value:
        return None
    return datetime.fromisoformat(value)


def row_from_dict(data: dict[str, str]) -> SteamDatasetRow:
    return SteamDatasetRow(
        user_username=data["user_username"].strip(),
        user_email=data["user_email"].strip().lower(),
        password_hash=data["password_hash"].strip(),
        user_role=(data.get("user_role") or "user").strip().lower(),
        game_title=data["game_title"].strip(),
        game_genre=data["game_genre"].strip(),
        game_price=float(data["game_price"]),
        game_status=data["game_status"].strip(),
        session_external_id=int(data["session_external_id"]),
        session_start=parse_datetime(data.get("session_start", "") or ""),
        session_end=parse_datetime(data.get("session_end", "") or ""),
        session_progress=float(data["session_progress"]),
        session_state=data["session_state"].strip(),
        record_timestamp=parse_datetime(data["record_timestamp"]) or datetime.min,
        record_progress=float(data["record_progress"]),
        record_checkpoint=(data.get("record_checkpoint") or "").strip(),
    )
