"""Main gameplay scene — renders boards, handles input, runs AI."""

from __future__ import annotations

import pygame

from src.board import BigBoard
from src.config import (
    BG_COLOR,
    BIG_CELL,
    BOARD_OFFSET_X,
    BOARD_OFFSET_Y,
    BOARD_SIZE,
    LINE_THICK,
    LINE_THIN,
    MODE_PVE,
    O_SYMBOL,
    PANEL_COLOR,
    SMALL_CELL,
    WINDOW_WIDTH,
    WON_OVERLAY_ALPHA,
    X_SYMBOL,
)
from src.player import AIPlayer, Player
from src.scenes.base import Scene
from src.ui import draw_text


class PlayScene(Scene):
    AI_DELAY_MS = 450  # cosmetic pause before AI moves

    def __init__(self, game) -> None:
        super().__init__(game)
        self.font_top = pygame.font.SysFont("Arial", 22, bold=True)
        self.font_info = pygame.font.SysFont("Arial", 18)
        self.font_x_o = pygame.font.SysFont("Arial", 60, bold=True)
        self.font_big_x_o = pygame.font.SysFont("Arial", 180, bold=True)

        self.board = BigBoard()
        self.players = self._make_players()
        self.symbol_to_player: dict[str, Player] = {
            p.symbol: p for p in self.players
        }
        self._ai_pending_at: int | None = None  # ms timestamp

    # ---------- setup ----------

    def _make_players(self) -> list[Player]:
        s = self.game.settings
        x_color = tuple(s.get("x_color"))
        o_color = tuple(s.get("o_color"))
        name1 = s.get("player1_name", "Player 1")
        name2 = s.get("player2_name", "Player 2")
        mode = s.get("game_mode")

        p1 = Player(name1, X_SYMBOL, x_color)
        if mode == MODE_PVE:
            p2 = AIPlayer("Computer", O_SYMBOL, o_color)
        else:
            p2 = Player(name2, O_SYMBOL, o_color)
        return [p1, p2]

    # ---------- helpers ----------

    @property
    def current_player(self) -> Player:
        return self.symbol_to_player[self.board.current_symbol]

    def _board_to_screen(self, br: int, bc: int, sr: int, sc: int) -> pygame.Rect:
        x = BOARD_OFFSET_X + bc * BIG_CELL + sc * SMALL_CELL
        y = BOARD_OFFSET_Y + br * BIG_CELL + sr * SMALL_CELL
        return pygame.Rect(x, y, SMALL_CELL, SMALL_CELL)

    def _screen_to_board(self, pos: tuple[int, int]) -> tuple[int, int, int, int] | None:
        x, y = pos
        if not (BOARD_OFFSET_X <= x < BOARD_OFFSET_X + BOARD_SIZE):
            return None
        if not (BOARD_OFFSET_Y <= y < BOARD_OFFSET_Y + BOARD_SIZE):
            return None
        rx = x - BOARD_OFFSET_X
        ry = y - BOARD_OFFSET_Y
        bc, sub_x = divmod(rx, BIG_CELL)
        br, sub_y = divmod(ry, BIG_CELL)
        sc = sub_x // SMALL_CELL
        sr = sub_y // SMALL_CELL
        return int(br), int(bc), int(sr), int(sc)

    # ---------- input ----------

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.go_to_menu()
            return

        if self.board.is_finished():
            return

        if not self.current_player.is_human():
            return  # AI plays in update()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            cell = self._screen_to_board(event.pos)
            if cell is None:
                return
            br, bc, sr, sc = cell
            self._attempt_move(br, bc, sr, sc)

    def _attempt_move(self, br: int, bc: int, sr: int, sc: int) -> None:
        symbol = self.board.current_symbol
        ok = self.board.make_move(br, bc, sr, sc, symbol)
        if ok:
            self.game.audio.play_sfx("click")
            if self.board.winner:
                self.game.audio.play_sfx("win")
                self.game.end_game(self.symbol_to_player[self.board.winner])
            elif self.board.is_meta_full():
                self.game.audio.play_sfx("draw")
                self.game.end_game(None)
            else:
                if not self.current_player.is_human():
                    self._ai_pending_at = pygame.time.get_ticks() + self.AI_DELAY_MS

    # ---------- update ----------

    def update(self, dt: float) -> None:
        if self.board.is_finished():
            return
        if self.current_player.is_human():
            self._ai_pending_at = None
            return
        if self._ai_pending_at is None:
            self._ai_pending_at = pygame.time.get_ticks() + self.AI_DELAY_MS
            return
        if pygame.time.get_ticks() >= self._ai_pending_at:
            move = self.current_player.get_move(self.board)
            self._ai_pending_at = None
            if move is None:
                return
            br, bc, sr, sc = move
            self._attempt_move(br, bc, sr, sc)

    # ---------- drawing ----------

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(BG_COLOR)
        self._draw_header(surface)
        self._draw_active_highlight(surface)
        self._draw_marks(surface)
        self._draw_grid(surface)
        self._draw_mini_winners(surface)
        self._draw_footer(surface)

    def _draw_header(self, surface: pygame.Surface) -> None:
        top_panel = pygame.Rect(20, 20, WINDOW_WIDTH - 40, 60)
        pygame.draw.rect(surface, PANEL_COLOR, top_panel, border_radius=12)

        cur = self.current_player
        name_surf = self.font_top.render(f"{cur.name}  ({cur.symbol})", True, cur.color)
        name_rect = name_surf.get_rect(midleft=(40, 50))
        surface.blit(name_surf, name_rect)

        mode_label = "vs Computer" if self.game.settings.get("game_mode") == MODE_PVE else "PvP"
        info_surf = self.font_info.render(
            f"Mode: {mode_label}   \u00b7   ESC = menu", True, (200, 200, 220)
        )
        info_rect = info_surf.get_rect(midright=(WINDOW_WIDTH - 40, 50))
        surface.blit(info_surf, info_rect)

    def _draw_active_highlight(self, surface: pygame.Surface) -> None:
        active = self.board.get_active_boards()
        overlay = pygame.Surface((BIG_CELL, BIG_CELL), pygame.SRCALPHA)
        overlay.fill((255, 234, 100, 60))
        for br, bc in active:
            x = BOARD_OFFSET_X + bc * BIG_CELL
            y = BOARD_OFFSET_Y + br * BIG_CELL
            surface.blit(overlay, (x, y))

    def _draw_grid(self, surface: pygame.Surface) -> None:
        grid_color = tuple(self.game.settings.get("grid_color"))
        # Thin lines (mini-board cells)
        for i in range(1, 9):
            if i % 3 == 0:
                continue
            x = BOARD_OFFSET_X + i * SMALL_CELL
            y = BOARD_OFFSET_Y + i * SMALL_CELL
            pygame.draw.line(
                surface, grid_color,
                (x, BOARD_OFFSET_Y),
                (x, BOARD_OFFSET_Y + BOARD_SIZE),
                LINE_THIN,
            )
            pygame.draw.line(
                surface, grid_color,
                (BOARD_OFFSET_X, y),
                (BOARD_OFFSET_X + BOARD_SIZE, y),
                LINE_THIN,
            )
        # Thick lines (big-board borders)
        for i in range(0, 4):
            x = BOARD_OFFSET_X + i * BIG_CELL
            y = BOARD_OFFSET_Y + i * BIG_CELL
            pygame.draw.line(
                surface, grid_color,
                (x, BOARD_OFFSET_Y),
                (x, BOARD_OFFSET_Y + BOARD_SIZE),
                LINE_THICK,
            )
            pygame.draw.line(
                surface, grid_color,
                (BOARD_OFFSET_X, y),
                (BOARD_OFFSET_X + BOARD_SIZE, y),
                LINE_THICK,
            )

    def _draw_marks(self, surface: pygame.Surface) -> None:
        for br in range(3):
            for bc in range(3):
                mini = self.board.grid[br][bc]
                for sr in range(3):
                    for sc in range(3):
                        sym = mini.grid[sr][sc]
                        if not sym:
                            continue
                        rect = self._board_to_screen(br, bc, sr, sc)
                        color = self.symbol_to_player[sym].color
                        text_surf = self.font_x_o.render(sym, True, color)
                        text_rect = text_surf.get_rect(center=rect.center)
                        surface.blit(text_surf, text_rect)

    def _draw_mini_winners(self, surface: pygame.Surface) -> None:
        for br in range(3):
            for bc in range(3):
                mini = self.board.grid[br][bc]
                if not mini.winner:
                    continue
                x = BOARD_OFFSET_X + bc * BIG_CELL
                y = BOARD_OFFSET_Y + br * BIG_CELL
                overlay = pygame.Surface((BIG_CELL, BIG_CELL), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, WON_OVERLAY_ALPHA))
                surface.blit(overlay, (x, y))

                color = self.symbol_to_player[mini.winner].color
                text_surf = self.font_big_x_o.render(mini.winner, True, color)
                text_rect = text_surf.get_rect(center=(x + BIG_CELL // 2, y + BIG_CELL // 2))
                surface.blit(text_surf, text_rect)

    def _draw_footer(self, surface: pygame.Surface) -> None:
        active = self.board.get_active_boards()
        if len(active) == 1:
            msg = "You must play in the highlighted mini-board."
        elif len(active) > 1:
            msg = "Free choice — play in any highlighted mini-board."
        else:
            msg = "Game over."
        draw_text(
            surface, msg,
            (WINDOW_WIDTH // 2, BOARD_OFFSET_Y + BOARD_SIZE + 25),
            self.font_info, color=(200, 200, 220), center=True,
        )
