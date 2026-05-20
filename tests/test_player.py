"""Tests for Player and AIPlayer (polymorphism)."""

from __future__ import annotations

import unittest

from src.board import BigBoard
from src.config import O_SYMBOL, X_SYMBOL
from src.player import AIPlayer, Player


class PlayerTests(unittest.TestCase):
    def test_human_player_is_human(self) -> None:
        p = Player("Alice", X_SYMBOL, (255, 0, 0))
        self.assertTrue(p.is_human())
        self.assertIsNone(p.get_move(BigBoard()))

    def test_ai_player_is_not_human(self) -> None:
        ai = AIPlayer("Bot", O_SYMBOL, (0, 0, 255))
        self.assertFalse(ai.is_human())
        self.assertIsInstance(ai, Player)  # inheritance

    def test_ai_returns_valid_move(self) -> None:
        ai = AIPlayer("Bot", O_SYMBOL, (0, 0, 255))
        b = BigBoard()
        b.current_symbol = O_SYMBOL
        move = ai.get_move(b)
        self.assertIsNotNone(move)
        assert move is not None
        br, bc, sr, sc = move
        self.assertIn((br, bc, sr, sc), b.get_valid_moves())

    def test_ai_returns_none_when_no_moves(self) -> None:
        ai = AIPlayer("Bot", O_SYMBOL, (0, 0, 255))
        b = BigBoard()
        # Mark board as finished
        b.winner = X_SYMBOL
        self.assertIsNone(ai.get_move(b))

    def test_ai_takes_winning_move(self) -> None:
        """If AI can win a mini-board this move, it should choose it."""
        ai = AIPlayer("Bot", X_SYMBOL, (255, 0, 0))
        b = BigBoard()
        mini = b.grid[0][0]
        mini.place(0, 0, X_SYMBOL)
        mini.place(0, 1, X_SYMBOL)
        b.active_big = (0, 0)
        b.current_symbol = X_SYMBOL
        move = ai.get_move(b)
        self.assertEqual(move, (0, 0, 0, 2))

    def test_ai_blocks_opponent(self) -> None:
        """AI should block an obvious opponent win."""
        ai = AIPlayer("Bot", O_SYMBOL, (0, 0, 255))
        b = BigBoard()
        mini = b.grid[1][1]
        mini.place(0, 0, X_SYMBOL)
        mini.place(0, 1, X_SYMBOL)
        b.active_big = (1, 1)
        b.current_symbol = O_SYMBOL
        move = ai.get_move(b)
        self.assertEqual(move, (1, 1, 0, 2))


if __name__ == "__main__":
    unittest.main()
