"""Abstract base class for all scenes."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from src.game import Game


class Scene:
    """All scenes inherit from this and override the three methods."""

    def __init__(self, game: Game) -> None:
        self.game = game

    def handle_event(self, event: pygame.event.Event) -> None:
        """Process a single pygame event."""

    def update(self, dt: float) -> None:
        """Per-frame logic.  *dt* is seconds since last frame."""

    def draw(self, surface: pygame.Surface) -> None:
        """Render this scene to *surface*."""
