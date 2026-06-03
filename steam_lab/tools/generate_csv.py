from __future__ import annotations

import argparse
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Прямий запуск `python steam_lab\tools\generate_csv.py`: додаємо корінь проєкту до sys.path
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from steam_lab.dto.csv_dataset import SteamDatasetRow


class SteamCsvDatasetGenerator:
    """Окремий модуль/клас для генерації єдиного CSV (запуск з командного рядка)."""

    _GENRES = ("RPG", "FPS", "Strategy", "Simulation", "Adventure", "Puzzle", "Racing", "Indie")
    _STATUSES = ("Installed", "Running", "Paused", "Closed")
    _SESSION_STATES = ("Active", "Paused", "Finished")
    _GAME_TITLES = (
        "Half-Life 2",
        "Portal 2",
        "Counter-Strike 2",
        "Dota 2",
        "Cyberpunk 2077",
        "The Witcher 3",
        "Elden Ring",
        "Red Dead Redemption 2",
        "Hades",
        "Stardew Valley",
        "Terraria",
        "Civilization VI",
        "Euro Truck Simulator 2",
        "Rust",
        "ARK: Survival Evolved",
        "Grand Theft Auto V",
        "Baldur's Gate 3",
        "Hollow Knight",
        "Slay the Spire",
        "Factorio",
        "Subnautica",
        "Valheim",
        "Among Us",
        "Fall Guys",
        "Rocket League",
        "Warframe",
        "Path of Exile",
        "Monster Hunter: World",
        "Sekiro: Shadows Die Twice",
        "Dark Souls III",
        "Resident Evil 4",
        "Metro Exodus",
        "DOOM Eternal",
        "Fallout 4",
        "Skyrim",
        "Mass Effect Legendary Edition",
        "Dragon Age: Inquisition",
        "Starfield",
        "No Man's Sky",
        "Dead Cells",
        "Cuphead",
        "Celeste",
        "Undertale",
        "Ori and the Blind Forest",
        "It Takes Two",
        "A Way Out",
        "Left 4 Dead 2",
        "Payday 2",
        "Borderlands 3",
        "Destiny 2",
        "Rainbow Six Siege",
    )

    def __init__(self, seed: int | None = 42) -> None:
        self._rng = random.Random(seed)

    def write_file(self, path: Path, rows: int) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        import csv

        fieldnames = SteamDatasetRow.fieldnames()
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for i in range(rows):
                writer.writerow(self._row_dict(i))
        return path

    def _row_dict(self, index: int) -> dict[str, str]:
        rng = self._rng
        user_idx = index // 40
        game_idx = index % 250
        session_ext = (index // 5) % 5000

        username = f"player_{user_idx}"
        email = f"player_{user_idx}@example.test"
        base = self._GAME_TITLES[game_idx % len(self._GAME_TITLES)]
        edition = game_idx // len(self._GAME_TITLES)
        title = base if edition == 0 else f"{base} (видання {edition + 1})"
        genre = rng.choice(self._GENRES)
        price = round(rng.uniform(0.99, 59.99), 2)
        game_status = rng.choice(self._STATUSES)

        base_start = datetime(2025, 1, 1) + timedelta(hours=index % 8000)
        record_time = base_start + timedelta(minutes=index % 120)
        session_end = record_time + timedelta(minutes=30) if index % 11 == 0 else ""
        session_state = rng.choice(self._SESSION_STATES)
        progress = min(100.0, (index % 97) + rng.random())
        record_progress = min(100.0, progress - rng.random() * 5)

        role = "admin" if user_idx == 0 and index % 200 == 0 else "user"

        return {
            "user_username": username,
            "user_email": email,
            "password_hash": f"sha256:mock:{user_idx}",
            "user_role": role,
            "game_title": title,
            "game_genre": genre,
            "game_price": f"{price}",
            "game_status": game_status,
            "session_external_id": str(session_ext),
            "session_start": base_start.isoformat(timespec="seconds"),
            "session_end": session_end and session_end.isoformat(timespec="seconds"),
            "session_progress": f"{progress:.4f}",
            "session_state": session_state,
            "record_timestamp": record_time.isoformat(timespec="seconds"),
            "record_progress": f"{record_progress:.4f}",
            "record_checkpoint": f"cp_{index % 50}_{session_ext}",
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Генерація CSV датасету Steam-lab (мінімум 1000 рядків).")
    parser.add_argument("--output", type=Path, default=None, help="Шлях до файлу CSV")
    parser.add_argument("--rows", type=int, default=1200, help="Кількість рядків (>=1000)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    if args.rows < 1000:
        raise SystemExit("Параметр --rows має бути не менше 1000.")

    out = args.output
    if out is None:
        from steam_lab.config import DEFAULT_CSV_PATH

        out = DEFAULT_CSV_PATH

    gen = SteamCsvDatasetGenerator(seed=args.seed)
    written = gen.write_file(out, args.rows)
    print(f"Записано {args.rows} рядків у {written.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
