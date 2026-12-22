"""Asset prep for work/<slug>/hf/assets: font, keyed logo, presenter, redacted UI states.

UI states come from screens/<set>/<stem>.png (3840x2160 = 1920x1080 CSS px @2x). Private details
(test e-mails, figures not in the script) are removed before they ever reach the composition:
  - redact (fill): the rect is filled with the local background colour (median), feathered edges.
  - soften (blur): the rect gets a feathered gaussian blur (for numbers on public pages).
  - a manifest.json entry {"img": "<stem>.png", "redact": [[x0,y0,x1,y1]...]} is applied automatically;
    entries with "hide_rows" (unusable states) or "SYNTHETIC" in the name are refused.
Rects are CSS px (screen px / 2).
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from .brand import FONT_FILE, SCREEN_SCALE

PAD = 24


def copy_if_changed(src: Path, dst: Path) -> None:
    src, dst = Path(src), Path(dst)
    if dst.exists() and dst.stat().st_size == src.stat().st_size and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_font(assets: Path) -> None:
    from reel import paths
    src = paths.brand_dir() / "fonts" / FONT_FILE
    if not src.exists():
        raise FileNotFoundError(f"{src} missing (brand/fonts). Inter is SIL OFL: github.com/rsms/inter")
    copy_if_changed(src, Path(assets) / FONT_FILE)


def key_logo(src: Path, dst: Path, bg=(1, 15, 35)) -> None:
    """Transparent logo from the navy-ground PNG: alpha from the distance to the ground colour, colour
    un-premultiplied, cropped to the visible box."""
    import numpy as np
    from PIL import Image
    lg = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    bgv = np.array(bg, np.float32)
    d = np.abs(lg - bgv).max(axis=2)
    alpha = np.clip((d - 10) / 60, 0, 1)
    rgb = np.clip((lg - bgv * (1 - alpha[..., None])) / np.maximum(alpha[..., None], 1e-3), 0, 255)
    out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    img = img.crop(img.getbbox())
    img.save(dst)


def prepare_logo(dst: Path) -> None:
    """brand/logo_transparent.png if present, else key brand/logo.png (navy ground) on the fly."""
    from reel import paths
    b = paths.brand_dir()
    if (b / "logo_transparent.png").exists():
        copy_if_changed(b / "logo_transparent.png", dst)
    elif (b / "logo.png").exists():
        key_logo(b / "logo.png", dst)
    else:
        raise FileNotFoundError(f"no logo in {b} (logo_transparent.png or logo.png)")


def _box(rect):
    x0, y0, x1, y1 = rect
    s = SCREEN_SCALE
    return (int(x0 * s - PAD), int(y0 * s - PAD), int(x1 * s + PAD), int(y1 * s + PAD))


def _mask(size):
    from PIL import Image, ImageFilter
    m = Image.new("L", size, 0)
    m.paste(255, (PAD, PAD, size[0] - PAD, size[1] - PAD))
    m = m.filter(ImageFilter.GaussianBlur(PAD / 2))
    m.paste(255, (PAD, PAD, size[0] - PAD, size[1] - PAD))
    return m


def redact_fill(im, rects):
    """Fill rects with the region's median colour, feathered (removes text such as an e-mail line)."""
    import numpy as np
    from PIL import Image
    for rect in rects:
        box = _box(rect)
        region = im.crop(box)
        bgc = tuple(int(v) for v in np.median(np.asarray(region).reshape(-1, 3), axis=0))
        fill = Image.new("RGB", region.size, bgc)
        im.paste(Image.composite(fill, region, _mask(region.size)), box)
    return im


def soften(im, rects, radius=14):
    """Feathered gaussian blur over rects (keeps the layout, makes figures unreadable).
    A rect may carry a 5th value, strength 0-1 (default 1): <1 blends the blur with the original, so the
    text stays faintly visible (use it for labels that are on screen anyway, not for private data)."""
    from PIL import Image, ImageFilter
    for rect in rects:
        strength = rect[4] if len(rect) > 4 else 1.0
        box = _box(rect[:4])
        region = im.crop(box)
        blurred = region.filter(ImageFilter.GaussianBlur(radius))
        if strength < 1.0:
            blurred = Image.blend(region, blurred, strength)
        im.paste(Image.composite(blurred, region, _mask(region.size)), box)
    return im


def _manifest_entries(folder: Path) -> dict:
    f = folder / "manifest.json"
    if not f.exists():
        return {}
    man = json.loads(f.read_text(encoding="utf-8"))
    return {e["img"]: e for v in man.values() if isinstance(v, list) for e in v if isinstance(e, dict) and "img" in e}


def _rects(table: dict, stem: str) -> list:
    out = []
    for pre, rects in table.items():
        if stem.startswith(pre):
            out.extend(rects)
    return out


def prepare_ui(dst: Path, stems, sets, redact: dict, soften_rects: dict) -> None:
    """Copy the referenced UI states into dst with redactions applied. Cached in dst/.prep.json."""
    from PIL import Image
    from reel import paths
    dst = Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    cache_f = dst / ".prep.json"
    cache = json.loads(cache_f.read_text(encoding="utf-8")) if cache_f.exists() else {}
    manifests = {s: _manifest_entries(paths.screens_dir(s)) for s in sets}
    new_cache = {}
    for stem in stems:
        src = None
        for s in sets:
            p = paths.screens_dir(s) / f"{stem}.png"
            if p.exists():
                src, man = p, manifests[s].get(f"{stem}.png", {})
                break
        if src is None:
            raise FileNotFoundError(f"UI state '{stem}.png' not found in screens/{{{','.join(sets)}}}. "
                                    f"Run `python -m reel fetch-screens` or capture it (capture/).")
        if "SYNTHETIC" in stem or man.get("hide_rows"):
            raise ValueError(f"{stem}: marked unusable in its manifest (synthetic / hide_rows)")
        fill = list(man.get("redact") or []) + _rects(redact, stem)
        blur = _rects(soften_rects, stem)
        sig = [src.stat().st_size, int(src.stat().st_mtime), fill, blur]
        out = dst / f"{stem}.png"
        new_cache[stem] = sig
        if out.exists() and cache.get(stem) == json.loads(json.dumps(sig)):
            continue
        if not fill and not blur:
            shutil.copy2(src, out)
            continue
        im = Image.open(src).convert("RGB")
        redact_fill(im, fill)
        soften(im, blur)
        im.save(out)
    for f in dst.glob("*.png"):
        if f.stem not in new_cache:
            f.unlink()
    cache_f.write_text(json.dumps(new_cache), encoding="utf-8")
