"""Captions vs audio: `python -m reel qa-captions <slug>`.

Re-transcribes the cut voice track (build/voice.wav, or --source mix for audio/mix.wav) with
faster-whisper WITHOUT a prompt and with condition_on_previous_text off, so it reports what is
really heard, not what is expected. Then:

* per caption: the words heard inside the caption's time window (+/-0.25 s) must contain the
  caption's words in order -> match / mismatch;
* the whole caption word stream vs the whole heard stream (difflib) -> differences, including
  speech with no caption (e.g. under a card that shows the words);
* the script text of the EDL segments vs the heard stream (every spoken word, captioned or not).

Writes work/<slug>/qa/captions_vs_audio.json (finalize copies it into qa_report.json) and keeps
the heard words in qa/heard_<source>.json (reused unless --force). Typical benign differences:
Whisper spellings of brand names ("Gattai" -> "GetEye"), digits vs words ("8"/"eight"),
contractions. Anything else: listen (see the verify-captions skill).
"""
from __future__ import annotations

import difflib
import json
import re

from . import common, config, paths
from .common import ReelError, log
from .transcribe import load_model, pcm16k, words


def norm(w: str) -> str:
    w = w.lower().replace("\u2019", "'").replace("&amp;", "and").replace("&", "and").replace("%", "percent")
    return re.sub(r"[^a-z0-9']", "", w).strip("'")


def tokens(text: str) -> list[str]:
    return [t for t in (norm(x) for x in re.split(r"[\s\-\u2013\u2014/]+", text)) if t]


def heard_words(slug: str, source: str = "voice", force: bool = False) -> list[dict]:
    cfg = config.load(slug)
    qa = paths.work_dir(slug, "qa")
    cache = qa / f"heard_{source}.json"
    src = paths.work_dir(slug, "build") / "voice.wav" if source == "voice" else paths.work_dir(slug, "audio") / "mix.wav"
    if not src.exists():
        raise ReelError(f"{src} is missing")
    if cache.exists() and not force and cache.stat().st_mtime >= src.stat().st_mtime:
        return json.loads(cache.read_text(encoding="utf-8"))
    log(f"re-transcribing {src.name} (no prompt)...")
    ws = words(load_model(cfg, threads=4), pcm16k(src), cfg, prompt=None, condition_on_previous_text=False)
    cache.write_text(json.dumps(ws, indent=0), encoding="utf-8")
    return ws


def compare(caps: list, heard: list[dict], script: str = "", pad: float = 0.25) -> dict:
    """Pure comparison (no I/O): see module docstring for what is returned."""
    per = []
    for i, (a, d, text) in enumerate(caps):
        hw = [w for w in heard if a - pad <= (w["s"] + w["e"]) / 2 <= a + d + pad]
        ct, ht = tokens(text), [t for w in hw for t in tokens(w["w"])]
        # match = the caption's words appear, in order and contiguous, among the words heard in its
        # window (the padded window may also catch a neighbouring caption's edge words)
        hit = any(ht[j:j + len(ct)] == ct for j in range(max(1, len(ht) - len(ct) + 1))) if ct else not ht
        per.append({"i": i + 1, "start": round(a, 3), "end": round(a + d, 3), "caption": text,
                    "heard": " ".join(w["w"] for w in hw), "match": hit,
                    "low_confidence": [f"{w['w']}({w['p']:.2f})" for w in hw if w.get("p", 1) < 0.5]})
    cw = [(t, a) for a, d, text in caps for t in tokens(text)]
    hwt = [(t, w["s"], w.get("p", 1.0)) for w in heard for t in tokens(w["w"])]
    sm = difflib.SequenceMatcher(a=[t for t, _ in cw], b=[t for t, _, _ in hwt], autojunk=False)
    diffs = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal":
            t = cw[i1][1] if i1 < len(cw) else (hwt[j1][1] if j1 < len(hwt) else None)
            diffs.append({"t": round(t, 2) if t is not None else None, "op": op,
                          "caption": " ".join(x for x, _ in cw[i1:i2]),
                          "heard": " ".join(f"{x}({p:.2f})" for x, _, p in hwt[j1:j2])})
    out = {"caption_words": len(cw), "heard_words": len(hwt), "match_ratio": round(sm.ratio(), 3),
           "captions": len(caps), "captions_matching": sum(p["match"] for p in per),
           "differences": diffs, "per_caption": per,
           "heard_text": " ".join(w["w"] for w in heard)}
    if script:
        st = tokens(script)
        sm2 = difflib.SequenceMatcher(a=st, b=[t for t, _, _ in hwt], autojunk=False)
        out["script_differences"] = [
            {"t": round(hwt[j1][1], 2) if j1 < len(hwt) else None, "op": op, "script": " ".join(st[i1:i2]),
             "heard": " ".join(f"{x}({p:.2f})" for x, _, p in hwt[j1:j2])}
            for op, i1, i2, j1, j2 in sm2.get_opcodes() if op != "equal"]
    return out


def run(slug: str, source: str = "voice", force: bool = False) -> dict:
    caps = common.captions(common.index_html(slug))
    if not caps:
        raise ReelError("no caption clips (class=\"clip cap\") in work/<slug>/hf/index.html")
    heard = heard_words(slug, source, force)
    script = ""
    try:
        script = " ".join(s.get("text", "") for s in common.load_edl(slug)["segments"])
    except ReelError:
        pass
    out = compare(caps, heard, script)
    out["source"] = source
    dst = paths.work_dir(slug, "qa") / "captions_vs_audio.json"
    dst.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"{out['captions_matching']}/{out['captions']} captions match the heard words "
        f"(word match ratio {out['match_ratio']}); {len(out['differences'])} differences:")
    for d in out["differences"]:
        log(f"  {d['t']:>7}s  caption: {d['caption'] or '-':<35} heard: {d['heard'] or '-'}")
    log(f"-> {dst}")
    return out
