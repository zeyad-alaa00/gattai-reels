"""The Reel object: collects HTML clips, GSAP tweens, SFX cues and CSS, then writes the HyperFrames project.

    r = Reel(total=46.6)                      # seconds on the FINAL timeline
    r.clip("k1", 1.4, 5.1, "<div>...</div>")   # timed scene (data-start / data-duration / class="clip")
    r.tl('tl.to("#k1 .w1",{opacity:1,duration:0.2},1.8);')
    r.sfx(1.8, "whoosh-fast-small-sweep.wav", -27)
    r.write("01_jd")                           # -> work/01_jd/hf/ + work/01_jd/build/sfx.json

Every time is an absolute second on the final cut. One paused root timeline `tl` is registered as
window.__timelines["main"]; tweens are appended to it in the order you add them.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import assets as _assets
from .brand import CARD_X, FPS, H, HYPERFRAMES_VERSION, W
from .css import kit_css

# custom eases the kit knows; a reel only loads CustomEase when one of these names is used
KIT_EASES = {"gPush": "M0,0 C0.5,0 0.15,1 1,1"}   # slow start, long soft landing (UI push-ins)

TEMPLATES = Path(__file__).resolve().parent / "templates"
VENDOR = Path(__file__).resolve().parent / "vendor"        # gsap.min.js + CustomEase.min.js (3.15.0)


class Reel:
    def __init__(self, total: float, card_x: int = CARD_X, fps: int = FPS):
        self.total = total
        self.fps = fps
        self.html: list[str] = []
        self.js: list[str] = []
        self.cues: list[dict] = []
        self.extra_css: list[str] = []
        self.card_x = card_x
        self.screen_sets: list[str] = []      # screens/<set> folders to resolve assets/ui/<stem>.png from
        self.redact: dict[str, list] = {}     # file-name prefix -> [(x0,y0,x1,y1) CSS px] filled with the local bg colour
        self.soften: dict[str, list] = {}     # file-name prefix -> rects that get a feathered gaussian blur instead
        self.uses_presenter = False

    # ------------------------------------------------------------------ building blocks
    def clip(self, id_: str, t0: float, t1: float, inner: str, cls: str = "scene", z: int = 10) -> None:
        """A timed full-frame layer. z: 1 presenter, 10 scenes, 30 captions, 40 end card."""
        self.html.append(f'<div id="{id_}" class="clip {cls}" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" '
                         f'style="z-index:{z}">{inner}</div>')

    def raw(self, html: str) -> None:
        """Append raw HTML at root level (must follow the clip rules itself)."""
        self.html.append(html)

    def tl(self, *stmts: str) -> None:
        """Append GSAP statements to the root timeline (strings like 'tl.to(...,t);')."""
        self.js.extend(stmts)

    def sfx(self, t: float, file: str, db: float = -20.0, dur: float | None = None, offset: float = 0.0) -> None:
        """SFX cue: play assets/sfx/<file> at t (s) at db gain; dur trims it, offset skips into the file."""
        self.cues.append({"t": round(t, 3), "file": file, "db": db, "dur": dur, "offset": offset})

    def css(self, css: str) -> None:
        """Bespoke CSS for this reel; appended after the kit CSS, so it can override kit rules."""
        self.extra_css.append(css)

    def css_once(self, key: str, css: str) -> None:
        """CSS that a recipe needs; added the first time the recipe is used."""
        if key not in getattr(self, "_css_keys", set()):
            self._css_keys = getattr(self, "_css_keys", set()) | {key}
            self.extra_css.append(css)

    def screens(self, *set_names: str) -> None:
        """Resolve assets/ui/<stem>.png from these screens/<set> folders (first match wins)."""
        self.screen_sets.extend(set_names)

    # ------------------------------------------------------------------ output
    def sfx_list(self) -> list[dict]:
        out = []
        for c in sorted(self.cues, key=lambda e: e["t"]):
            # "db" is the contract key; "gain" is kept for the original mixer scripts
            out.append({"t": c["t"], "file": c["file"], "db": c["db"], "gain": c["db"], "dur": c["dur"],
                        "offset": c["offset"]})
        return out

    def document(self) -> str:
        js = "\n".join(self.js)
        used = {k: v for k, v in KIT_EASES.items() if f'"{k}"' in js}
        plugins = ""
        setup = ""
        if used:
            plugins = '\n<script src="assets/CustomEase.min.js"></script>'
            setup = "gsap.registerPlugin(CustomEase);\n" + "".join(
                f'CustomEase.create("{k}","{v}");\n' for k, v in used.items())
        css = kit_css(card_x=self.card_x) + "".join(self.extra_css)
        return f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head><meta charset="UTF-8"><meta name="viewport" content="width={W}, height={H}">
<script src="assets/gsap.min.js"></script>{plugins}
<style>{css}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{self.total:.3f}" data-width="{W}" data-height="{H}" data-fps="{self.fps}">
{chr(10).join(self.html)}
</div>
<script>
{setup}const tl = gsap.timeline({{ paused: true }});
{js}
tl.set({{}}, {{}}, {self.total:.3f});
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body></html>"""

    def write(self, slug: str, presenter: Path | None = None) -> Path:
        """Write work/<slug>/hf (index.html + assets + project files) and work/<slug>/build/sfx.json."""
        from reel import paths  # the repo's path helpers (repo root must be on sys.path)

        hf = paths.work_dir(slug, "hf")
        build = paths.work_dir(slug, "build")
        doc = self.document()
        a = hf / "assets"
        (a / "ui").mkdir(parents=True, exist_ok=True)

        # assets: font, logo, presenter, the UI states this composition references
        _assets.copy_font(a)
        for js_file in ("gsap.min.js", "CustomEase.min.js"):      # GSAP 3.15.0, vendored (no CDN at render time)
            if f"assets/{js_file}" in doc:
                _assets.copy_if_changed(VENDOR / js_file, a / js_file)
        if "assets/logo.png" in doc:
            _assets.prepare_logo(a / "logo.png")
        if self.uses_presenter:
            src = presenter or (build / "presenter.mp4")
            if not src.exists():
                raise FileNotFoundError(f"{src} missing: run `python -m reel presenter {slug}` first")
            _assets.copy_if_changed(src, a / "presenter.mp4")
        stems = sorted(set(re.findall(r'assets/ui/([^"]+)\.png', doc)))
        _assets.prepare_ui(a / "ui", stems, self.screen_sets, self.redact, self.soften)

        (hf / "index.html").write_text(doc, encoding="utf-8")
        write_project_files(hf, slug)
        (build / "sfx.json").write_text(json.dumps(self.sfx_list(), indent=1), encoding="utf-8")
        print(f"[hf_kit] {slug}: index.html {len(doc) // 1024} KB, {len(self.js)} tweens, {len(self.cues)} sfx, "
              f"{len(stems)} ui states, total {self.total:.3f} s -> {hf}")
        return hf


