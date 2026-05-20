"""Global constants and default settings for Ultimate Tic-Tac-Toe."""

import os

# --------------- window ---------------
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 850
FPS = 60
TITLE = "Ultimate Tic-Tac-Toe"

# --------------- paths ---------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")

SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
HIGHSCORES_FILE = os.path.join(DATA_DIR, "highscores.json")

# --------------- colors (defaults) ---------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (80, 80, 80)
BG_COLOR = (30, 30, 46)
PANEL_COLOR = (45, 45, 65)

DEFAULT_X_COLOR = (235, 77, 75)
DEFAULT_O_COLOR = (72, 152, 241)
DEFAULT_GRID_COLOR = (180, 180, 200)
HIGHLIGHT_COLOR = (255, 234, 100, 100)
WON_OVERLAY_ALPHA = 120

# Color palette for the picker
COLOR_PALETTE = [
    (235, 77, 75),    # Red
    (255, 159, 67),   # Orange
    (254, 211, 48),   # Yellow
    (38, 222, 129),   # Green
    (72, 152, 241),   # Blue
    (149, 97, 226),   # Purple
    (255, 107, 179),  # Pink
    (255, 255, 255),  # White
    (180, 180, 180),  # Light gray
]

# --------------- board geometry ---------------
BOARD_OFFSET_X = 50
BOARD_OFFSET_Y = 100
BOARD_SIZE = 700
BIG_CELL = BOARD_SIZE // 3
SMALL_CELL = BIG_CELL // 3
LINE_THIN = 2
LINE_THICK = 4

# --------------- symbols ---------------
X_SYMBOL = "X"
O_SYMBOL = "O"
EMPTY = ""

# --------------- game modes ---------------
MODE_PVP = "pvp"
MODE_PVE = "pve"
