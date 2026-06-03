from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class GameStatus(str, enum.Enum):
    INSTALLED = "Installed"
    RUNNING = "Running"
    PAUSED = "Paused"
    CLOSED = "Closed"


class SessionState(str, enum.Enum):
    ACTIVE = "Active"
    PAUSED = "Paused"
    FINISHED = "Finished"


class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"


class UserORM(Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email", name="uq_users_email"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole, native_enum=False), nullable=False, default=UserRole.USER)

    sessions: Mapped[list[GameSessionORM]] = relationship(back_populates="user")


class GameORM(Base):
    __tablename__ = "games"
    __table_args__ = (UniqueConstraint("title", name="uq_games_title"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    genre: Mapped[str] = mapped_column(String(128), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[GameStatus] = mapped_column(Enum(GameStatus, native_enum=False), nullable=False, default=GameStatus.INSTALLED)

    sessions: Mapped[list[GameSessionORM]] = relationship(back_populates="game")


class GameSessionORM(Base):
    __tablename__ = "game_sessions"
    __table_args__ = (
        UniqueConstraint("user_id", "game_id", "external_session_id", name="uq_session_per_user_game_ext"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), nullable=False, index=True)
    external_session_id: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    end_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    progress: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    state: Mapped[SessionState] = mapped_column(Enum(SessionState, native_enum=False), nullable=False, default=SessionState.ACTIVE)

    user: Mapped[UserORM] = relationship(back_populates="sessions")
    game: Mapped[GameORM] = relationship(back_populates="sessions")
    records: Mapped[list[SessionRecordORM]] = relationship(
        back_populates="session", cascade="all, delete-orphan", order_by="SessionRecordORM.timestamp"
    )


class SessionRecordORM(Base):
    __tablename__ = "session_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("game_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    progress: Mapped[float] = mapped_column(Float, nullable=False)
    checkpoint: Mapped[str] = mapped_column(String(512), nullable=False, default="")

    session: Mapped[GameSessionORM] = relationship(back_populates="records")
