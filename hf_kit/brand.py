"""Gattai brand tokens, canvas size and safe zones. Every recipe reads its colours from here."""
from __future__ import annotations

# canvas (9:16, 30 fps)
W, H, FPS = 1080, 1920, 30


def F(n: float) -> float:
    """Frames -> seconds at 30 fps. F(18) = 0.6 s."""
    return n / FPS


# colours
NAVY = "#010F23"      # ground
NAVY2 = "#0F172A"     # glass / card fill
NAVY_GLOW = "#0A2236"  # centre of the radial ground
INK = "#F8FAFC"       # text
TEAL_D = "#04988E"    # gradient start (dark)
TEAL = "#00B79F"      # accent (highlight box, click ring)
TEAL_L = "#00CCAC"    # gradient end (light) - rims, chips, pills
TEAL_PALE = "#CCFBF1"  # rim-light hot spot
SLATE = "#94A3B8"     # "disconnected / old way" grey

FONT = "Inter"
FONT_FILE = "InterVariable.woff2"   # copied from brand/fonts into hf/assets

# safe zone (px): text and graphics stay clear of these edges and of the presenter's face
SAFE_TOP, SAFE_RIGHT, SAFE_BOTTOM, SAFE_LEFT = 220, 120, 250, 120
SAFE_BOX = (SAFE_LEFT, SAFE_TOP, W - SAFE_RIGHT, H - SAFE_BOTTOM)   # x0, y0, x1, y1 = 120, 220, 960, 1670

# floating UI card (real screen captures are 1920x1080 CSS px, saved @2x = 3840x2160)
CARD_W, CARD_H, CARD_X, CARD_Y = 860, 960, 100, 330
SCREEN_W, SCREEN_H, SCREEN_SCALE = 1920, 1080, 2

# pinned versions (renders must be reproducible)
HYPERFRAMES_VERSION = "0.10.59"
GSAP_VERSION = "3.15.0"
