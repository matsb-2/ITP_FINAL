"""Board classes for Ultimate Tic-Tac-Toe."""

from __future__ import annotations

from src.config import EMPTY, X_SYMBOL, O_SYMBOL


class MiniBoard:
    """A single 3×3 tic-tac-toe board."""

    WIN_LINES = [
        [(0, 0), (0, 1), (0, 2)],
        [(1, 0), (1, 1), (1, 2)],
        [(2, 0), (2, 1), (2, 2)],
        [(0, 0), (1, 0), (2, 0)],
        [(0, 1), (1, 1), (2, 1)],
        [(0, 2), (1, 2), (2, 2)],
        [(0, 0), (1, 1), (2, 2)],
        [(0, 2), (1, 1), (2, 0)],
    ]

    def __init__(self) -> None:
        self.grid: list[list[str]] = [[EMPTY] * 3 for _ in range(3)]
        self.winner: str = EMPTY

    def place(self, row: int, col: int, symbol: str) -> bool:
        """Place *symbol* at (row, col).  Returns True on success."""
        if self.winner or self.grid[row][col] != EMPTY:
            return False
        self.grid[row][col] = symbol
        w = self.check_winner()
        if w:
            self.winner = w
        return True

    def check_winner(self) -> str:
        for line in self.WIN_LINES:
            vals = [self.grid[r][c] for r, c in line]
            if vals[0] != EMPTY and vals[0] == vals[1] == vals[2]:
                return vals[0]
        return EMPTY

    def is_full(self) -> bool:
        return all(self.grid[r][c] != EMPTY for r in range(3) for c in range(3))

    def is_finished(self) -> bool:
        return bool(self.winner) or self.is_full()

    def reset(self) -> None:
        self.grid = [[EMPTY] * 3 for _ in range(3)]
        self.winner = EMPTY


class BigBoard:
    """The 3×3 meta-board whose cells are MiniBoards."""

    WIN_LINES = MiniBoard.WIN_LINES  # same patterns

    def __init__(self) -> None:
        self.grid: list[list[MiniBoard]] = [
            [MiniBoard() for _ in range(3)] for _ in range(3)
        ]
        self.active_big: tuple[int, int] | None = None  # forced mini-board
        self.winner: str = EMPTY
        self.current_symbol: str = X_SYMBOL

    # ---- queries ----

    def meta_cell(self, br: int, bc: int) -> str:
        """Return the symbol that has won the mini-board, or EMPTY."""
        return self.grid[br][bc].winner

    def check_meta_winner(self) -> str:
        for line in self.WIN_LINES:
            vals = [self.meta_cell(r, c) for r, c in line]
            if vals[0] != EMPTY and vals[0] == vals[1] == vals[2]:
                return vals[0]
        return EMPTY

    def is_meta_full(self) -> bool:
        return all(self.grid[r][c].is_finished() for r in range(3) for c in range(3))

    def is_finished(self) -> bool:
        return bool(self.winner) or self.is_meta_full()

    def get_valid_moves(self) -> list[tuple[int, int, int, int]]:
        """Return all (big_row, big_col, small_row, small_col) legal moves."""
        moves: list[tuple[int, int, int, int]] = []
        if self.is_finished():
            return moves

        boards_to_check: list[tuple[int, int]] = []
        if self.active_big is not None:
            abr, abc = self.active_big
            if not self.grid[abr][abc].is_finished():
                boards_to_check = [self.active_big]
            else:
                boards_to_check = [
                    (r, c)
                    for r in range(3)
                    for c in range(3)
                    if not self.grid[r][c].is_finished()
                ]
        else:
            boards_to_check = [
                (r, c)
                for r in range(3)
                for c in range(3)
                if not self.grid[r][c].is_finished()
            ]

        for br, bc in boards_to_check:
            mini = self.grid[br][bc]
            for sr in range(3):
                for sc in range(3):
                    if mini.grid[sr][sc] == EMPTY:
                        moves.append((br, bc, sr, sc))
        return moves

    def get_active_boards(self) -> list[tuple[int, int]]:
        """Return list of (br, bc) that the current player may play in."""
        if self.is_finished():
            return []
        if self.active_big is not None:
            abr, abc = self.active_big
            if not self.grid[abr][abc].is_finished():
                return [self.active_big]
        return [
            (r, c)
            for r in range(3)
            for c in range(3)
            if not self.grid[r][c].is_finished()
        ]

    # ---- mutations ----

    def make_move(self, br: int, bc: int, sr: int, sc: int, symbol: str) -> bool:
        """Attempt a move.  Returns True on success."""
        if self.is_finished():
            return False

        active_boards = self.get_active_boards()
        if (br, bc) not in active_boards:
            return False

        mini = self.grid[br][bc]
        if not mini.place(sr, sc, symbol):
            return False

        # Update meta winner
        w = self.check_meta_winner()
        if w:
            self.winner = w

        # Determine next forced board
        target = self.grid[sr][sc]
        if target.is_finished():
            self.active_big = None  # free choice
        else:
            self.active_big = (sr, sc)

        # Toggle turn
        self.current_symbol = O_SYMBOL if symbol == X_SYMBOL else X_SYMBOL
        return True

    def reset(self) -> None:
        for r in range(3):
            for c in range(3):
                self.grid[r][c].reset()
        self.active_big = None
        self.winner = EMPTY
        self.current_symbol = X_SYMBOL
