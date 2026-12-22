"""Cut the presenter: graded 1080x1920 segments -> presenter.mp4, voice_raw.wav, voice.wav, edl.json.

For every entry of `segments:` in reel.yaml (source in/out seconds on a camera file, a crop name
and the spoken text):

* in/out are snapped to whole frames (round(t*fps)/fps) so picture and sound stay locked;
* video: HLG -> Rec.709 tone-map (setting C), crop A/B, lanczos scale to 1080x1920, grade, 30 fps,
  encoded with the machine's hardware encoder when it works (cached per segment: a segment is
  only re-encoded when its camera/in/dur/crop/look changes);
* audio: mono 48 kHz with a 12 ms fade-in and a 15 ms fade-out (no clicks at the joins);
  optionally each segment is matched to `presenter.segment_lufs` (OMA: -23, two cameras);
* segments are butted together (no gaps: the in/out points carry their own breath room);
* voice.wav = voice_raw.wav through the voice chain (HPF, afftdn, EQ, 3:1 compressor);
* words.json: the Whisper words of the camera transcripts mapped onto the cut timeline
  (only if `python -m reel transcribe` was run).

Outputs in work/<slug>/build/: presenter.mp4, voice_raw.wav, voice.wav, edl.json
({"fps", "total", "segments": [{id, src_in, src_out, [cam], crop, start, dur, text, [gain_db]}]}),
words.json, plus per-segment sNN.mp4 / sNN.wav intermediates.
"""
from __future__ import annotations

import json

from . import common, config, media, paths
from .common import ReelError, log
from .media import ffmpeg

DEFAULTS = dict(encoder="auto", hwaccel="auto", audio_fade_in=0.012, audio_fade_out=0.015,
                segment_lufs=None, segment_gain_limit=6.0, voice_chain=media.VOICE_CHAIN)


def settings(cfg: dict) -> dict:
    s = dict(DEFAULTS)
    s.update({k: v for k, v in common.sub(cfg, "presenter").items() if v is not None})
    return s


def look(cfg: dict) -> tuple[str, str]:
    """(tone-map chain, grade chain) from `look:`."""
    lk = common.sub(cfg, "look")
    return media.tonemap(lk.get("tonemap", "C")), lk.get("grade") or media.GRADE


def segments(cfg: dict) -> list[dict]:
    """Normalised `segments:` -> [{id, cam, in, out, crop, text}]. Accepts dicts or
    [id, in, out, crop, text] / [id, cam, in, out, crop, text] lists."""
    raw = cfg.get("segments") or []
    if not raw:
        raise ReelError("reel.yaml has no `segments:` yet (source in/out, crop and text per line)")
    cam0 = common.default_cam(cfg)
    out = []
    for i, s in enumerate(raw):
        if isinstance(s, (list, tuple)):
            if len(s) == 5:
                sid, a, b, crop, text = s
                cam = cam0
            else:
                sid, cam, a, b, crop, text = s
            s = {"id": sid, "cam": cam, "in": a, "out": b, "crop": crop, "text": text}
        sid = str(s.get("id") or f"s{i + 1:02d}")
        a, b = float(s["in"]), float(s["out"])
        if b <= a:
            raise ReelError(f"segment {sid}: out ({b}) must be after in ({a})")
        out.append({"id": sid, "cam": str(s.get("cam", cam0)), "in": a, "out": b,
                    "crop": str(s.get("crop", "A")), "text": s.get("text", "")})
    ids = [s["id"] for s in out]
    if len(set(ids)) != len(ids):
        raise ReelError("segment ids must be unique")
    return out


def _loudness(path) -> float:
    return media.ebur128(path)["I"]


