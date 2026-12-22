"""Small helpers shared by the stages: errors, logging, the EDL, cameras and the composition parser."""
from __future__ import annotations

import html as _html
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

from . import paths


class ReelError(RuntimeError):
    """A problem the user can fix (missing file, bad reel.yaml value, ffmpeg failure)."""


def log(*msg) -> None:
    print(*msg, flush=True)


def warn(*msg) -> None:
    print("WARNING:", *msg, file=sys.stderr, flush=True)


def sub(cfg: dict, key: str) -> dict:
    """cfg[key] as a dict ({} when missing or null)."""
    v = cfg.get(key)
    return v if isinstance(v, dict) else {}


def fps(cfg: dict) -> int:
    return int(cfg.get("fps", 30))


def size(cfg: dict) -> tuple[int, int]:
    w, h = cfg.get("size", [1080, 1920])
    return int(w), int(h)


# ----------------------------------------------------------------------------- cameras
def cameras(cfg: dict) -> dict[str, str]:
    """`footage:` from reel.yaml as {cam_key: camera file name}.

    Accepted forms:
      footage: IMG_0677.MOV                       -> {"main": "IMG_0677.MOV"}
      footage: [IMG_0683.MOV, IMG_0684.MOV]       -> {"0683": ..., "0684": ...} (digits of the name)
      footage: {"0683": IMG_0683.MOV, ...}        -> as given
      footage: {"0683": {file: IMG_0683.MOV, crops: {...}}}
    """
    f = cfg.get("footage")
    if not f:
        raise ReelError("reel.yaml has no `footage:` (the camera file name, e.g. IMG_0677.MOV)")
    if isinstance(f, str):
        return {"main": f}
    if isinstance(f, list):
        out = {}
        for name in f:
            digits = re.findall(r"\d+", Path(str(name)).stem)
            out[digits[-1] if digits else Path(str(name)).stem] = str(name)
        return out
    return {str(k): (v["file"] if isinstance(v, dict) else str(v)) for k, v in f.items()}


def default_cam(cfg: dict) -> str:
    return next(iter(cameras(cfg)))


@lru_cache(maxsize=None)
def _find(name: str) -> Path:
    return paths.find_footage(name)


def camera_path(cfg: dict, cam: str | None = None) -> Path:
    """Absolute path of a camera file (searches $FOOTAGE_DIR, then ./footage)."""
    cams = cameras(cfg)
    cam = str(cam) if cam is not None else default_cam(cfg)
    if cam not in cams:
        raise ReelError(f"segment camera '{cam}' is not in footage: {list(cams)}")
    return _find(cams[cam])


def crop_filter(cfg: dict, cam: str, crop: str) -> str:
    """The ffmpeg crop filter for (camera, crop name).

    Looks in footage.<cam>.crops, then crops.<cam>.<crop>, then crops.<crop>.
    """
    f = cfg.get("footage")
    if isinstance(f, dict) and isinstance(f.get(cam), dict) and crop in (f[cam].get("crops") or {}):
        c = f[cam]["crops"][crop]
    else:
        crops = cfg.get("crops") or {}
        if isinstance(crops.get(cam), dict) and crop in crops[cam]:
            c = crops[cam][crop]
        elif crop in crops and isinstance(crops[crop], (str, list)):
            c = crops[crop]
        else:
            raise ReelError(f"no crop '{crop}' for camera '{cam}' in reel.yaml (crops:)")
    if isinstance(c, list):  # [w, h, x, y]
        return "crop=%d:%d:%d:%d" % tuple(int(v) for v in c)
    return c if c.startswith("crop=") else "crop=" + c


# ----------------------------------------------------------------------------- EDL
def edl_path(slug: str) -> Path:
    return paths.work_dir(slug, "build") / "edl.json"


def load_edl(slug: str) -> dict:
    p = edl_path(slug)
    if not p.exists():
        raise ReelError(f"{p} is missing. Run: python -m reel presenter {slug}")
    return json.loads(p.read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------- composition (hf/index.html)
_TAG = re.compile(r"<(div|p|span)\b([^>]*)>", re.I)
_ATTR = re.compile(r'([\w:-]+)\s*=\s*"([^"]*)"')


def _attrs(s: str) -> dict:
    return {k.lower(): v for k, v in _ATTR.findall(s)}


def index_html(slug: str) -> str:
    p = paths.work_dir(slug, "hf") / "index.html"
    if not p.exists():
        raise ReelError(f"{p} is missing. Run: python -m reel compose {slug}")
    return p.read_text(encoding="utf-8")


def strip_tags(s: str) -> str:
    return _html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def captions(index: str) -> list[tuple[float, float, str]]:
    """Caption clips from the composition: elements with class "clip cap" -> [(start, duration, text)].

    The caption text is the inner text of the clip (its first <span>, tags stripped).
    """
    out = []
    for m in _TAG.finditer(index):
        a = _attrs(m.group(2))
        cls = a.get("class", "").split()
        if "clip" in cls and "cap" in cls and "data-start" in a:
            rest = index[m.end():]
            sm = re.match(r"\s*<span[^>]*>(.*?)</span>", rest, re.S)
            text = sm.group(1) if sm else rest[: rest.find("</")]
            out.append((float(a["data-start"]), float(a.get("data-duration", 0)), strip_tags(text)))
    return out


def scenes(index: str) -> list[tuple[str, float, float]]:
    """Cutaway scenes (class "clip scene") -> [(id, start, duration)] sorted by start."""
    out = []
    for m in _TAG.finditer(index):
        a = _attrs(m.group(2))
        cls = a.get("class", "").split()
        if "clip" in cls and "scene" in cls and "data-start" in a:
            out.append((a.get("id", "scene"), float(a["data-start"]), float(a.get("data-duration", 0))))
    return sorted(out, key=lambda s: s[1])


def root_duration(index: str) -> float | None:
    """data-duration of the root composition element (the reel length), if present."""
    for m in _TAG.finditer(index):
        a = _attrs(m.group(2))
        if a.get("id") == "root" and "data-duration" in a:
            return float(a["data-duration"])
    return None
