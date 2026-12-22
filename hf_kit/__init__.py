"""hf_kit - building blocks for Gattai HyperFrames reels (1080x1920, 30 fps, HTML + GSAP).

A reel's projects/<slug>/compose.py builds a Reel, adds recipes at absolute times on the final cut,
and calls r.write(slug). See hf_kit/README.md for every recipe with a one-line example.
"""
from .brand import (CARD_H, CARD_W, CARD_X, CARD_Y, FPS, H, INK, NAVY, NAVY2, SAFE_BOTTOM, SAFE_BOX, SAFE_RIGHT,
                    SAFE_TOP, SLATE, TEAL, TEAL_D, TEAL_L, W, F)
from .captions import captions, chained, from_words
from .icons import AGENTS, ICON, icon
from .motion import blurin, drift, ground, highlight, momentum_out, pop, slam, words
from .radar import RadarData, radar_scene
from .reel import Reel
from .scenes import (chain, creep, end_card, glass_card, orbit, pills_scene, presenter, punch, settle, stat_ring,
                     title_lockup)
from .timing import EDL, load_words
from .ui import chips, ui_shot, view

__all__ = [
    "Reel", "EDL", "load_words", "F", "W", "H", "FPS",
    "NAVY", "NAVY2", "INK", "TEAL", "TEAL_D", "TEAL_L", "SLATE", "SAFE_TOP", "SAFE_RIGHT", "SAFE_BOTTOM", "SAFE_BOX",
    "CARD_W", "CARD_H", "CARD_X", "CARD_Y",
    "ground", "momentum_out", "drift", "blurin", "slam", "highlight", "pop", "words",
    "presenter", "settle", "punch", "creep",
    "ui_shot", "view", "chips",
    "title_lockup", "pills_scene", "glass_card", "stat_ring", "orbit", "chain", "end_card",
    "captions", "chained", "from_words",
    "icon", "ICON", "AGENTS", "RadarData", "radar_scene",
]
