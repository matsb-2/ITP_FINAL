"""Game-over scene — shows winner and links to high-scores."""

from __future__ import annotations

import pygame

from src.config import (
    BG_COLOR,
    PANEL_COLOR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from src.persistence import load_highscores
from src.scenes.base import Scene
from src.ui import Button, draw_text


class GameOverScene(Scene):
    def __init__(self, game, winner_name: str | None) -> None:
        super().__init__(game)
        self.winner_name = winner_name  # None means draw
        self.font_title = pygame.font.SysFont("Arial", 48, bold=True)
        self.font = pygame.font.SysFont("Arial", 22)
        self.font_small = pygame.font.SysFont("Arial", 18)
        self.font_btn = pygame.font.SysFont("Arial", 24, bold=True)

        cx = WINDOW_WIDTH // 2
        self.buttons = [
            Button((cx - 220, WINDOW_HEIGHT - 130, 200, 60), "Play Again",
                   self.font_btn, self._play_again,
                   bg=(50, 110, 80), bg_hover=(70, 150, 110)),
            Button((cx + 20, WINDOW_HEIGHT - 130, 200, 60), "Main Menu",
                   self.font_btn, self._main_menu,
                   bg=(60, 80, 110), bg_hover=(90, 120, 160)),
        ]

    # ---- handlers ----

    def _play_again(self) -> None:
        self.game.start_new_game()

    def _main_menu(self) -> None:
        self.game.go_to_menu()

    # ---- scene API ----

    def handle_event(self, event: pygame.event.Event) -> None:
        for b in self.buttons:
            b.handle_event(event)
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._play_again()
            elif event.key == pygame.K_ESCAPE:
                self._main_menu()

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(BG_COLOR)
        panel = pygame.Rect(60, 60, WINDOW_WIDTH - 120, WINDOW_HEIGHT - 120)
        pygame.draw.rect(surface, PANEL_COLOR, panel, border_radius=20)

        if self.winner_name:
            headline = f"{self.winner_name} wins!"
            color = (255, 234, 100)
        else:
            headline = "It's a draw."
            color = (200, 200, 220)

        draw_text(surface, headline, (WINDOW_WIDTH // 2, 150),
                  self.font_title, color=color, center=True)

        # High-scores list
        draw_text(surface, "Recent results:", (WINDOW_WIDTH // 2, 230),
                  self.font, color=(220, 220, 230), center=True)

        scores = list(reversed(load_highscores()))[:10]
        if not scores:
            draw_text(surface, "(no games recorded yet)",
                      (WINDOW_WIDTH // 2, 270), self.font_small,
                      color=(160, 160, 180), center=True)
        else:
            y = 270
            for s in scores:
                line = f"{s.get('winner', '?')}  beat  {s.get('loser', '?')}   ({s.get('mode', '?')})"
                draw_text(surface, line, (WINDOW_WIDTH // 2, y),
                          self.font_small, color=(200, 200, 220), center=True)
                y += 26

        for b in self.buttons:
            b.draw(surface)
