from __future__ import annotations

from pathlib import Path

from sqlalchemy.orm import Session, sessionmaker

from steam_lab.data_access.csv_reader import ICsvSteamDatasetReader
from steam_lab.data_access.database import session_scope
from steam_lab.data_access.models import GameStatus, SessionState, UserRole
from steam_lab.data_access.repositories.interfaces import IGameRepository, IGameSessionRepository, IUserRepository
from steam_lab.dto.csv_dataset import SteamDatasetRow
from steam_lab.presentation.ports import ISteamDatasetImportPresentationPort


class SteamCsvDatasetImportService:
    """
    Бізнес-логіка: зчитування датасету через DAL, перетворення значень,
    коректне збереження у пов’язаних таблицях через репозиторії (інтерфейси).
    """

    def __init__(
        self,
        *,
        session_factory: sessionmaker,
        csv_reader: ICsvSteamDatasetReader,
        users: IUserRepository,
        games: IGameRepository,
        sessions: IGameSessionRepository,
        presentation: ISteamDatasetImportPresentationPort | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._csv_reader = csv_reader
        self._users = users
        self._games = games
        self._sessions = sessions
        self._presentation = presentation

    def import_from_csv(self, csv_path: Path) -> int:
        rows = self._csv_reader.read_all(Path(csv_path))
        if len(rows) < 1000:
            raise ValueError("Очікується не менше 1000 рядків даних у CSV згідно з умовою лабораторної.")

        processed = 0
        with session_scope(self._session_factory) as db:
            for row in rows:
                self._import_single_row(db, row)
                processed += 1

        if self._presentation is not None:
            self._presentation.notify_import_finished(processed, Path(csv_path))
        return processed

    def _import_single_row(self, db: Session, row: SteamDatasetRow) -> None:
        role = self._parse_user_role(row.user_role)
        game_status = self._parse_game_status(row.game_status)
        session_state = self._parse_session_state(row.session_state)

        user = self._users.ensure_user(
            db,
            username=row.user_username,
            email=row.user_email,
            password_hash=row.password_hash,
            role=role,
        )
        game = self._games.ensure_game(
            db,
            title=row.game_title,
            genre=row.game_genre,
            price=row.game_price,
            status=game_status,
        )
        session = self._sessions.ensure_session(
            db,
            user=user,
            game=game,
            external_session_id=row.session_external_id,
            start_time=row.session_start,
            end_time=row.session_end,
            progress=row.session_progress,
            state=session_state,
        )
        self._sessions.append_session_record(
            db,
            session=session,
            timestamp=row.record_timestamp,
            progress=row.record_progress,
            checkpoint=row.record_checkpoint,
        )

    @staticmethod
    def _parse_user_role(raw: str) -> UserRole:
        if raw.strip().lower() == UserRole.ADMIN.value:
            return UserRole.ADMIN
        return UserRole.USER

    @staticmethod
    def _parse_game_status(raw: str) -> GameStatus:
        for m in GameStatus:
            if m.value == raw.strip():
                return m
        return GameStatus.INSTALLED

    @staticmethod
    def _parse_session_state(raw: str) -> SessionState:
        for m in SessionState:
            if m.value == raw.strip():
                return m
        return SessionState.ACTIVE