def build(slug: str, audio_only: bool = False, only: list[str] | None = None) -> dict:
    """Run the stage; return the EDL dict."""
    cfg = config.load(slug)
    st = settings(cfg)
    FPS = common.fps(cfg)
    W, H = common.size(cfg)
    TM, GRADE = look(cfg)
    out = paths.work_dir(slug, "build")
    segs = segments(cfg)
    multi = len(common.cameras(cfg)) > 1
    enc = media.encoder("intermediate", st["encoder"])
    if not audio_only:
        log("video encoder:", " ".join(enc[:2]), "| decode:", " ".join(
            media.decode_args(common.camera_path(cfg, segs[0]["cam"]), st["hwaccel"])) or "software")

    edl, t = [], 0.0
    for s in segs:
        sid, src = s["id"], common.camera_path(cfg, s["cam"])
        a_f, b_f = round(s["in"] * FPS) / FPS, round(s["out"] * FPS) / FPS
        dur = round((b_f - a_f) * FPS) / FPS
        crop = common.crop_filter(cfg, s["cam"], s["crop"])
        v, w = out / f"{sid}.mp4", out / f"{sid}.wav"
        if not audio_only and (only is None or sid in only):
            key = "|".join([src.name, f"{a_f:.4f}", f"{dur:.4f}", crop, TM, GRADE, f"{W}x{H}@{FPS}", enc[1]])
            keyf = out / f"{sid}.key"
            if v.exists() and keyf.exists() and keyf.read_text(encoding="utf-8") == key:
                log(f"{sid}: video unchanged (cached)")
            else:
                log(f"{sid}: {src.name} {a_f:.3f}-{b_f:.3f} crop {s['crop']} ({dur:.2f}s)")
                ffmpeg(*media.decode_args(src, st["hwaccel"]), "-ss", f"{a_f:.4f}", "-i", src, "-t", f"{dur:.4f}",
                       "-vf", media.picture_chain(TM, crop, GRADE, W, H, FPS),
                       "-an", *enc, "-pix_fmt", "yuv420p", *media.BT709, v)
                keyf.write_text(key, encoding="utf-8")
        fo = float(st["audio_fade_out"])
        ffmpeg("-ss", f"{a_f:.4f}", "-i", src, "-t", f"{dur:.4f}", "-vn", "-ac", "1", "-ar", "48000",
               "-af", f"afade=t=in:d={st['audio_fade_in']},afade=t=out:st={dur - fo:.4f}:d={fo}", w)
        e = {"id": sid, "src_in": a_f, "src_out": b_f}
        if multi:
            e["cam"] = s["cam"]
        e.update({"crop": s["crop"], "start": round(t, 4), "dur": dur, "text": s["text"]})
        edl.append(e)
        t += dur

    if not audio_only:
        missing = [e["id"] for e in edl if not (out / f"{e['id']}.mp4").exists()]
        if missing:
            raise ReelError(f"segment videos missing: {missing} (run without --only)")
        (out / "concat.txt").write_text("".join(f"file '{e['id']}.mp4'\n" for e in edl), encoding="utf-8")
        ffmpeg("-f", "concat", "-safe", "0", "-i", out / "concat.txt", "-c", "copy", out / "presenter.mp4")

    # optional per-segment loudness match (two cameras / takes at different levels)
    names = [f"{e['id']}.wav" for e in edl]
    if st["segment_lufs"] is not None:
        lim = float(st["segment_gain_limit"])
        for e in edl:
            g = max(-lim, min(lim, float(st["segment_lufs"]) - _loudness(out / f"{e['id']}.wav")))
            e["gain_db"] = round(g, 2)
            ffmpeg("-i", out / f"{e['id']}.wav", "-af", f"volume={g:.2f}dB", "-c:a", "pcm_f32le",
                   out / f"{e['id']}_n.wav")
        names = [f"{e['id']}_n.wav" for e in edl]
    (out / "aconcat.txt").write_text("".join(f"file '{n}'\n" for n in names), encoding="utf-8")
    ffmpeg("-f", "concat", "-safe", "0", "-i", out / "aconcat.txt", "-c", "copy", out / "voice_raw.wav")
    ffmpeg("-i", out / "voice_raw.wav", "-af", st["voice_chain"], out / "voice.wav")

    doc = {"fps": FPS, "total": round(t, 4), "segments": edl}
    (out / "edl.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    nw = _timeline_words(slug, cfg, edl, multi)
    log(f"presenter total {round(t, 3)} s, {len(edl)} segments" + (f", {nw} words" if nw else ""))
    return doc


def _timeline_words(slug: str, cfg: dict, edl: list[dict], multi: bool) -> int:
    """Map camera-transcript words into the cut timeline -> build/words.json [{w, s, e, seg}]."""
    from .transcribe import transcript_path

    cam0 = common.default_cam(cfg)
    trs = {}
    for cam in common.cameras(cfg):
        p = transcript_path(slug, cam)
        if p.exists():
            trs[cam] = json.loads(p.read_text(encoding="utf-8"))
    if not trs:
        return 0
    words = []
    for e in edl:
        tr = trs.get(e.get("cam", cam0) if multi else cam0)
        if not tr:
            continue
        for sg in tr["segments"]:
            for wd in sg["words"]:
                mid = (wd["s"] + wd["e"]) / 2
                if e["src_in"] <= mid <= e["src_out"]:
                    words.append({"w": wd["w"].strip(),
                                  "s": round(e["start"] + max(wd["s"], e["src_in"]) - e["src_in"], 3),
                                  "e": round(e["start"] + min(wd["e"], e["src_out"]) - e["src_in"], 3),
                                  "seg": e["id"]})
    (paths.work_dir(slug, "build") / "words.json").write_text(json.dumps(words, indent=0), encoding="utf-8")
    return len(words)
