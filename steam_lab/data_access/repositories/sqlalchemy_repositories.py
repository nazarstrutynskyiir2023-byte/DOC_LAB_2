from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from steam_lab.data_access.models import GameORM, GameSessionORM, SessionRecordORM, UserORM
from steam_lab.data_access.models import GameStatus, SessionState, UserRole


class SqlAlchemyUserRepository:
    def ensure_user(
        self,
        db: Session,
        *,
        username: str,
        email: str,
        password_hash: str,
        role: UserRole,
    ) -> UserORM:
        existing = db.scalar(select(UserORM).where(UserORM.email == email))
        if existing is not None:
            changed = False
            if existing.username != username:
                existing.username = username
                changed = True
            if existing.password_hash != password_hash:
                existing.password_hash = password_hash
                changed = True
            if existing.role != role:
                existing.role = role
                changed = True
            if changed:
                db.add(existing)
            return existing
        user = UserORM(username=username, email=email, password_hash=password_hash, role=role)
        db.add(user)
        db.flush()
        return user


class SqlAlchemyGameRepository:
    def ensure_game(
        self,
        db: Session,
        *,
        title: str,
        genre: str,
        price: float,
        status: GameStatus,
    ) -> GameORM:
        existing = db.scalar(select(GameORM).where(GameORM.title == title))
        if existing is not None:
            if existing.genre != genre:
                existing.genre = genre
            if existing.price != price:
                existing.price = price
            if existing.status != status:
                existing.status = status
            db.add(existing)
            return existing
        game = GameORM(title=title, genre=genre, price=price, status=status)
        db.add(game)
        db.flush()
        return game


class SqlAlchemyGameSessionRepository:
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
        existing = db.scalar(
            select(GameSessionORM).where(
                GameSessionORM.user_id == user.id,
                GameSessionORM.game_id == game.id,
                GameSessionORM.external_session_id == external_session_id,
            )
        )
        if existing is not None:
            if start_time is not None and (existing.start_time is None or start_time < existing.start_time):
                existing.start_time = start_time
            if end_time is not None and (existing.end_time is None or end_time > existing.end_time):
                existing.end_time = end_time
            if progress > (existing.progress or 0):
                existing.progress = progress
            existing.state = state
            db.add(existing)
            return existing
        session_row = GameSessionORM(
            user_id=user.id,
            game_id=game.id,
            external_session_id=external_session_id,
            start_time=start_time,
            end_time=end_time,
            progress=progress,
            state=state,
        )
        db.add(session_row)
        db.flush()
        return session_row

    def append_session_record(
        self,
        db: Session,
        *,
        session: GameSessionORM,
        timestamp,
        progress: float,
        checkpoint: str,
    ) -> SessionRecordORM:
        record = SessionRecordORM(session_id=session.id, timestamp=timestamp, progress=progress, checkpoint=checkpoint)
        db.add(record)
        db.flush()
        return record
