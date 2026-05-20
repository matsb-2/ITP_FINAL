"""Reusable UI widgets (buttons, labels, color swatch)."""

from __future__ import annotations

from typing import Callable

import pygame


class Button:
    """A simple clickable rectangular button."""

    def __init__(
        self,
        rect: tuple[int, int, int, int],
        text: str,
        font: pygame.font.Font,
        on_click: Callable[[], None],
        bg: tuple[int, int, int] = (70, 70, 100),
        bg_hover: tuple[int, int, int] = (110, 110, 160),
        fg: tuple[int, int, int] = (255, 255, 255),
        border_radius: int = 8,
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.on_click = on_click
        self.bg = bg
        self.bg_hover = bg_hover
        self.fg = fg
        self.border_radius = border_radius
        self.hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        color = self.bg_hover if self.hovered else self.bg
        pygame.draw.rect(surface, color, self.rect, border_radius=self.border_radius)
        text_surf = self.font.render(self.text, True, self.fg)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


class ColorSwatch:
    """A small clickable square that selects a color."""

    def __init__(
        self,
        rect: tuple[int, int, int, int],
        color: tuple[int, int, int],
        on_click: Callable[[tuple[int, int, int]], None],
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.color = color
        self.on_click = on_click
        self.selected = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click(self.color)
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.color, self.rect, border_radius=6)
        border_color = (255, 255, 255) if self.selected else (40, 40, 60)
        border_width = 3 if self.selected else 1
        pygame.draw.rect(
            surface, border_color, self.rect, width=border_width, border_radius=6
        )


def draw_text(
    surface: pygame.Surface,
    text: str,
    pos: tuple[int, int],
    font: pygame.font.Font,
    color: tuple[int, int, int] = (255, 255, 255),
    center: bool = False,
) -> pygame.Rect:
    """Draw text at a position.  If *center* is True, *pos* is the centre."""
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surface.blit(surf, rect)
    return rect
