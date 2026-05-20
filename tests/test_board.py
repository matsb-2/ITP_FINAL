"""Unit tests for MiniBoard and BigBoard."""

from __future__ import annotations

import unittest

from src.board import BigBoard, MiniBoard
from src.config import EMPTY, O_SYMBOL, X_SYMBOL


class MiniBoardTests(unittest.TestCase):
    def test_initial_state_is_empty(self) -> None:
        m = MiniBoard()
        self.assertEqual(m.winner, EMPTY)
        self.assertFalse(m.is_full())
        self.assertFalse(m.is_finished())

    def test_place_marks_cell(self) -> None:
        m = MiniBoard()
        self.assertTrue(m.place(0, 0, X_SYMBOL))
        self.assertEqual(m.grid[0][0], X_SYMBOL)

    def test_cannot_overwrite_cell(self) -> None:
        m = MiniBoard()
        m.place(1, 1, X_SYMBOL)
        self.assertFalse(m.place(1, 1, O_SYMBOL))

    def test_row_win_detection(self) -> None:
        m = MiniBoard()
        m.place(0, 0, X_SYMBOL)
        m.place(0, 1, X_SYMBOL)
        m.place(0, 2, X_SYMBOL)
        self.assertEqual(m.winner, X_SYMBOL)
        self.assertTrue(m.is_finished())

    def test_column_win_detection(self) -> None:
        m = MiniBoard()
        m.place(0, 2, O_SYMBOL)
        m.place(1, 2, O_SYMBOL)
        m.place(2, 2, O_SYMBOL)
        self.assertEqual(m.winner, O_SYMBOL)

    def test_diagonal_win_detection(self) -> None:
        m = MiniBoard()
        m.place(0, 0, X_SYMBOL)
        m.place(1, 1, X_SYMBOL)
        m.place(2, 2, X_SYMBOL)
        self.assertEqual(m.winner, X_SYMBOL)

    def test_draw_state(self) -> None:
        m = MiniBoard()
        moves = [
            (0, 0, X_SYMBOL), (0, 1, O_SYMBOL), (0, 2, X_SYMBOL),
            (1, 0, X_SYMBOL), (1, 1, X_SYMBOL), (1, 2, O_SYMBOL),
            (2, 0, O_SYMBOL), (2, 1, X_SYMBOL), (2, 2, O_SYMBOL),
        ]
        for r, c, s in moves:
            m.place(r, c, s)
        self.assertEqual(m.winner, EMPTY)
        self.assertTrue(m.is_full())
        self.assertTrue(m.is_finished())


class BigBoardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.b = BigBoard()

    def test_initial_active_is_free(self) -> None:
        # Any mini-board may be played in
        self.assertEqual(len(self.b.get_active_boards()), 9)

    def test_first_move_sets_active_big(self) -> None:
        self.assertTrue(self.b.make_move(0, 0, 1, 2, X_SYMBOL))
        # Next player must play in mini-board (1, 2)
        self.assertEqual(self.b.get_active_boards(), [(1, 2)])

    def test_turn_alternates(self) -> None:
        self.assertEqual(self.b.current_symbol, X_SYMBOL)
        self.b.make_move(0, 0, 0, 0, X_SYMBOL)
        self.assertEqual(self.b.current_symbol, O_SYMBOL)

    def test_cannot_play_outside_forced_board(self) -> None:
        self.b.make_move(0, 0, 1, 1, X_SYMBOL)
        # Forced to (1, 1); trying anywhere else fails
        self.assertFalse(self.b.make_move(0, 0, 2, 2, O_SYMBOL))
        self.assertTrue(self.b.make_move(1, 1, 2, 2, O_SYMBOL))

    def test_free_choice_when_forced_board_finished(self) -> None:
        # Fill mini-board (1, 1) so it's complete (draw)
        mini = self.b.grid[1][1]
        moves = [
            (0, 0, X_SYMBOL), (0, 1, O_SYMBOL), (0, 2, X_SYMBOL),
            (1, 0, X_SYMBOL), (1, 1, X_SYMBOL), (1, 2, O_SYMBOL),
            (2, 0, O_SYMBOL), (2, 1, X_SYMBOL), (2, 2, O_SYMBOL),
        ]
        for r, c, s in moves:
            mini.place(r, c, s)
        # Make a move pointing to (1, 1) which is finished
        self.assertTrue(self.b.make_move(0, 0, 1, 1, X_SYMBOL))
        active = self.b.get_active_boards()
        self.assertNotIn((1, 1), active)
        self.assertGreater(len(active), 1)

    def test_meta_winner(self) -> None:
        # Force X to win top row of meta-board manually
        for c in range(3):
            mini = self.b.grid[0][c]
            for col in range(3):
                mini.place(0, col, X_SYMBOL)
            # mini.winner is now X
        self.assertEqual(self.b.check_meta_winner(), X_SYMBOL)

    def test_get_valid_moves_excludes_finished_boards(self) -> None:
        # Win mini-board (0, 0) for X
        for c in range(3):
            self.b.grid[0][0].place(0, c, X_SYMBOL)
        # Force the next move to (0, 0) — should redirect to free choice
        self.b.active_big = (0, 0)
        moves = self.b.get_valid_moves()
        # No move in (0, 0) should appear
        for br, bc, _, _ in moves:
            self.assertNotEqual((br, bc), (0, 0))

    def test_iter_valid_moves_is_generator(self) -> None:
        import types
        self.assertIsInstance(self.b.iter_valid_moves(), types.GeneratorType)
        self.assertEqual(
            self.b.get_valid_moves(),
            list(self.b.iter_valid_moves()),
        )


if __name__ == "__main__":
    unittest.main()
