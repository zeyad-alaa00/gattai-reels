"""Where everything lives. Every script uses these helpers, never hard-coded paths."""
from __future__ import annotations

import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def project_dir(slug: str) -> Path:
    return REPO / "projects" / slug


def work_dir(slug: str, sub: str | None = None) -> Path:
    """Build output for one reel: work/<slug>/<sub>. Created on demand, gitignored."""
    d = REPO / "work" / slug
    if sub:
        d = d / sub
    d.mkdir(parents=True, exist_ok=True)
    return d


def assets_dir(kind: str) -> Path:
    """kind = 'music' or 'sfx'. Filled by `python -m reel fetch-audio`.

    Set ASSETS_DIR to use another folder that holds music/ and sfx/ (e.g. a shared drive).
    """
    if os.environ.get("ASSETS_DIR"):
        return Path(os.environ["ASSETS_DIR"]).expanduser() / kind
    return REPO / "assets" / kind


def screens_dir(set_name: str) -> Path:
    """Captured UI states, e.g. screens_dir('jd_states'). Filled by `python -m reel fetch-screens`."""
    return REPO / "screens" / set_name


def brand_dir() -> Path:
    return REPO / "brand"


def tmp_dir() -> Path:
    """Scratch space on the repo's own drive (system temp can be tiny)."""
    d = REPO / "work" / "_tmp"
    d.mkdir(parents=True, exist_ok=True)
    return d


def footage_roots() -> list[Path]:
    roots = []
    if os.environ.get("FOOTAGE_DIR"):
        roots.append(Path(os.environ["FOOTAGE_DIR"]).expanduser())
    roots.append(REPO / "footage")
    return [r for r in roots if r.exists()]


def find_footage(name: str) -> Path:
    """Find a camera file by name, e.g. 'IMG_0677.MOV'.

    Matches the exact name or any file that ends with it, so a renamed copy such as
    '2026_10_18_18_17_IMG_0677.MOV' is found too. Searches $FOOTAGE_DIR, then ./footage, recursively.
    """
    want = name.lower()
    for root in footage_roots():
        for p in root.rglob("*"):
            if p.is_file() and p.name.lower().endswith(want):
                return p
    raise FileNotFoundError(
        f"Footage '{name}' not found. Put the iPhone files in ./footage/ or set FOOTAGE_DIR."
    )
