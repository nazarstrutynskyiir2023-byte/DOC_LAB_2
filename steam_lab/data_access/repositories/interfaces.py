from __future__ import annotations

from typing import Protocol

from sqlalchemy.orm import Session

from steam_lab.data_access.models import GameORM, GameSessionORM, SessionRecordORM, UserORM
from steam_lab.data_access.models import GameStatus, SessionState, UserRole


class IUserRepository(Protocol):
    def ensure_user(
        self,
        db: Session,
        *,
        username: str,
        email: str,
        password_hash: str,
        role: UserRole,
    ) -> UserORM:
        ...


class IGameRepository(Protocol):
    def ensure_game(
        self,
        db: Session,
        *,
        title: str,
        genre: str,
        price: float,
        status: GameStatus,
    ) -> GameORM:
        ...


class IGameSessionRepository(Protocol):
    def ensure_session(
        self,
        db: Session,
        *,
        user: UserORM,
        game: GameORM,
        external_session_id: int,
        start_time,
        end_time,
        progress: float,
        state: SessionState,
    ) -> GameSessionORM:
        ...

    def append_session_record(
        self,
        db: Session,
        *,
        session: GameSessionORM,
        timestamp,
        progress: float,
        checkpoint: str,
    ) -> SessionRecordORM:
        ...
