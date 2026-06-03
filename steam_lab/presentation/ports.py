from __future__ import annotations

from pathlib import Path
from typing import Protocol


class IUserAuthPresentationPort(Protocol):
    """Майбутній UI/API для реєстрації та входу (без логіки на даному етапі)."""

    def show_login_prompt(self) -> None: ...

    def show_registration_prompt(self) -> None: ...


class IStorePresentationPort(Protocol):
    """Майбутній UI/API для магазину та кошика."""

    def show_game_search(self) -> None: ...

    def show_game_details(self, game_id: int) -> None: ...


class IGameSessionPresentationPort(Protocol):
    """Майбутній UI/API для запуску гри та сесії."""

    def show_library(self) -> None: ...

    def show_session_status(self, session_id: int) -> None: ...


class ISteamDatasetImportPresentationPort(Protocol):
    """Точка розширення для відображення результатів імпорту CSV (без реалізації)."""

    def notify_import_finished(self, rows_processed: int, csv_path: Path) -> None: ...
