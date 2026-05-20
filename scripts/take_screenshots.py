"""Render game scenes off-screen and save PNG screenshots."""

from __future__ import annotations

import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

# Make src importable when this script is run from the repo root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import (  # noqa: E402
    BIG_CELL,
    BOARD_OFFSET_X,
    BOARD_OFFSET_Y,
    SMALL_CELL,
    X_SYMBOL,
    O_SYMBOL,
    MODE_PVE,
    MODE_PVP,
)
from src.game import Game  # noqa: E402
from src.scenes import GameOverScene, MenuScene, PlayScene, SettingsScene  # noqa: E402

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "docs", "screenshots")
os.makedirs(OUT_DIR, exist_ok=True)


def save(name: str, surface: pygame.Surface) -> None:
    path = os.path.join(OUT_DIR, name)
    pygame.image.save(surface, path)
    print(f"  {path}  ({os.path.getsize(path)} bytes)")


def main() -> int:
    g = Game()

    # Menu
    g.current_scene = MenuScene(g)
    g.current_scene.update(0.016)
    g.current_scene.draw(g.screen)
    save("menu.png", g.screen)

    # Settings
    g.current_scene = SettingsScene(g)
    g.current_scene.update(0.016)
    g.current_scene.draw(g.screen)
    save("settings.png", g.screen)

    # Play scene: PvP with some moves
    g.settings["game_mode"] = MODE_PVP
    g.start_new_game()
    scene: PlayScene = g.current_scene  # type: ignore[assignment]

    def click(br: int, bc: int, sr: int, sc: int) -> None:
        cx = BOARD_OFFSET_X + bc * BIG_CELL + sc * SMALL_CELL + SMALL_CELL // 2
        cy = BOARD_OFFSET_Y + br * BIG_CELL + sr * SMALL_CELL + SMALL_CELL // 2
        ev = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"button": 1, "pos": (cx, cy)})
        scene.handle_event(ev)

    # Sequence of plausible moves
    moves = [
        (1, 1, 0, 0),  # X to (1,1) -> sends O to mini (0,0)
        (0, 0, 1, 1),  # O to (0,0)(1,1) -> sends X to (1,1)
        (1, 1, 2, 2),  # X to (1,1)(2,2) -> sends O to (2,2)
        (2, 2, 1, 1),  # O to (2,2)(1,1) -> sends X to (1,1)
        (1, 1, 1, 0),  # X
        (1, 0, 1, 1),  # O to (1,0)(1,1)
        (1, 1, 1, 2),  # X
        (1, 2, 1, 1),  # O to (1,2)(1,1)
    ]
    for m in moves:
        click(*m)

    g.current_scene.update(0.016)
    g.current_scene.draw(g.screen)
    save("play.png", g.screen)

    # Game-over scene with a winner
    g.end_game(scene.players[0])
    g.current_scene.update(0.016)
    g.current_scene.draw(g.screen)
    save("game_over.png", g.screen)

    pygame.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
