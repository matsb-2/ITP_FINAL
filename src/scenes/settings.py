"""Settings scene — colors for X, O, grid + music/sfx toggles."""

from __future__ import annotations

import pygame

from src.config import (
    BG_COLOR,
    COLOR_PALETTE,
    PANEL_COLOR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from src.scenes.base import Scene
from src.ui import Button, ColorSwatch, draw_text


class SettingsScene(Scene):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.font_title = pygame.font.SysFont("Arial", 40, bold=True)
        self.font = pygame.font.SysFont("Arial", 22)
        self.font_btn = pygame.font.SysFont("Arial", 24, bold=True)

        self.swatches_x: list[ColorSwatch] = []
        self.swatches_o: list[ColorSwatch] = []
        self.swatches_grid: list[ColorSwatch] = []

        self._build_swatches()
        self._build_buttons()

    # ---- builders ----

    def _build_swatches(self) -> None:
        size = 40
        gap = 12
        n = len(COLOR_PALETTE)
        total_w = n * size + (n - 1) * gap
        start_x = (WINDOW_WIDTH - total_w) // 2

        rows = [
            ("x_color", 180, self.swatches_x),
            ("o_color", 290, self.swatches_o),
            ("grid_color", 400, self.swatches_grid),
        ]
        for key, y, target in rows:
            for i, color in enumerate(COLOR_PALETTE):
                x = start_x + i * (size + gap)
                sw = ColorSwatch((x, y, size, size), color,
                                 self._make_picker(key))
                target.append(sw)
        self._refresh_swatch_selected_state()

    def _build_buttons(self) -> None:
        cx = WINDOW_WIDTH // 2
        # Music toggle
        self.music_btn = Button(
            (cx - 220, 500, 200, 50), self._music_label(), self.font_btn,
            self._toggle_music, bg=(60, 80, 110), bg_hover=(90, 120, 160),
        )
        # SFX toggle
        self.sfx_btn = Button(
            (cx + 20, 500, 200, 50), self._sfx_label(), self.font_btn,
            self._toggle_sfx, bg=(60, 80, 110), bg_hover=(90, 120, 160),
        )
        # Back
        self.back_btn = Button(
            (cx - 100, 600, 200, 60), "Back", self.font_btn,
            self._save_and_back, bg=(50, 110, 80), bg_hover=(70, 150, 110),
        )

    # ---- helpers ----

    def _music_label(self) -> str:
        return f"Music: {'On' if self.game.settings.get('music_on', True) else 'Off'}"

    def _sfx_label(self) -> str:
        return f"SFX:   {'On' if self.game.settings.get('sfx_on', True) else 'Off'}"

    def _make_picker(self, key: str):
        def _picker(color: tuple[int, int, int]) -> None:
            self.game.settings[key] = list(color)
            self._refresh_swatch_selected_state()
        return _picker

    def _refresh_swatch_selected_state(self) -> None:
        mapping = [
            ("x_color", self.swatches_x),
            ("o_color", self.swatches_o),
            ("grid_color", self.swatches_grid),
        ]
        for key, swatches in mapping:
            current = tuple(self.game.settings.get(key, (0, 0, 0)))
            for sw in swatches:
                sw.selected = sw.color == current

    def _toggle_music(self) -> None:
        new = not self.game.settings.get("music_on", True)
        self.game.settings["music_on"] = new
        self.music_btn.text = self._music_label()
        self.game.audio.toggle_music(new)

    def _toggle_sfx(self) -> None:
        new = not self.game.settings.get("sfx_on", True)
        self.game.settings["sfx_on"] = new
        self.sfx_btn.text = self._sfx_label()
        self.game.audio.toggle_sfx(new)

    def _save_and_back(self) -> None:
        self.game.save_settings_to_disk()
        self.game.go_to_menu()

    # ---- scene API ----

    def handle_event(self, event: pygame.event.Event) -> None:
        for sw in self.swatches_x + self.swatches_o + self.swatches_grid:
            sw.handle_event(event)
        for btn in (self.music_btn, self.sfx_btn, self.back_btn):
            btn.handle_event(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._save_and_back()

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(BG_COLOR)
        panel = pygame.Rect(40, 40, WINDOW_WIDTH - 80, WINDOW_HEIGHT - 80)
        pygame.draw.rect(surface, PANEL_COLOR, panel, border_radius=20)

        draw_text(surface, "Settings",
                  (WINDOW_WIDTH // 2, 90), self.font_title,
                  color=(255, 234, 100), center=True)

        labels = [
            ("X color",    150, self.swatches_x),
            ("O color",    260, self.swatches_o),
            ("Grid color", 370, self.swatches_grid),
        ]
        for label, y, swatches in labels:
            draw_text(surface, label, (100, y), self.font, color=(220, 220, 230))
            for sw in swatches:
                sw.draw(surface)

        self.music_btn.draw(surface)
        self.sfx_btn.draw(surface)
        self.back_btn.draw(surface)

        draw_text(
            surface, "Press ESC or click Back to save and return.",
            (WINDOW_WIDTH // 2, WINDOW_HEIGHT - 70),
            self.font, color=(160, 160, 180), center=True,
        )
