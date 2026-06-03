from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from steam_lab.api.routers.dataset import router as dataset_router
from steam_lab.config import DEFAULT_DB_PATH
from steam_lab.container import build_app_stack


@asynccontextmanager
async def lifespan(app: FastAPI):
    db_path = Path(os.environ.get("STEAM_LAB_DB", str(DEFAULT_DB_PATH)))
    app.state.stack = build_app_stack(db_path=db_path)
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Steam Lab (лаб. 2)",
        description=(
            "HTTP-обгортка над існуючим BLL: імпорт CSV, генерація датасету, статистика БД.\n\n"
            "Інтерактивна документація (Swagger): **/docs**, OpenAPI JSON: **/openapi.json**."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    @app.get("/health", tags=["service"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(dataset_router, prefix="/api", tags=["dataset"])
    return app


app = create_app()
