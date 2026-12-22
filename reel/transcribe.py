"""Word-level transcription with faster-whisper (large-v3-turbo, int8, on the CPU).

Audio is always decoded by ffmpeg to 16 kHz mono float32 and passed to Whisper as a numpy array:
faster-whisper's own PyAV path breaks on newer PyAV (`metadata_errors` keyword), and this also
reads any container (.MOV, .wav, .mp4) the same way.

`python -m reel transcribe <slug>` writes, for every camera in `footage:`,
`work/<slug>/build/transcripts/<cam>.json` (segments with words: w/s/e/p, source time) and a
readable `<cam>.txt`. Existing transcripts are kept unless --force.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import numpy as np

from . import common, config, paths
from .common import log
from .media import run

SR = 16000
DEFAULTS = dict(model="large-v3-turbo", compute_type="int8", language="en", beam_size=5, prompt=None)


def settings(cfg: dict) -> dict:
    s = dict(DEFAULTS)
    s.update({k: v for k, v in common.sub(cfg, "transcribe").items() if v is not None or k == "prompt"})
    return s


def pcm16k(path: str | Path, start: float | None = None, dur: float | None = None,
           af: str | None = None) -> np.ndarray:
    """Decode (a window of) any media file to 16 kHz mono float32 via ffmpeg."""
    cmd = ["ffmpeg", "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{max(0.0, start):.3f}"]
    cmd += ["-i", str(path)]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vn", "-ac", "1", "-ar", str(SR)]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-"]
    return np.frombuffer(run(cmd).stdout, dtype=np.float32)


_MODELS: dict = {}


def load_model(cfg: dict | None = None, threads: int | None = None):
    """Load (once per process) the Whisper model named in reel.yaml `transcribe.model`."""
    from faster_whisper import WhisperModel  # heavy import, only when needed

    s = settings(cfg or {})
    threads = threads or min(8, os.cpu_count() or 4)
    key = (s["model"], s["compute_type"], threads)
    if key not in _MODELS:
        log(f"loading Whisper {s['model']} ({s['compute_type']}, CPU, {threads} threads)...")
        _MODELS[key] = WhisperModel(s["model"], device="cpu", compute_type=s["compute_type"], cpu_threads=threads)
    return _MODELS[key]


def words(model, audio: np.ndarray, cfg: dict | None = None, prompt: str | None = None,
          offset: float = 0.0, condition_on_previous_text: bool = True) -> list[dict]:
    """Transcribe an array, return [{"w", "s", "e", "p"}] (times + offset)."""
    s = settings(cfg or {})
    segs, _ = model.transcribe(audio, language=s["language"], word_timestamps=True, initial_prompt=prompt,
                               vad_filter=False, beam_size=s["beam_size"],
                               condition_on_previous_text=condition_on_previous_text)
    return [{"w": w.word.strip(), "s": round(offset + w.start, 3), "e": round(offset + w.end, 3),
             "p": round(w.probability, 3)} for sg in segs for w in sg.words]


def transcribe_file(model, path: Path, cfg: dict) -> dict:
    """Whole-file transcript in the SRC format: {clip, duration, segments: [{start,end,text,words}]}."""
    s = settings(cfg)
    audio = pcm16k(path)
    segs, info = model.transcribe(audio, language=s["language"], word_timestamps=True,
                                  initial_prompt=s["prompt"], vad_filter=False, beam_size=s["beam_size"])
    data = {"clip": path.name, "duration": info.duration, "segments": []}
    for sg in segs:
        data["segments"].append({
            "start": sg.start, "end": sg.end, "text": sg.text.strip(),
            "words": [{"w": w.word, "s": w.start, "e": w.end, "p": w.probability} for w in sg.words],
        })
    return data


def transcript_path(slug: str, cam: str) -> Path:
    return paths.work_dir(slug, "build") / "transcripts" / f"{cam}.json"


def run_stage(slug: str, force: bool = False) -> list[Path]:
    """Transcribe every camera of the reel (skip existing unless force)."""
    cfg = config.load(slug)
    out = []
    model = None
    for cam in common.cameras(cfg):
        dst = transcript_path(slug, cam)
        dst.parent.mkdir(parents=True, exist_ok=True)
        out.append(dst)
        if dst.exists() and not force:
            log(f"{cam}: {dst.name} exists (use --force to redo)")
            continue
        src = common.camera_path(cfg, cam)
        model = model or load_model(cfg)
        t = time.time()
        data = transcribe_file(model, src, cfg)
        dst.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        dst.with_suffix(".txt").write_text(
            "\n".join(f"[{s['start']:6.2f}-{s['end']:6.2f}] {s['text']}" for s in data["segments"]),
            encoding="utf-8")
        log(f"{cam}: {src.name} {data['duration']:.1f}s audio in {time.time() - t:.0f}s -> {dst}")
    return out
