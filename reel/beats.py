"""Beat grid of a music track: `python -m reel beats <slug>` or `python -m reel beats <audio file>`.

Runs `npx --yes hyperframes@0.10.59 beats <file> --json` (beat times in seconds), saves the JSON and
prints what you need to edit music to picture:

* BPM, beat period from a linear fit of all beats and its worst residual;
* which beat phase (index % 4) carries the strongest kick = the downbeats;
* a bar table (time, full-band and <150 Hz RMS per bar) to spot the drop, breakdowns and the
  ending hit;
* for a reel in `music.mode: sections`: each section's source start against the grid (nearest
  beat, offset in ms, downbeat or not), so splices land on downbeats.

Saved to `projects/<slug>/<music.beats>` (default `projects/<slug>/beats/<track>.json`) for a
slug, or `work/_beats/<track>.json` for a file. Commit the project copy: the beatgrid mix mode
reads it, and a later HyperFrames version could place beats slightly differently.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np

from . import config, media, paths
from .common import ReelError, log

HF_VERSION = "0.10.59"
SR = 22050


def detect(audio: Path) -> dict:
    """Beat detection with HyperFrames; returns its JSON ({"bpm", "beatTimes", ...})."""
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx:
        raise ReelError("npx not found: install Node.js 22.19+ (see setup/)")
    r = subprocess.run([npx, "--yes", f"hyperframes@{HF_VERSION}", "beats", str(audio), "--json"],
                       capture_output=True, env=media.tool_env())
    out = r.stdout.decode("utf-8", "replace")
    if r.returncode or "{" not in out:
        raise ReelError("hyperframes beats failed:\n" + r.stderr.decode("utf-8", "replace")[-1500:])
    data = json.loads(out[out.index("{"):out.rindex("}") + 1])
    if not data.get("beatTimes"):
        raise ReelError("hyperframes beats returned no beats")
    data["file"] = Path(audio).name  # keep the JSON free of local paths
    return data


def _mono(audio: Path, af: str | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", str(SR)]
    if af:
        cmd += ["-af", af]
    return np.frombuffer(media.run(cmd + ["-f", "f32le", "-"]).stdout, np.float32).astype(np.float64)


def analyse(audio: Path, data: dict, sections: list | None = None) -> dict:
    """Print the grid analysis; return {period, t0, downbeat_phase, bpm}."""
    bt = np.array(data["beatTimes"])
    k = np.arange(len(bt))
    (P, T0), *_ = np.linalg.lstsq(np.vstack([k, np.ones_like(k)]).T, bt, rcond=None)
    x = _mono(audio)
    lp = _mono(audio, "lowpass=f=150,lowpass=f=150")[:len(x)]
    db = lambda v: 20 * np.log10(max(v, 1e-9))
    w = int(0.06 * SR)
    ks = np.array([np.abs(lp[int(t * SR):int(t * SR) + w]).max() if int(t * SR) + w < len(lp) else 0 for t in bt])
    phase_strength = [float(ks[ph::4].mean()) for ph in range(4)]
    ph = int(np.argmax(phase_strength))
    srt = sorted(phase_strength)
    clear = srt[-1] > 1.1 * srt[-2]  # kick clearly stronger on one phase?
    log(f"{audio.name}: {data.get('bpm')} BPM (fit {60 / P:.2f}), {len(bt)} beats {bt[0]:.3f}-{bt[-1]:.3f} s, "
        f"track {len(x) / SR:.1f} s")
    log(f"grid t = {T0:.4f} + i * {P:.5f} (max residual {np.abs(bt - (T0 + k * P)).max():.3f} s)")
    log("kick strength by beat phase (index % 4): " + ", ".join(f"{i}: {v:.3f}" for i, v in enumerate(phase_strength))
        + (f"  -> downbeats = index % 4 == {ph}" if clear else
           f"  -> no clear downbeat phase (kick on every beat); strongest {ph}: check the bar table by ear"))
    log("\nbar  beat  time(s)  full dB  low dB")
    for i in range(ph, len(bt) - 4, 4):
        s0, s1 = int(bt[i] * SR), int(bt[i + 4] * SR)
        log("%3d %5d %8.3f %8.1f %7.1f" % ((i - ph) // 4, i, bt[i], db(np.sqrt(np.mean(x[s0:s1] ** 2))),
                                         db(np.sqrt(np.mean(lp[s0:s1] ** 2)))))
    if sections:
        log("\nsections (timeline <- source) on the fitted beat grid")
        secs = [(float(a), float(b)) for a, b in sections]
        for k, (t0, s0) in enumerate(secs):
            i = int(round((s0 - T0) / P))
            line = "  %7.3f <- %8.3f : grid beat %d (phase %d) %+.0f ms" % (t0, s0, i, i % 4, (s0 - (T0 + i * P)) * 1000)
            if k:  # source jump at this splice: outgoing position vs incoming start
                tp, sp = secs[k - 1]
                jump = (s0 - (sp + (t0 - tp))) / P
                ok = abs(jump - round(jump)) < 0.1 and round(jump) % 4 == 0
                line += "  | jump %+.2f beats -> %s" % (jump, "whole bars, OK" if ok else "NOT whole bars: the bar shifts here")
            log(line)
    return dict(period=float(P), t0=float(T0), downbeat_phase=ph if clear else None, bpm=data.get("bpm"))


def run(target: str, force: bool = False) -> dict:
    """`beats <slug>` (uses music.file and music.beats from reel.yaml) or `beats <audio file>`."""
    sections = None
    if (paths.project_dir(target) / "reel.yaml").exists():
        from .mix import asset
        cfg = config.load(target)
        mu = cfg.get("music") or {}
        if not mu.get("file"):
            raise ReelError("reel.yaml has no music.file")
        audio = asset("music", mu["file"], target)
        rel = mu.get("beats") or f"beats/{Path(mu['file']).stem}.json"
        dst = Path(rel) if Path(rel).is_absolute() else paths.project_dir(target) / rel
        if mu.get("mode", "sections") == "sections":
            sections = mu.get("sections")
    else:
        audio = Path(target)
        if not audio.is_file():
            raise ReelError(f"'{target}' is neither a project slug nor an audio file")
        dst = paths.REPO / "work" / "_beats" / f"{audio.stem}.json"
    if dst.exists() and not force:
        data = json.loads(dst.read_text(encoding="utf-8"))
        log(f"using {dst} (--force to detect again)")
    else:
        data = detect(audio)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(json.dumps(data, indent=2), encoding="utf-8")
        log(f"wrote {dst}")
    return analyse(audio, data, sections)
