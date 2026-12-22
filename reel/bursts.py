"""Burst re-transcription: `python -m reel bursts <slug>` - catch repeats and false starts at cuts.

A whole-file transcript smooths over a false start ("The JD- The JD Generator") and merges it into
one clean line. Re-transcribing a SHORT window on its own does not, so every cut is checked here:

* for each join in the EDL, `pad` seconds (default 1.5) each side of the cut are cut out of the
  raw voice track (build/voice_raw.wav, i.e. the cut timeline) and transcribed twice: unprompted
  (condition_on_previous_text off) and with `bursts.prompt` from reel.yaml;
* extra windows: `--windows 6.5-9.0,35-38` (cut timeline), or with `--cam main` on a camera
  file's source time (to audition alternative takes before choosing segments), plus
  `bursts.windows` in reel.yaml: [{from, to, cam?, prompts?: [null, "..."]}].

Flags per window: a word said twice in a row, a repeated 2-word phrase, very short fragments
(< 0.07 s within 0.5 s of the cut, often a cut-off syllable), and low-confidence words (p < 0.3). Writes
work/<slug>/qa/bursts.json and prints one line per window. Listen to every flagged window.
"""
from __future__ import annotations

import json

from . import common, config, paths
from .common import ReelError, log
from .qa import norm
from .transcribe import load_model, pcm16k, words


def flags(ws: list[dict], cut: float | None = None, lo: float | None = None, hi: float | None = None) -> list[str]:
    """Repeats, fragments near the cut, and low-confidence words (not the ones clipped by the window edges)."""
    out = []
    t = [norm(w["w"]) for w in ws]
    for i in range(1, len(t)):
        if t[i] and t[i] == t[i - 1]:
            out.append(f"repeat '{ws[i]['w']}' @{ws[i]['s']:.2f}")
    for i in range(3, len(t)):
        if t[i - 3:i - 1] == t[i - 1:i + 1] and all(t[i - 1:i + 1]):
            out.append(f"repeat '{ws[i - 1]['w']} {ws[i]['w']}' @{ws[i - 1]['s']:.2f}")
    for w in ws:
        near = cut is None or abs(w["s"] - cut) < 0.5 or abs(w["e"] - cut) < 0.5
        if w["e"] - w["s"] < 0.07 and len(norm(w["w"])) > 2 and near:
            out.append(f"fragment '{w['w']}' @{w['s']:.2f} ({(w['e'] - w['s']) * 1000:.0f} ms)")
        edge = (lo is not None and w["s"] - lo < 0.25) or (hi is not None and hi - w["e"] < 0.25)
        if w.get("p", 1) < 0.3 and not edge:
            out.append(f"low p '{w['w']}'({w['p']:.2f}) @{w['s']:.2f}")
    return out


def _windows(cfg: dict, slug: str, pad: float, windows: str | None, cam: str | None) -> list[dict]:
    wins = []
    try:
        edl = common.load_edl(slug)
        segs = edl["segments"]
        for a, b in zip(segs, segs[1:]):
            t = float(b["start"])
            wins.append({"label": f"cut {a['id']}|{b['id']}", "src": "voice", "from": max(0.0, t - pad),
                         "to": min(float(edl["total"]), t + pad), "cut": t})
    except ReelError:
        if not windows and not common.sub(cfg, "bursts").get("windows"):
            raise
    for w in (windows.split(",") if windows else []):
        a, b = (float(x) for x in w.split("-"))
        wins.append({"label": f"window {a:g}-{b:g}" + (f" on {cam}" if cam else ""),
                     "src": f"cam:{cam}" if cam else "voice", "from": a, "to": b})
    for w in common.sub(cfg, "bursts").get("windows") or []:
        wins.append({"label": f"yaml {w['from']}-{w['to']}", "src": f"cam:{w['cam']}" if w.get("cam") else "voice",
                     "from": float(w["from"]), "to": float(w["to"]), "prompts": w.get("prompts")})
    return wins


def run(slug: str, pad: float | None = None, windows: str | None = None, cam: str | None = None) -> list[dict]:
    cfg = config.load(slug)
    bc = common.sub(cfg, "bursts")
    pad = float(pad if pad is not None else bc.get("pad", 1.5))
    voice = paths.work_dir(slug, "build") / "voice_raw.wav"
    wins = _windows(cfg, slug, pad, windows, cam)
    if any(w["src"] == "voice" for w in wins) and not voice.exists():
        raise ReelError(f"{voice} missing. Run: python -m reel presenter {slug}")
    model = load_model(cfg, threads=4)
    results = []
    for w in wins:
        src = voice if w["src"] == "voice" else common.camera_path(cfg, w["src"].split(":", 1)[1])
        audio = pcm16k(src, start=w["from"], dur=w["to"] - w["from"])
        prompts = w.get("prompts") or [None, bc.get("prompt")]
        decodes = []
        for p in dict.fromkeys(prompts):  # unique, keep order
            ws = words(model, audio, cfg, prompt=p, offset=w["from"], condition_on_previous_text=False)
            decodes.append({"prompt": p, "words": ws, "flags": flags(ws, w.get("cut"), w["from"], w["to"]),
                            "text": " ".join(f"{x['w']}@{x['s']:.2f}" + ("" if x["p"] > 0.6 else f"({x['p']:.2f})")
                                             for x in ws)})
        r = {**w, "decodes": decodes, "flagged": sorted({f for d in decodes for f in d["flags"]})}
        results.append(r)
        log(f"[{w['from']:.2f}-{w['to']:.2f}] {w['label']}" + (f"  FLAGS: {'; '.join(r['flagged'])}" if r["flagged"] else ""))
        for d in decodes:
            log(f"    {'P' if d['prompt'] else '-'}: {d['text']}")
    dst = paths.work_dir(slug, "qa") / "bursts.json"
    dst.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    n = sum(1 for r in results if r["flagged"])
    log(f"{len(results)} windows, {n} flagged -> {dst}")
    return results
