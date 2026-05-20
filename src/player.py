"""Player classes — demonstrates inheritance and polymorphism."""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

from src.config import X_SYMBOL, O_SYMBOL

if TYPE_CHECKING:
    from src.board import BigBoard


class Player:
    """Human player."""

    def __init__(self, name: str, symbol: str, color: tuple[int, int, int]) -> None:
        self.name = name
        self.symbol = symbol
        self.color = color

    def is_human(self) -> bool:
        return True

    def get_move(self, board: BigBoard) -> tuple[int, int, int, int] | None:
        """Human moves are handled by the UI, so this returns None."""
        return None

    def __repr__(self) -> str:
        return f"Player({self.name!r}, {self.symbol!r})"


class AIPlayer(Player):
    """Simple AI opponent — overrides ``get_move`` (polymorphism)."""

    def __init__(self, name: str, symbol: str, color: tuple[int, int, int]) -> None:
        super().__init__(name, symbol, color)

    def is_human(self) -> bool:
        return False

    def get_move(self, board: BigBoard) -> tuple[int, int, int, int] | None:
        """Pick a random valid move using a simple heuristic.

        Returns (big_row, big_col, small_row, small_col) or None if no move.
        """
        valid = board.get_valid_moves()
        if not valid:
            return None

        # Heuristic: prefer center, then corners, then edges
        priority: list[tuple[int, int, int, int]] = []
        center_moves: list[tuple[int, int, int, int]] = []
        corner_moves: list[tuple[int, int, int, int]] = []
        other_moves: list[tuple[int, int, int, int]] = []

        for move in valid:
            _, _, sr, sc = move
            if (sr, sc) == (1, 1):
                center_moves.append(move)
            elif (sr, sc) in {(0, 0), (0, 2), (2, 0), (2, 2)}:
                corner_moves.append(move)
            else:
                other_moves.append(move)

        # Check for winning moves first
        opp_symbol = O_SYMBOL if self.symbol == X_SYMBOL else X_SYMBOL
        for move in valid:
            br, bc, sr, sc = move
            mini = board.grid[br][bc]
            mini.grid[sr][sc] = self.symbol
            if mini.check_winner() == self.symbol:
                mini.grid[sr][sc] = ""
                return move
            mini.grid[sr][sc] = ""

        # Block opponent winning moves
        for move in valid:
            br, bc, sr, sc = move
            mini = board.grid[br][bc]
            mini.grid[sr][sc] = opp_symbol
            if mini.check_winner() == opp_symbol:
                mini.grid[sr][sc] = ""
                return move
            mini.grid[sr][sc] = ""

        priority = center_moves + corner_moves + other_moves
        if priority:
            return random.choice(priority[:max(1, len(priority) // 2)])
        return random.choice(valid)

    def __repr__(self) -> str:
        return f"AIPlayer({self.name!r}, {self.symbol!r})"
