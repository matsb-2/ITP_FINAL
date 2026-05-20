"""Load / save settings and high-scores as JSON, with error handling."""

import json
import os
from typing import Any

from src.config import (
    DATA_DIR,
    DEFAULT_GRID_COLOR,
    DEFAULT_O_COLOR,
    DEFAULT_X_COLOR,
    HIGHSCORES_FILE,
    SETTINGS_FILE,
)

# ---------------------- helpers ----------------------

def _ensure_data_dir() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)


def _load_json(path: str) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, PermissionError, OSError):
        return None


def _save_json(path: str, data: Any) -> None:
    _ensure_data_dir()
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except (PermissionError, OSError) as exc:
        print(f"[persistence] Could not write {path}: {exc}")

# ---------------------- settings ----------------------

DEFAULT_SETTINGS: dict[str, Any] = {
    "x_color": list(DEFAULT_X_COLOR),
    "o_color": list(DEFAULT_O_COLOR),
    "grid_color": list(DEFAULT_GRID_COLOR),
    "music_on": True,
    "sfx_on": True,
    "player1_name": "Player 1",
    "player2_name": "Player 2",
    "game_mode": "pvp",
}


def load_settings() -> dict[str, Any]:
    data = _load_json(SETTINGS_FILE)
    if not isinstance(data, dict):
        return dict(DEFAULT_SETTINGS)
    merged = dict(DEFAULT_SETTINGS)
    merged.update(data)
    return merged


def save_settings(settings: dict[str, Any]) -> None:
    _save_json(SETTINGS_FILE, settings)

# ---------------------- high-scores ----------------------

def load_highscores() -> list[dict[str, Any]]:
    data = _load_json(HIGHSCORES_FILE)
    if not isinstance(data, list):
        return []
    return data


def save_highscores(scores: list[dict[str, Any]]) -> None:
    _save_json(HIGHSCORES_FILE, scores)


def add_highscore(winner_name: str, loser_name: str, mode: str) -> list[dict[str, Any]]:
    scores = load_highscores()
    scores.append({
        "winner": winner_name,
        "loser": loser_name,
        "mode": mode,
    })
    scores = scores[-50:]  # keep last 50
    save_highscores(scores)
    return scores
