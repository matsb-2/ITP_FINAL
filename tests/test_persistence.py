"""Tests for persistence: settings + highscores round-trip."""

from __future__ import annotations

import os
import tempfile
import unittest
from unittest import mock

from src import persistence


class PersistenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.settings_path = os.path.join(self.tmp.name, "settings.json")
        self.highscores_path = os.path.join(self.tmp.name, "highscores.json")
        self._patches = [
            mock.patch.object(persistence, "DATA_DIR", self.tmp.name),
            mock.patch.object(persistence, "SETTINGS_FILE", self.settings_path),
            mock.patch.object(persistence, "HIGHSCORES_FILE", self.highscores_path),
        ]
        for p in self._patches:
            p.start()
            self.addCleanup(p.stop)

    def test_load_default_settings_when_no_file(self) -> None:
        s = persistence.load_settings()
        self.assertIn("x_color", s)
        self.assertIn("o_color", s)
        self.assertTrue(s.get("music_on"))

    def test_save_then_load_settings(self) -> None:
        s = persistence.load_settings()
        s["music_on"] = False
        s["player1_name"] = "Madi"
        persistence.save_settings(s)
        loaded = persistence.load_settings()
        self.assertFalse(loaded["music_on"])
        self.assertEqual(loaded["player1_name"], "Madi")

    def test_corrupted_settings_falls_back_to_defaults(self) -> None:
        with open(self.settings_path, "w", encoding="utf-8") as f:
            f.write("not valid json {{{")
        s = persistence.load_settings()
        self.assertIn("x_color", s)
        self.assertTrue(s.get("music_on"))

    def test_load_empty_highscores(self) -> None:
        self.assertEqual(persistence.load_highscores(), [])

    def test_add_highscore_appends(self) -> None:
        scores = persistence.add_highscore("Madi", "Nurgalym", "pvp")
        self.assertEqual(len(scores), 1)
        self.assertEqual(scores[0]["winner"], "Madi")
        scores = persistence.add_highscore("Alibi", "Madi", "pve")
        self.assertEqual(len(scores), 2)

    def test_highscore_cap(self) -> None:
        for i in range(60):
            persistence.add_highscore(f"W{i}", f"L{i}", "pvp")
        self.assertEqual(len(persistence.load_highscores()), 50)


if __name__ == "__main__":
    unittest.main()
