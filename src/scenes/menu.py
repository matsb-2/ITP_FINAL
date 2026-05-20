"""Start menu scene."""

from __future__ import annotations

import pygame

from src.config import (
    BG_COLOR,
    MODE_PVE,
    MODE_PVP,
    PANEL_COLOR,
    TITLE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from src.scenes.base import Scene
from src.ui import Button, draw_text


class MenuScene(Scene):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.font_title = pygame.font.SysFont("Arial", 56, bold=True)
        self.font_sub = pygame.font.SysFont("Arial", 22)
        self.font_btn = pygame.font.SysFont("Arial", 26, bold=True)

        cx = WINDOW_WIDTH // 2
        w, h = 320, 60
        x = cx - w // 2
        y0 = 300
        gap = 80

        self.buttons = [
            Button((x, y0, w, h), "Two Players (PvP)", self.font_btn,
                   lambda: self._start_game(MODE_PVP)),
            Button((x, y0 + gap, w, h), "Play vs Computer", self.font_btn,
                   lambda: self._start_game(MODE_PVE)),
            Button((x, y0 + 2 * gap, w, h), "Settings", self.font_btn,
                   self._open_settings,
                   bg=(60, 80, 110), bg_hover=(90, 120, 160)),
            Button((x, y0 + 3 * gap, w, h), "Quit", self.font_btn,
                   self._quit, bg=(120, 50, 50), bg_hover=(160, 70, 70)),
        ]

    # --- handlers ---

    def _start_game(self, mode: str) -> None:
        self.game.settings["game_mode"] = mode
        self.game.start_new_game()

    def _open_settings(self) -> None:
        self.game.open_settings()

    def _quit(self) -> None:
        self.game.quit()

    # --- scene API ---

    def handle_event(self, event: pygame.event.Event) -> None:
        for b in self.buttons:
            b.handle_event(event)

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(BG_COLOR)
        # Decorative panel
        panel = pygame.Rect(60, 60, WINDOW_WIDTH - 120, WINDOW_HEIGHT - 120)
        pygame.draw.rect(surface, PANEL_COLOR, panel, border_radius=20)

        draw_text(surface, TITLE, (WINDOW_WIDTH // 2, 150),
                  self.font_title, color=(255, 234, 100), center=True)
        draw_text(surface, "Each cell of the big board is its own mini-board.",
                  (WINDOW_WIDTH // 2, 210), self.font_sub,
                  color=(220, 220, 230), center=True)
        draw_text(surface, "Your move sends the opponent to that mini-board.",
                  (WINDOW_WIDTH // 2, 240), self.font_sub,
                  color=(220, 220, 230), center=True)

        for b in self.buttons:
            b.draw(surface)

        draw_text(surface, "ITP Final Project · Team: Madi, Nurgalym, Alibi",
                  (WINDOW_WIDTH // 2, WINDOW_HEIGHT - 90),
                  self.font_sub, color=(160, 160, 180), center=True)
