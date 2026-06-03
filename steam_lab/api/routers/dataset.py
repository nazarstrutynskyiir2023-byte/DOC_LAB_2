from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import func, select

from steam_lab.api.deps import get_stack
from steam_lab.api.schemas import DbStats, GenerateCsvBody, GenerateCsvResult, ImportPathBody, ImportResult
from steam_lab.config import DEFAULT_DB_PATH, PACKAGE_ROOT
from steam_lab.container import SteamLabStack
from steam_lab.data_access.database import session_scope
from steam_lab.data_access.models import GameORM, GameSessionORM, SessionRecordORM, UserORM
from steam_lab.tools.generate_csv import SteamCsvDatasetGenerator

router = APIRouter()


def _resolve_project_csv_path(raw: str) -> Path:
    p = Path(raw.strip())
    if not p.is_absolute():
        p = (PACKAGE_ROOT / p).resolve()
    else:
        p = p.resolve()
    root = PACKAGE_ROOT.resolve()
    try:
        p.relative_to(root)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="csv_path має бути всередині кореневої папки проєкту") from exc
    if p.suffix.lower() != ".csv":
        raise HTTPException(status_code=400, detail="Очікується файл .csv")
    if not p.is_file():
        raise HTTPException(status_code=404, detail="Файл CSV не знайдено")
    return p


@router.get("/dataset/stats", response_model=DbStats)
def dataset_stats(stack: Annotated[SteamLabStack, Depends(get_stack)]) -> DbStats:
    with session_scope(stack.session_factory) as db:
        users = int(db.scalar(select(func.count()).select_from(UserORM)) or 0)
        games = int(db.scalar(select(func.count()).select_from(GameORM)) or 0)
        sessions = int(db.scalar(select(func.count()).select_from(GameSessionORM)) or 0)
        records = int(db.scalar(select(func.count()).select_from(SessionRecordORM)) or 0)
    return DbStats(users=users, games=games, game_sessions=sessions, session_records=records)


@router.post("/dataset/import-path", response_model=ImportResult)
def import_dataset_from_path(
    body: ImportPathBody,
    stack: Annotated[SteamLabStack, Depends(get_stack)],
) -> ImportResult:
    csv_path = _resolve_project_csv_path(body.csv_path)
    count = stack.import_service.import_from_csv(csv_path)
    return ImportResult(rows_imported=count)


@router.post("/dataset/import-file", response_model=ImportResult)
async def import_dataset_from_upload(
    stack: Annotated[SteamLabStack, Depends(get_stack)],
    file: UploadFile = File(..., description="CSV з колонками згідно з DTO SteamDatasetRow"),
) -> ImportResult:
    name = (file.filename or "").lower()
    if not name.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Очікується файл з розширенням .csv")

    payload = await file.read()
    tmp_dir = Path(tempfile.mkdtemp(prefix="steam_lab_upload_"))
    tmp_path = tmp_dir / "upload.csv"
    try:
        tmp_path.write_bytes(payload)
        count = stack.import_service.import_from_csv(tmp_path)
    finally:
        tmp_path.unlink(missing_ok=True)
        try:
            tmp_dir.rmdir()
        except OSError:
            pass
    return ImportResult(rows_imported=count)


@router.post("/dataset/generate-csv", response_model=GenerateCsvResult)
def generate_csv_dataset(body: GenerateCsvBody) -> GenerateCsvResult:
    out = PACKAGE_ROOT / "data" / f"generated_{uuid4().hex[:12]}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    SteamCsvDatasetGenerator(seed=42).write_file(out, body.rows)
    return GenerateCsvResult(path=str(out.resolve()), rows=body.rows)


@router.get("/dataset/db-path")
def dataset_db_path() -> dict[str, str]:
    return {"db_path": str(Path(os.environ.get("STEAM_LAB_DB", str(DEFAULT_DB_PATH))).resolve())}
