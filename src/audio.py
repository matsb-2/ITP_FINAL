"""Sound and music manager — gracefully degrades if assets are missing."""

import os

import pygame

from src.config import SOUNDS_DIR


class AudioManager:
    """Handles background music and sound effects."""

    def __init__(self, music_on: bool = True, sfx_on: bool = True) -> None:
        self.music_on = music_on
        self.sfx_on = sfx_on
        self._sounds: dict[str, pygame.mixer.Sound | None] = {}
        self._music_loaded = False
        self._load_assets()

    # ---- internal ----

    def _load_sound(self, name: str) -> pygame.mixer.Sound | None:
        path = os.path.join(SOUNDS_DIR, name)
        try:
            return pygame.mixer.Sound(path)
        except (FileNotFoundError, pygame.error):
            return None

    def _load_assets(self) -> None:
        self._sounds["click"] = self._load_sound("click.wav")
        self._sounds["win"] = self._load_sound("win.wav")
        self._sounds["draw"] = self._load_sound("draw.wav")
        bgm_path = os.path.join(SOUNDS_DIR, "bgm.ogg")
        if os.path.isfile(bgm_path):
            try:
                pygame.mixer.music.load(bgm_path)
                self._music_loaded = True
            except pygame.error:
                self._music_loaded = False

    # ---- public API ----

    def play_sfx(self, name: str) -> None:
        if not self.sfx_on:
            return
        sound = self._sounds.get(name)
        if sound is not None:
            sound.play()

    def start_music(self) -> None:
        if self.music_on and self._music_loaded:
            try:
                pygame.mixer.music.play(-1)
            except pygame.error:
                pass

    def stop_music(self) -> None:
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass

    def toggle_music(self, on: bool) -> None:
        self.music_on = on
        if on:
            self.start_music()
        else:
            self.stop_music()

    def toggle_sfx(self, on: bool) -> None:
        self.sfx_on = on
