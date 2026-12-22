"""Load a reel's settings from projects/<slug>/reel.yaml."""
from __future__ import annotations

import yaml

from . import paths


def load(slug: str) -> dict:
    f = paths.project_dir(slug) / "reel.yaml"
    if not f.exists():
        raise FileNotFoundError(f"{f} is missing. Create one with: python -m reel new {slug}")
    with open(f, encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh) or {}
    cfg.setdefault("slug", slug)
    return cfg
