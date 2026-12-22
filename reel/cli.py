"""Command line: ``python -m reel <command> [slug] [options]``.

Commands
  doctor [slug]          check Python packages, ffmpeg filters, encoders, node/npx, footage, assets
  new <slug>             create projects/<slug>/ from projects/_template/
  transcribe <slug>      word-level transcript of every camera file (faster-whisper)
  bursts <slug>          re-transcribe short windows around every cut (repeats / false starts)
  presenter <slug>       graded segments -> presenter.mp4, voice.wav, edl.json, words.json
  compose <slug>         run projects/<slug>/compose.py (writes work/<slug>/hf + build/sfx.json)
  render <slug>          HyperFrames render -> work/<slug>/render/video.mp4 (silent)
  beats <slug|file>      beat grid of the reel's music (or any audio file) + bar table
  mix <slug>             music edit + ducking + SFX + two-pass loudnorm -> work/<slug>/audio/mix.wav
  finalize <slug>        delivery encode + captions.srt + OTIO + contact sheet + QA -> work/<slug>/out/
  qa-captions <slug>     captions vs a fresh re-transcription of the voice
  all <slug>             presenter -> compose -> render -> mix -> finalize
  fetch-audio            download music/SFX into assets/ (assets/manifest.json)
  fetch-screens          download captured UI screens into screens/
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import time

from . import paths
from .common import ReelError, log

HF_VERSION = "0.10.59"


def _setup_env() -> None:
    """Keep every temp file on the repo drive (work/_tmp), for us and for child processes."""
    t = str(paths.tmp_dir())
    os.environ["TMP"] = os.environ["TEMP"] = os.environ["TMPDIR"] = t
    tempfile.tempdir = t


# ----------------------------------------------------------------------------- compose / render
def compose(slug: str) -> None:
    """Run projects/<slug>/compose.py with this Python (cwd = repo root, slug as argv[1])."""
    script = paths.project_dir(slug) / "compose.py"
    if not script.exists():
        raise ReelError(f"{script} is missing (start from projects/_template/compose.py)")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(paths.REPO) + os.pathsep + env.get("PYTHONPATH", "")
    log(f"compose: {sys.executable} {script.relative_to(paths.REPO)} {slug}")
    r = subprocess.run([sys.executable, str(script), slug], cwd=str(paths.REPO), env=env)
    if r.returncode:
        raise ReelError(f"compose.py failed (exit {r.returncode})")


def render_workers() -> int:
    """CPU count - 1, at least 1, at most 4 (each worker is a Chrome process)."""
    return max(1, min(4, (os.cpu_count() or 2) - 1))


def render(slug: str, workers: int | None = None, extra: list[str] | None = None) -> None:
    """`npx --yes hyperframes@0.10.59 render --crf 14 --video-frame-format jpg -w N
    -o ../render/video.mp4` in work/<slug>/hf, with temp + frame cache in work/_tmp."""
    import shutil

    hf = paths.work_dir(slug, "hf")
    if not (hf / "index.html").exists():
        raise ReelError(f"{hf / 'index.html'} is missing. Run: python -m reel compose {slug}")
    paths.work_dir(slug, "render")
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx:
        raise ReelError("npx not found: install Node.js 22.19+ (see setup/)")
    cache = paths.tmp_dir() / "hf-frames"
    cache.mkdir(exist_ok=True)
    cmd = [npx, "--yes", f"hyperframes@{HF_VERSION}", "render", "--crf", "14", "--video-frame-format", "jpg",
           "-w", str(workers or render_workers()), "--frames-cache-dir", str(cache),
           "-o", "../render/video.mp4", *(extra or [])]
    log("render:", " ".join(cmd[1:]), f"(in {hf})")
    t = time.time()
    from . import media
    r = subprocess.run(cmd, cwd=str(hf), env=media.tool_env())
    if r.returncode:
        raise ReelError(f"hyperframes render failed (exit {r.returncode})")
    log(f"render done in {(time.time() - t) / 60:.1f} min -> work/{slug}/render/video.mp4")


def _capture(fn: str) -> None:
    try:
        from capture import fetch  # written by the capture kit; imported lazily
    except ImportError as e:
        raise ReelError(f"capture.fetch is not available ({e})")
    getattr(fetch, fn)()


# ----------------------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m reel", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True, metavar="command")

    def cmd(name, help_, slug=True, slug_optional=False):
        p = sp.add_parser(name, help=help_)
        if slug:
            p.add_argument("slug", nargs="?" if slug_optional else None)
        return p

    cmd("doctor", "check the machine (and a project's footage/assets)", slug_optional=True)
    cmd("new", "create projects/<slug> from the template")
    p = cmd("transcribe", "word transcript of every camera file")
    p.add_argument("--force", action="store_true", help="redo existing transcripts")
    p = cmd("bursts", "re-transcribe windows around every cut")
    p.add_argument("--pad", type=float, help="seconds each side of a cut (default bursts.pad or 1.5)")
    p.add_argument("--windows", help="extra windows on the cut voice, e.g. 6.5-9.0,35-38")
    p.add_argument("--cam", help="with --windows: read them from this camera's source time instead")
    p = cmd("presenter", "cut + grade the presenter, build the voice track")
    p.add_argument("--audio-only", action="store_true", help="rebuild the voice/EDL only")
    p.add_argument("--only", help="re-encode only these segment videos, e.g. s03,s04")
    cmd("compose", "run projects/<slug>/compose.py")
    p = cmd("render", "HyperFrames render to work/<slug>/render/video.mp4")
    p.add_argument("-w", "--workers", type=int)
    p = cmd("beats", "beat grid + bar table of the music (slug or audio file)")
    p.add_argument("--force", action="store_true")
    cmd("mix", "audio mix to -14 LUFS")
    p = cmd("finalize", "delivery files + QA into work/<slug>/out")
    p.add_argument("--video", help="silent video (default finalize.video or render/video.mp4)")
    p = cmd("qa-captions", "captions vs re-transcribed voice")
    p.add_argument("--source", choices=["voice", "mix"], default="voice",
                   help="voice = build/voice.wav (default), mix = audio/mix.wav")
    p.add_argument("--force", action="store_true", help="re-transcribe even if cached")
    cmd("all", "presenter -> compose -> render -> mix -> finalize")
    cmd("fetch-audio", "download music/SFX", slug=False)
    cmd("fetch-screens", "download captured UI screens", slug=False)

    a = ap.parse_args(argv)
    _setup_env()
    try:
        c = a.cmd
        if c == "doctor":
            from . import doctor
            return doctor.run(a.slug)
        if c == "new":
            from . import newproject
            newproject.create(a.slug)
        elif c == "transcribe":
            from . import transcribe
            transcribe.run_stage(a.slug, force=a.force)
        elif c == "bursts":
            from . import bursts
            bursts.run(a.slug, pad=a.pad, windows=a.windows, cam=a.cam)
        elif c == "presenter":
            from . import presenter
            presenter.build(a.slug, audio_only=a.audio_only, only=a.only.split(",") if a.only else None)
        elif c == "compose":
            compose(a.slug)
        elif c == "render":
            render(a.slug, a.workers)
        elif c == "beats":
            from . import beats
            beats.run(a.slug, force=a.force)
        elif c == "mix":
            from . import mix
            mix.run(a.slug)
        elif c == "finalize":
            from . import finalize
            finalize.run(a.slug, video=a.video)
        elif c == "qa-captions":
            from . import qa
            qa.run(a.slug, source=a.source, force=a.force)
        elif c == "all":
            from . import finalize, mix, presenter
            presenter.build(a.slug)
            compose(a.slug)
            render(a.slug)
            mix.run(a.slug)
            finalize.run(a.slug)
        elif c == "fetch-audio":
            _capture("fetch_audio")
        elif c == "fetch-screens":
            _capture("fetch_screens")
    except ReelError as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0
