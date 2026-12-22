"""`python -m reel new <slug>`: start a reel by copying projects/_template/ to projects/<slug>/."""
from __future__ import annotations

import re
import shutil

from . import paths
from .common import ReelError, log


def create(slug: str) -> None:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_\-]*", slug):
        raise ReelError("slug: lowercase letters, digits, '_' or '-', e.g. 05_changes_lives")
    src, dst = paths.project_dir("_template"), paths.project_dir(slug)
    if not src.exists():
        raise ReelError(f"{src} is missing")
    if dst.exists():
        raise ReelError(f"{dst} already exists")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    y = dst / "reel.yaml"
    if y.exists():
        y.write_text(y.read_text(encoding="utf-8").replace("<slug>", slug), encoding="utf-8")
    paths.work_dir(slug)
    log(f"created {dst}")
    log("next: put the script in script.md, set footage: in reel.yaml, then: python -m reel transcribe " + slug)
