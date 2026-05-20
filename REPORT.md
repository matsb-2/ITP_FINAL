# Project Report — Ultimate Tic-Tac-Toe

**Course:** Introduction to Programming (ITP) · **Track:** Game Development
**Team:** Madi (owner), Nurgalym, Alibi

## 1. Problem statement

Classic tic-tac-toe is solved and quickly becomes boring. The goal of this
project is to implement **Ultimate Tic-Tac-Toe** — a meta-game that nests
nine 3×3 boards inside a tenth, "big" 3×3 board. The added rule that a
player's move *inside* a mini-board forces the opponent into a specific
mini-board on the next turn produces emergent strategy from very small
state.

The deliverable must satisfy the course's Game-Development requirements:

- Functional game loop (input → update → render)
- Multiple game states: Start Menu, Play, Game Over
- High scores saved to JSON / CSV
- Object-Oriented design with at least one advanced OOP concept
- Robust file I/O with exception handling
- Modular, documented code with unit tests

## 2. Solution overview

The project is a Pygame application laid out as a small package under `src/`.
The user starts in a **menu scene** where they can pick a mode (PvP or PvE),
open the **settings scene** to change colors and sound, or quit. The
**play scene** owns a `BigBoard` and two `Player` objects, renders the
board with a highlight around the *active* mini-board, and routes mouse
clicks into `BigBoard.make_move`. When the game ends, the **game-over
scene** appends the result to `data/highscores.json` and shows the last
10 outcomes. Settings are persisted to `data/settings.json` on exit and
whenever the user leaves the Settings screen.

### Key OOP details

- `Player` and `AIPlayer(Player)` demonstrate **inheritance** and
  **polymorphism**: the play scene only calls `player.get_move(board)`
  and `player.is_human()`; the AI overrides both to provide a simple
  win/block + center-preference heuristic.
- A `Scene` abstract base class with four concrete subclasses
  (`MenuScene`, `SettingsScene`, `PlayScene`, `GameOverScene`)
  decouples rendering / input / update per state.
- `MiniBoard` encapsulates the inner 3×3 grid (place, check-winner,
  draw detection); `BigBoard` owns nine of them and adds the
  "active forced board" rule.
- Reusable `Button` and `ColorSwatch` widgets live in `ui.py` so the
  scenes stay short.

### Data & persistence

- `persistence.py` wraps every `open()` call in `try/except` covering
  `FileNotFoundError`, `json.JSONDecodeError`, `PermissionError` and
  `OSError`, so a corrupted or missing JSON file simply falls back to
  the defaults instead of crashing.
- `settings.json` stores RGB triples for X, O and grid colors, two
  boolean toggles for music and SFX, plus the two player names.
- `highscores.json` is a list of `{"winner", "loser", "mode"}` dicts
  capped at the last 50 entries.

### Audio

`audio.py` lazily loads four sounds — `click.wav`, `win.wav`,
`draw.wav`, and `bgm.ogg` — and tolerates any of them being absent.
The bundled sounds are deterministically generated from sine tones by
`scripts/generate_sounds.py` so the repo contains no third-party
copyrighted material.

## 3. System design

```
                +-----------------+
                |      Game       |
                |  (main loop)    |
                +--------+--------+
                         |
                         |  switches between
                         v
       +-----------------+-----------------+
       |   MenuScene  SettingsScene        |
       |   PlayScene  GameOverScene        |  <-- all inherit Scene
       +-----------------+-----------------+
                         |
              owns / uses |
                         v
   +----------+    +----------+    +-----------------+
   |  Player  |    | BigBoard |    | AudioManager    |
   |  AIPlayer|    |  MiniBoard x9 |  Persistence    |
   +----------+    +----------+    +-----------------+
```

The main loop in `Game.run()` is the standard pygame template:

1. `clock.tick(FPS)` for timing,
2. dispatch every pygame event to `current_scene.handle_event`,
3. call `current_scene.update(dt)` (used for the AI move delay),
4. call `current_scene.draw(screen)` and flip the display.

## 4. Challenges faced

- **Forced-board rule**: getting the "if the target mini-board is already
  finished, the next player has free choice" interaction right took some
  careful test cases (see `tests/test_board.py::test_free_choice_…`).
- **AI inside the forced-board rule**: the AI's heuristic had to operate
  only on `BigBoard.get_valid_moves()` so it would never propose an
  illegal move in any state.
- **No copyrighted assets**: instead of bundling random sounds, we wrote
  a small Python script that synthesises every sound effect from sine
  waves, so the repo stays legally clean and reproducible.
- **Headless testing**: the test suite must work without a display.
  We import scenes in tests only through the model classes
  (`MiniBoard`, `BigBoard`, `Player`, `AIPlayer`, `persistence`),
  none of which touch pygame.

## 5. Team contributions

| Member | Responsibility |
|---|---|
| **Madi** (project owner) | Project structure, board logic, scenes, AI heuristic, persistence, README + report |
| **Nurgalym** | UI / scene polish, settings screen, sound integration |
| **Alibi** | Test suite, screenshot tooling, design review of color palette and highlight behavior |

Roles overlapped during development; the table reflects each member's
primary area of responsibility.

## 6. How to run / test

```bash
pip install -r requirements.txt
python -m src.main                     # play
python -m unittest discover -s tests -v   # 26 tests, all green
```
