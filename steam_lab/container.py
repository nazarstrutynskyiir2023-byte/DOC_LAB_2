from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sqlalchemy.orm import sessionmaker

from steam_lab.business.csv_import_service import SteamCsvDatasetImportService
from steam_lab.config import DEFAULT_DB_PATH
from steam_lab.data_access.csv_reader import CsvSteamDatasetReader
from steam_lab.data_access.database import create_engine_and_session, init_db
from steam_lab.data_access.repositories.sqlalchemy_repositories import (
    SqlAlchemyGameRepository,
    SqlAlchemyGameSessionRepository,
    SqlAlchemyUserRepository,
)


@dataclass(frozen=True, slots=True)
class SteamLabStack:
    import_service: SteamCsvDatasetImportService
    session_factory: sessionmaker


def build_app_stack(*, db_path: Path | None = None) -> SteamLabStack:
    """Композиція залежностей (інверсія управління): сервіс + sessionmaker для read-only API."""
    path = db_path or DEFAULT_DB_PATH
    engine, session_factory = create_engine_and_session(path)
    init_db(engine)

    service = SteamCsvDatasetImportService(
        session_factory=session_factory,
        csv_reader=CsvSteamDatasetReader(),
        users=SqlAlchemyUserRepository(),
        games=SqlAlchemyGameRepository(),
        sessions=SqlAlchemyGameSessionRepository(),
        presentation=None,
    )
    return SteamLabStack(import_service=service, session_factory=session_factory)


def build_default_container(*, db_path: Path | None = None) -> SteamCsvDatasetImportService:
    """Зворотна сумісність для CLI: лише сервіс імпорту."""
    return build_app_stack(db_path=db_path).import_service
