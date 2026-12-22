"""`python -m reel doctor [slug]`: is this machine ready to make reels?

Checks (FAIL = must fix, WARN = works but slower / degraded):
* Python 3.10-3.12 (ctranslate2 has no 3.13 wheels) and the packages in requirements.txt;
* ffmpeg + ffprobe on PATH, the filters the pipeline needs (zscale = zimg, tonemap,
  sidechaincompress, loudnorm, afftdn, subtitles, ...), libsoxr;
* the hardware H.264 encoder that will be used (videotoolbox on a Mac) and the decode hwaccel;
* Node.js 20+ and npx (HyperFrames render/beats);
* the Whisper model cache, free disk space for work/;
* with a slug: every camera file, the music track and the SFX named in work/<slug>/build/sfx.json.
Exit code 1 if anything FAILs.
"""
from __future__ import annotations

import importlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

from . import common, config, media, paths

PACKAGES = [("faster_whisper", "faster-whisper"), ("ctranslate2", "ctranslate2"), ("numpy", "numpy"),
            ("PIL", "pillow"), ("opentimelineio", "opentimelineio"), ("yaml", "PyYAML"),
            ("playwright", "playwright"), ("cv2", "opencv-python"), ("scenedetect", "scenedetect")]


class Report:
    def __init__(self):
        self.fails = 0
        self.warns = 0

    def line(self, status: str, what: str, detail: str = "") -> None:
        if status == "FAIL":
            self.fails += 1
        elif status == "WARN":
            self.warns += 1
        print(f"  [{status:^4}] {what}" + (f"  - {detail}" if detail else ""), flush=True)


def _version(mod, dist: str) -> str:
    from importlib import metadata
    for name in (dist, dist + "-headless"):
        try:
            return metadata.version(name)
        except metadata.PackageNotFoundError:
            pass
    return getattr(mod, "__version__", "") or ""


def run(slug: str | None = None) -> int:
    r = Report()
    print(f"reel doctor - {media.machine()}")
    print("Python")
    v = sys.version_info
    r.line("OK" if v[:2] == (3, 12) else ("WARN" if v[:2] >= (3, 10) else "FAIL"), f"Python {v.major}.{v.minor}.{v.micro}",
           "" if v[:2] == (3, 12) else "the pipeline is tested on Python 3.12 (setup/ installs it)")
    for mod, pip in PACKAGES:
        try:
            m = importlib.import_module(mod)
            r.line("OK", f"{pip} {_version(m, pip)}")
        except Exception as e:  # noqa: BLE001 - report anything that stops the import
            r.line("FAIL" if pip not in ("scenedetect", "opencv-python") else "WARN", pip,
                   f"not importable ({e.__class__.__name__}); pip install -r requirements.txt")

    print("ffmpeg")
    ff, fp = shutil.which(media.ffmpeg_bin()), shutil.which(media.ffprobe_bin())
    r.line("OK" if ff else "FAIL", f"ffmpeg {ff or 'missing'}")
    r.line("OK" if fp else "FAIL", f"ffprobe {fp or 'missing'}")
    if ff:
        ver = media.run(["ffmpeg", "-hide_banner", "-version"], text=True, check=False).stdout.splitlines()[0]
        r.line("OK", ver[:80])
        for name, ok in media.check_filters().items():
            if not ok:
                hint = ("ffmpeg built without zimg: on a Mac run setup/setup-mac.sh (installs Homebrew ffmpeg-full)"
                        if name == "zscale" else "")
                r.line("WARN" if name in media.OPTIONAL_FILTERS else "FAIL", f"filter {name} missing", hint)
        if all(media.check_filters(media.REQUIRED_FILTERS).values()):
            r.line("OK", f"filters: {', '.join(media.REQUIRED_FILTERS)}")
        r.line("OK" if media.has_soxr() else "WARN", "libsoxr resampler",
               "" if media.has_soxr() else "missing: mixes use ffmpeg's default resampler (tiny differences)")
        hw = media.hw_encoder()
        r.line("OK" if hw else "WARN", f"intermediate encoder: {hw or 'libx264 (software)'}",
               "" if hw else "no working hardware encoder: presenter encodes are slower")
        acc = media._hwaccel_name()
        r.line("OK" if acc else "WARN", f"decode hwaccel: {acc or 'none (software decode)'}")

    print("Node / HyperFrames")
    node, npx = shutil.which("node"), shutil.which("npx") or shutil.which("npx.cmd")
    if node:
        nv = media.run([node, "--version"], text=True, check=False).stdout.strip()
        ver = tuple(int(x) for x in re.findall(r"\d+", nv)[:2])
        ok = ver >= (22, 19)
        r.line("OK" if ok else "FAIL", f"node {nv}", "" if ok else "need Node.js 22.19+ (HyperFrames engines)")
    else:
        r.line("FAIL", "node missing", "install Node.js 22.19+ (setup/)")
    r.line("OK" if npx else "FAIL", f"npx {npx or 'missing'}")

    print("Models / disk")
    hub = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
    cached = list(hub.glob("models--*faster-whisper-large-v3-turbo*")) if hub.exists() else []
    r.line("OK" if cached else "WARN", "Whisper large-v3-turbo " + ("cached" if cached else "not downloaded yet"),
           "" if cached else "first `transcribe` downloads ~1.6 GB")
    free = shutil.disk_usage(paths.REPO).free / 1e9
    r.line("OK" if free >= 20 else ("WARN" if free >= 8 else "FAIL"), f"free disk on the repo drive: {free:.0f} GB",
           "renders need ~10 GB of temp space in work/_tmp")
    roots = paths.footage_roots()
    r.line("OK" if roots else "WARN", "footage folders: " + (", ".join(str(x) for x in roots) or "none"),
           "" if roots else "copy the .MOV files into footage/ or set FOOTAGE_DIR")
    mus, sfx = paths.assets_dir("music"), paths.assets_dir("sfx")
    nm = len(list(mus.glob("*.mp3"))) if mus.exists() else 0
    ns = len([p for p in sfx.glob("*") if p.suffix.lower() in (".wav", ".mp3")]) if sfx.exists() else 0
    r.line("OK" if nm and ns else "WARN", f"assets: {nm} music, {ns} sfx", "" if nm and ns else "run: python -m reel fetch-audio")

    if slug:
        print(f"Project {slug}")
        try:
            cfg = config.load(slug)
            for cam, name in common.cameras(cfg).items():
                try:
                    r.line("OK", f"camera {cam}: {common.camera_path(cfg, cam)}")
                except FileNotFoundError as e:
                    r.line("FAIL", f"camera {cam}: {name}", str(e))
            mf = (cfg.get("music") or {}).get("file")
            if mf:
                p = mus / mf
                r.line("OK" if p.exists() else "FAIL", f"music {mf}", "" if p.exists() else "run fetch-audio")
            sj = paths.work_dir(slug, "build") / "sfx.json"
            if sj.exists():
                miss = sorted({e["file"] for e in json.loads(sj.read_text(encoding="utf-8")) if not (sfx / e["file"]).exists()})
                r.line("OK" if not miss else "FAIL", "sfx.json files", ", ".join(miss) if miss else "all present")
        except Exception as e:  # noqa: BLE001
            r.line("FAIL", f"reel.yaml of {slug}", str(e))

    print(f"\n{r.fails} FAIL, {r.warns} WARN")
    return 1 if r.fails else 0
