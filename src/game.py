"""Top-level Game controller — owns the main loop and switches scenes."""

from __future__ import annotations

import sys
import os

import pygame

from src.audio import AudioManager
from src.config import (
    FPS,
    TITLE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from src.persistence import (
    add_highscore,
    load_settings,
    save_settings,
)
from src.player import Player
from src.scenes import (
    GameOverScene,
    MenuScene,
    PlayScene,
    Scene,
    SettingsScene,
)


class Game:
    """Encapsulates the main pygame loop and scene management."""

    def __init__(self) -> None:
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error as exc:
            print(f"[audio] mixer init failed ({exc}); running without sound.")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        self.settings = load_settings()
        self.audio = AudioManager(
            music_on=self.settings.get("music_on", True),
            sfx_on=self.settings.get("sfx_on", True),
        )
        self.audio.start_music()

        self.current_scene: Scene = MenuScene(self)

    # ---- scene transitions ----

    def go_to_menu(self) -> None:
        self.current_scene = MenuScene(self)

    def open_settings(self) -> None:
        self.current_scene = SettingsScene(self)

    def start_new_game(self) -> None:
        self.current_scene = PlayScene(self)

    def end_game(self, winner: Player | None) -> None:
        if winner is None:
            winner_name = None
            loser_name = None
        else:
            winner_name = winner.name
            # Identify loser via current scene's players
            scene = self.current_scene
            if isinstance(scene, PlayScene):
                loser = next(
                    (p for p in scene.players if p.symbol != winner.symbol),
                    None,
                )
                loser_name = loser.name if loser else "?"
            else:
                loser_name = "?"
            mode = self.settings.get("game_mode", "pvp")
            try:
                add_highscore(winner_name, loser_name, mode)
            except OSError as exc:
                print(f"[highscores] save failed: {exc}")
        self.current_scene = GameOverScene(self, winner_name)

    def save_settings_to_disk(self) -> None:
        try:
            save_settings(self.settings)
        except OSError as exc:
            print(f"[settings] save failed: {exc}")

    def quit(self) -> None:
        self.running = False

    # ---- main loop ----

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.current_scene.handle_event(event)
            self.current_scene.update(dt)
            self.current_scene.draw(self.screen)
            pygame.display.flip()

        # On shutdown, persist settings and clean up
        self.save_settings_to_disk()
        self.audio.stop_music()
        pygame.quit()


def main() -> int:
    # Headless safety net for CI / smoke tests
    if os.environ.get("ULTTT_HEADLESS"):
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    Game().run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