def write_project_files(hf: Path, slug: str) -> None:
    """package.json (pinned CLI), hyperframes.json, meta.json, CLAUDE.md (HyperFrames + Gattai rules)."""
    v = HYPERFRAMES_VERSION
    pkg = {"name": "hf", "private": True, "type": "module",
           "scripts": {"dev": f"npx --yes hyperframes@{v} preview", "check": f"npx --yes hyperframes@{v} check",
                       "render": f"npx --yes hyperframes@{v} render", "share": f"npx --yes hyperframes@{v} share"}}
    (hf / "package.json").write_text(json.dumps(pkg, indent=2) + "\n", encoding="utf-8")
    hfj = {"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
           "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
           "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
           "media": {"autoProxy": True}}
    (hf / "hyperframes.json").write_text(json.dumps(hfj, indent=2) + "\n", encoding="utf-8")
    meta = hf / "meta.json"
    if not meta.exists():
        meta.write_text(json.dumps({"id": "hf", "name": slug, "createdAt": "2026-12-22T00:00:00.000Z"}, indent=2) + "\n",
                        encoding="utf-8")
    rules = (TEMPLATES / "gattai_rules.md").read_text(encoding="utf-8")
    base = (TEMPLATES / "hyperframes_CLAUDE.md").read_text(encoding="utf-8")
    (hf / "CLAUDE.md").write_text(rules + "\n\n---\n\n" + base, encoding="utf-8")
