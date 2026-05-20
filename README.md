# Ultimate Tic-Tac-Toe

A Pygame implementation of **Ultimate Tic-Tac-Toe** (also known as
"Super Tic-Tac-Toe"): a big 3×3 board where every cell is itself a 3×3
tic-tac-toe board. Your move *inside* a mini-board dictates which mini-board
your opponent must play in next.

This project is the **ITP Final Project** for the Game Development track.

![Menu](docs/screenshots/menu.png)

## Features

- **Ultimate Tic-Tac-Toe** rules:
  - Win a mini-board to claim that cell on the big board.
  - Your move's cell index (e.g. top-left) sends the opponent to the
    corresponding mini-board (e.g. they must play in the top-left mini-board).
  - If the forced mini-board is already finished, the next player has
    **free choice** of any unfinished mini-board.
- **Two modes**: local two-player (PvP) and Player vs Computer (PvE).
- **AI opponent** with a simple heuristic: win if possible, block opponent
  winning moves, otherwise prefer centers/corners.
- **Customizable colors**: pick X color, O color, and grid color from a
  palette in the in-game Settings.
- **Sound effects** for clicks, wins, and draws plus a looping background
  track (all generated from `scripts/generate_sounds.py` — royalty-free).
- **Active board highlighting** so you always know which mini-board you
  must play in.
- **High scores** — wins are recorded to `data/highscores.json` and the
  last 10 are shown on the game-over screen.
- **Settings persistence** — color/sound preferences are saved to
  `data/settings.json`.
- **Game states**: Start Menu → Settings → Play → Game Over.

![Play](docs/screenshots/play.png)

## Technologies

- **Python 3.10+**
- **Pygame 2.5+** for windowing, rendering, input, and audio.
- Standard library: `json`, `wave`, `struct`, `unittest`.

## Project structure

```
ultimate-tic-tac-toe/
├── README.md
├── REPORT.md                # 1–3 page project report
├── requirements.txt
├── assets/sounds/           # generated WAV / OGG files
├── data/                    # settings.json + highscores.json (runtime)
├── docs/screenshots/        # PNG screenshots for the README
├── scripts/
│   ├── generate_sounds.py   # builds the sound effects from scratch
│   └── take_screenshots.py  # renders scene PNGs off-screen
├── src/
│   ├── main.py              # entry point
│   ├── game.py              # Game controller + main loop
│   ├── config.py            # constants
│   ├── persistence.py       # JSON load/save
│   ├── audio.py             # sound + music manager
│   ├── player.py            # Player + AIPlayer (polymorphism)
│   ├── board.py             # MiniBoard, BigBoard, win detection
│   ├── ui.py                # Button, ColorSwatch
│   └── scenes/
│       ├── base.py          # abstract Scene
│       ├── menu.py
│       ├── settings.py
│       ├── play.py
│       └── game_over.py
└── tests/
    ├── test_board.py
    ├── test_player.py
    └── test_persistence.py
```

## Installation

```bash
git clone https://github.com/matsb-2/ITP_FINAL.git
cd ITP_FINAL

# Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## Run

```bash
python -m src.main
```

To (re)generate the bundled sound effects:

```bash
python scripts/generate_sounds.py
```

## Controls

- **Mouse** — click a cell to place your mark.
- **ESC** — return to the main menu.
- **Enter / Space** on Game Over — play again.

## Settings

![Settings](docs/screenshots/settings.png)

Open **Settings** from the main menu to customize colors and toggle
music / sound effects. Choices are saved to `data/settings.json` and
restored on the next launch.

## Tests

The project ships with 26 unit tests covering board logic, AI behavior
and persistence:

```bash
python -m unittest discover -s tests -v
```

## Team

| Member | Role |
|---|---|
| Madi (project owner) | Developer |
| Nurgalym | Developer |
| Alibi | Testing / Design |

## Game Over

![Game Over](docs/screenshots/game_over.png)

## Notes

- The bundled `assets/sounds/bgm.ogg` is in fact a WAV container with an
  `.ogg` extension — `pygame.mixer.music` loads it fine. To use a real
  OGG, drop your own file at the same path.
- All file I/O is wrapped in `try/except`; corrupted `settings.json` or
  missing sound files will not crash the game.
