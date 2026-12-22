"""Audio mix: music bed edit + sidechain ducking + SFX + two-pass loudnorm -> work/<slug>/audio/mix.wav.

Inputs
  work/<slug>/build/voice.wav   (presenter stage) and edl.json (voice length)
  work/<slug>/build/sfx.json    (compose.py) [{t, file, db (alias gain), dur?, offset?, af?}]
  assets/music/<music.file>, assets/sfx/*   (fetch-audio; ASSETS_DIR overrides the folder)
  work/<slug>/hf/index.html     (only for the reel length when mix.total is auto)

Music edit (reel.yaml `music.mode`)
  sections  the bed is cut from source sections placed on the timeline:
            sections: [[timeline_start, source_start], ...] with an equal-power crossfade of
            `xfade` seconds centred on each splice. Splice points are chosen on the track's beat
            grid (`python -m reel beats`), so the joins land on downbeats. JD and Future of HR.
  beatgrid  computed from the beat grid (OMA): source beat `start_beat` plays at 0:00, the track's
            own final hit (`end_beat`) lands exactly on `mix.logo_hit`, the start->hit distance is
            made a whole number of bars by a tiny varispeed (<= max_bar_stretch), and the splice
            is the bar line `ending_bars` before the hit. Writes audio/music_grid.json.

Then: fades, `base_db` gain (or solved so the voice sits `target_separation_lu` above the ducked
music), optional end-card lift after the voice ends, static `eq` (presence carve), sidechain
compression keyed by the voice (`mix.duck`), SFX events, then the master: pre-gain -> bus
compressor -> 4x-oversampled limiter (iterated until ~-14.1 LUFS) -> two-pass linear loudnorm to
-14 LUFS / -1.5 dBTP.

Outputs (work/<slug>/audio/): mix.wav (48 kHz 24-bit stereo), stems/{voice,music_ducked,sfx}.wav,
mix_report.md (human), mix_summary.json (numbers, picked up by finalize), music_grid.json (beatgrid).
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import numpy as np

from . import common, config, media, paths
from .common import ReelError, log, warn

SR = 48000

MUSIC_DEFAULTS = dict(file=None, mode="sections", sections=[[0.0, 0.0]], xfade=0.036, fade_in=0.010,
                      fade_out=0.6, base_db=-14.5, target_separation_lu=None, eq=None, endcard_lift_db=0.0,
                      # beatgrid mode
                      beats=None, start_beat=0, end_beat=None, beats_per_bar=4, ending_bars=4,
                      max_bar_stretch=0.012, splice_lead=0.003)
MIX_DEFAULTS = dict(total="auto", voice_end="auto", logo_hit=None, voice_ref_lufs=None,
                    duck=dict(threshold=0.010, ratio=8, attack=20, release=300, knee=3, makeup=1,
                              detection="rms", link="average", level_sc=1.0),
                    sfx_fade=0.015, sfx_filters={}, logo_file="impact-deep-heartbeat.wav",
                    master=dict(i=-14.0, tp=-1.5, lra=11.0,
                                bus_comp="acompressor=threshold=-14dB:ratio=2:attack=10:release=150:knee=6:makeup=1",
                                limit_db=-2.3, iterations=4),
                    checks=dict(voice_over_music_lu=12.0, duck_db=12.0))


def settings(cfg: dict) -> tuple[dict, dict]:
    mu = dict(MUSIC_DEFAULTS)
    mu.update({k: v for k, v in common.sub(cfg, "music").items()})
    mx = dict(MIX_DEFAULTS)
    for k, v in common.sub(cfg, "mix").items():
        if isinstance(v, dict) and isinstance(mx.get(k), dict):
            mx[k] = {**mx[k], **v}
        else:
            mx[k] = v
    return mu, mx


# ----------------------------------------------------------------------------- audio io
def decode(path, ch: int, af: str | None = None, sr: int = SR) -> np.ndarray:
    """Decode to float64 [n, ch] at `sr` (soxr resampler when ffmpeg has it)."""
    filt = (f"aresample={sr}:resampler=soxr:precision=28" if media.has_soxr() else f"aresample={sr}")
    if af:
        filt = af + "," + filt
    raw = media.run(["ffmpeg", "-v", "error", "-i", path, "-af", filt, "-ac", str(ch), "-f", "f32le", "-"]).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, ch).astype(np.float64)


def write_wav(path, x, codec: str = "pcm_f32le") -> None:
    x = np.asarray(x, dtype=np.float32)
    if x.ndim == 1:
        x = x[:, None]
    media.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]),
               "-i", "-", "-c:a", codec, path], inp=x.tobytes())


def db(x) -> float:
    return 20 * np.log10(max(float(x), 1e-12))


def rms(x) -> float:
    return float(np.sqrt(np.mean(np.square(x)))) if x.size else 0.0


def movavg(x, w: int) -> np.ndarray:
    c = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)])
    h = w // 2
    i = np.arange(len(x))
    lo = np.clip(i - h, 0, len(x))
    hi = np.clip(i - h + w, 0, len(x))
    return (c[hi] - c[lo]) / w


def fix_len(x, n: int) -> np.ndarray:
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros((n - len(x),) + x.shape[1:])])


def asset(kind: str, name: str, slug: str) -> Path:
    """An asset by file name: assets/<kind>/<name>, else a path relative to the project, else absolute."""
    for p in (paths.assets_dir(kind) / name, paths.project_dir(slug) / name, Path(name)):
        if p.is_file():
            return p
    raise ReelError(f"{kind} file '{name}' not found in {paths.assets_dir(kind)} (run: python -m reel fetch-audio)")


# ----------------------------------------------------------------------------- music edit
def edit_sections(mus: np.ndarray, sections: list, xfade: float, N: int) -> tuple[np.ndarray, list]:
    """Place source sections on the timeline with equal-power crossfades centred on each splice."""
    music = np.zeros((N, 2))
    h = int(xfade / 2 * SR)
    secs = [(float(t0), float(s0)) for t0, s0 in sections]
    for k, (t0, s0) in enumerate(secs):
        t1 = secs[k + 1][0] if k + 1 < len(secs) else N / SR
        a = int(round(t0 * SR)) - (h if k else 0)
        b = min(N, int(round(t1 * SR)) + h)
        src = int(round(s0 * SR)) - (h if k else 0)
        piece = mus[max(src, 0):max(src, 0) + (b - a)].copy()
        if len(piece) < b - a:
            piece = np.concatenate([piece, np.zeros((b - a - len(piece), 2))])
        g = np.ones(b - a)
        if k:
            ph = (np.arange(2 * h) + 0.5) / (2 * h) * np.pi / 2
            g[:2 * h] = np.sin(ph)
        if k + 1 < len(secs):
            ph = (np.arange(2 * h) + 0.5) / (2 * h) * np.pi / 2
            g[-2 * h:] = np.cos(ph)
        music[a:b] += piece * g[:, None]
    return music, [t0 for t0, _ in secs[1:]]


def load_beats(mu: dict, slug: str) -> np.ndarray:
    b = mu.get("beats")
    if not b:
        raise ReelError("music.mode beatgrid needs music.beats (run: python -m reel beats <slug>)")
    p = Path(b) if Path(b).is_absolute() else paths.project_dir(slug) / b
    if not p.exists():
        raise ReelError(f"beat file {p} missing (run: python -m reel beats {slug})")
    return np.array(json.loads(p.read_text(encoding="utf-8"))["beatTimes"])


def edit_beatgrid(path: Path, mu: dict, slug: str, logo_hit: float, total: float, N: int, out_dir: Path):
    """OMA method: see module docstring. Returns (music, splices, info, take, src1, src2)."""
    bt = load_beats(mu, slug)
    k = np.arange(len(bt))
    (P, T0), *_ = np.linalg.lstsq(np.vstack([k, np.ones_like(k)]).T, bt, rcond=None)  # linear grid fit
    lowband = decode(path, 1, "lowpass=f=120,lowpass=f=120")[:, 0]  # kick band, source time base

    def onset(t_grid):
        """Kick onset near a grid time: first crossing of 30 % of the local low-band max (2 ms env)."""
        a, b = int((t_grid - 0.08) * SR), int((t_grid + 0.08) * SR)
        e = np.sqrt(np.maximum(movavg(lowband[a:b] ** 2, int(0.002 * SR)), 0))
        return (a + int(np.argmax(e > 0.3 * e.max()))) / SR

    BPB, START, END = int(mu["beats_per_bar"]), int(mu["start_beat"]), int(mu["end_beat"] if mu["end_beat"] is not None else len(bt) - 1)
    grid = lambda i: T0 + i * P
    S1, E = onset(grid(START)), onset(grid(END))
    n0 = logo_hit / P
    nb = int(round(n0 / BPB)) * BPB
    if abs(nb * P / logo_hit - 1) <= float(mu["max_bar_stretch"]):
        n_tot, mode = nb, "bar"
    else:
        n_tot, mode = int(round(n0)), "beat"
    n2 = int(mu["ending_bars"]) * BPB
    D2 = onset(grid(END - n2))
    R = ((E - S1) - (END - START - n_tot) * P) / logo_hit  # source seconds per timeline second
    Pt = P / R
    SPLICE = logo_hit - (E - D2) / R
    if SPLICE < 10 or SPLICE > logo_hit - 2:
        raise ReelError("beatgrid splice %.3f s out of range: check start_beat/end_beat/ending_bars" % SPLICE)
    src1 = lambda t: S1 + t * R
    src2 = lambda t: E + (t - logo_hit) * R
    src_sr = int(media.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                            "stream=sample_rate", "-of", "csv=p=0", path], text=True).stdout.strip())
    mus = decode(path, 2, "asetrate=%.6f" % (src_sr * R))  # varispeed: index i <-> source time i*R/SR

    def take(src_t0, n):
        i0 = int(round(src_t0 / R * SR))
        return fix_len(mus[max(i0, 0):i0 + n], n)

    xe = SPLICE - float(mu["splice_lead"])  # crossfade ends just before the section-2 downbeat
    xs_t = xe - float(mu["xfade"])
    xs, xen = int(round(xs_t * SR)), int(round(xe * SR))
    xn = xen - xs
    music = np.zeros((N, 2))
    music[:xen] = take(src1(0), xen)
    s2 = take(src2(xs_t), N - xs)
    ph = (np.arange(xn) + 0.5) / xn * (np.pi / 2)
    music[xs:xen] = music[xs:xen] * np.cos(ph)[:, None] + s2[:xn] * np.sin(ph)[:, None]
    music[xen:] = s2[xn:]

    beats_tl = [round(i * Pt, 4) for i in range(int(SPLICE / Pt + 0.5))]
    beats_tl += [round(logo_hit - j * Pt, 4) for j in range(n2, -1, -1)]
    beats_tl += [round(logo_hit + j * Pt, 4) for j in range(1, int((total - logo_hit) / Pt) + 1)]
    beats_tl = sorted(set(b for b in beats_tl if b < total))
    down_tl = [round(i * BPB * Pt, 4) for i in range(int(SPLICE / (BPB * Pt) + 0.5))] + \
              [round(logo_hit - j * BPB * Pt, 4) for j in range(int(mu["ending_bars"]), -1, -1)]
    info = dict(track=path.name, bpm_source=round(60 / P, 3), bpm_timeline=round(60 / Pt, 3), speed=round(R, 6),
                mode=mode, beats_start_to_hit=n_tot, source_start=round(S1, 4), source_hit=round(E, 4),
                source_section2=round(D2, 4), splice=round(SPLICE, 4), logo_hit=logo_hit,
                grid_residual_max=round(float(np.abs(bt - grid(k)).max()), 4),
                downbeats=sorted(set(down_tl)), beats=beats_tl)
    (out_dir / "music_grid.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    return music, [SPLICE], info, take, src1, src2


# ----------------------------------------------------------------------------- stage
def resolve_total(slug: str, mx: dict, edl_total: float) -> float:
    t = mx.get("total")
    if isinstance(t, (int, float)):
        return float(t)
    idx = paths.work_dir(slug, "hf") / "index.html"
    if idx.exists():
        d = common.root_duration(idx.read_text(encoding="utf-8"))
        if d:
            return d
    v = paths.work_dir(slug, "render") / "video.mp4"
    if v.exists():
        return media.duration(v)
    raise ReelError("reel length unknown: set mix.total in reel.yaml, or compose/render first")


def run(slug: str) -> dict:
    cfg = config.load(slug)
    mu, mx = settings(cfg)
    if not mu.get("file"):
        raise ReelError("reel.yaml has no music.file")
    build = paths.work_dir(slug, "build")
    out = paths.work_dir(slug, "audio")
    stems = out / "stems"
    tmp = out / "tmp"
    stems.mkdir(exist_ok=True)
    tmp.mkdir(exist_ok=True)
    edl = common.load_edl(slug)
    TOTAL = resolve_total(slug, mx, edl["total"])
    N = int(round(TOTAL * SR))
    VOICE_END = float(edl["total"]) if mx.get("voice_end") in (None, "auto") else float(mx["voice_end"])
    LOGO_HIT = float(mx["logo_hit"]) if mx.get("logo_hit") is not None else None
    M = mx["master"]
    music_path = asset("music", mu["file"], slug)
    log(f"mix: total {TOTAL:.3f} s, voice_end {VOICE_END:.3f} s, music {music_path.name} ({mu['mode']})")

    # ---------------- voice
    voice_f = build / "voice.wav"
    if not voice_f.exists():
        raise ReelError(f"{voice_f} missing. Run: python -m reel presenter {slug}")
    voice_m = fix_len(decode(voice_f, 1)[:, 0], N)
    if mx.get("voice_ref_lufs") is not None:  # fixed reference so the balance doesn't depend on the voice level
        vt = tmp / "voice_ref_in.wav"
        write_wav(vt, voice_m)
        voice_m = voice_m * 10 ** ((float(mx["voice_ref_lufs"]) - media.ebur128(vt)["I"]) / 20)
    voice = np.stack([voice_m, voice_m], 1)
    key_path = tmp / "voice_key.wav"
    write_wav(key_path, voice)
    write_wav(stems / "voice.wav", voice)
    v_I = media.ebur128(stems / "voice.wav")["I"]

    # ---------------- music edit (unity gain)
    grid_info = None
    if mu["mode"] == "beatgrid":
        if LOGO_HIT is None:
            raise ReelError("music.mode beatgrid needs mix.logo_hit")
        music, splices, grid_info, take, src1, src2 = edit_beatgrid(music_path, mu, slug, LOGO_HIT, TOTAL, N, out)
        fi = max(1, int(float(mu["fade_in"]) * SR))

        def unedited(t0, n, j=0):  # the same source material around a splice, both sides, unedited
            return [take(src1(t0), n), take(src2(t0), n)]
    elif mu["mode"] == "sections":
        mus = decode(music_path, 2)
        music, splices = edit_sections(mus, mu["sections"], float(mu["xfade"]), N)
        fi = int(float(mu["fade_in"]) * SR)
        secs = [(float(a), float(b)) for a, b in mu["sections"]]

        def unedited(t0, n, j=0):  # sections j and j+1 (either side of splice j), unedited
            out_ = []
            for (ta, sa) in secs[j:j + 2]:
                i0 = int(round((sa + (t0 - ta)) * SR))
                out_.append(fix_len(mus[max(i0, 0):max(i0, 0) + n], n))
            return out_
    else:
        raise ReelError(f"music.mode must be sections or beatgrid, not {mu['mode']}")
    if fi:
        music[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(float(mu["fade_out"]) * SR)
    music[N - fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]
    lift_db = float(mu.get("endcard_lift_db") or 0.0)
    if lift_db:
        lift = np.ones(N)
        l0, ln_ = int(VOICE_END * SR), int(0.3 * SR)
        lift[l0:l0 + ln_] = 10 ** (lift_db / 20 * np.linspace(0, 1, len(lift[l0:l0 + ln_])))
        lift[l0 + ln_:] = 10 ** (lift_db / 20)
        music *= lift[:, None]
    if mu.get("eq"):  # static presence carve, before ducking (not counted in the duck depth)
        p0, p1 = tmp / "music_pre_eq.wav", tmp / "music_eq.wav"
        write_wav(p0, music)
        media.ffmpeg("-i", p0, "-af", mu["eq"], "-c:a", "pcm_f32le", p1)
        music_u = fix_len(decode(p1, 2), N)
    else:
        music_u = music

    # ---------------- gain + ducking (sidechaincompress keyed by the voice)
    sc = "sidechaincompress=" + ":".join("%s=%s" % kv for kv in mx["duck"].items())
    duck_path = stems / "music_ducked.wav"

    def duck_with(base_db):
        raw = music_u * 10 ** (base_db / 20)
        p_raw = tmp / "music_raw.wav"
        write_wav(p_raw, raw)
        media.ffmpeg("-i", p_raw, "-i", key_path, "-filter_complex", "[0:a][1:a]%s[o]" % sc,
                     "-map", "[o]", "-c:a", "pcm_f32le", "-ar", str(SR), duck_path)
        md = fix_len(decode(duck_path, 2), N)
        seg = tmp / "duck_speechspan.wav"
        write_wav(seg, md[:int(VOICE_END * SR)])
        return raw, md, media.ebur128(seg)["I"]

    base = float(mu["base_db"])
    target_sep = mu.get("target_separation_lu")
    for _ in range(4 if target_sep is not None else 1):
        music_raw, music_d, mdI = duck_with(base)
        if target_sep is None or abs((v_I - mdI) - float(target_sep)) < 0.4:
            break
        base += (v_I - mdI) - float(target_sep)
    write_wav(duck_path, music_d)

    # ---------------- SFX
    sfx_json = build / "sfx.json"
    events = json.loads(sfx_json.read_text(encoding="utf-8")) if sfx_json.exists() else []
    if not sfx_json.exists():
        warn(f"{sfx_json} missing: mixing without SFX")
    sfx = np.zeros(N)
    placed, missing, logo_on = [], [], []
    sfx_dir = paths.assets_dir("sfx")
    filters = mx.get("sfx_filters") or {}
    for ev in events:
        f = sfx_dir / ev["file"]
        if not f.is_file():
            missing.append(ev)
            continue
        x = decode(f, 1, ev.get("af") or filters.get(ev["file"]))[:, 0]
        off = float(ev.get("offset") or 0.0)  # source start (s) inside the file
        if off > 0:
            x = x[int(round(off * SR)):].copy()
            nf = int(0.005 * SR)
            x[:nf] *= np.linspace(0, 1, nf)
        if ev.get("dur"):
            n = min(len(x), int(round(float(ev["dur"]) * SR)))
            x = x[:n].copy()
            nf = min(n, int(float(mx["sfx_fade"]) * SR))
            x[n - nf:] *= np.linspace(1, 0, nf)
        gain = float(ev["db"] if ev.get("db") is not None else ev.get("gain") or 0.0)  # contract key db, alias gain
        x *= 10 ** (gain / 20)
        s = int(round(float(ev["t"]) * SR))
        e = min(N, s + len(x))
        if 0 <= s < N:
            sfx[s:e] += x[:e - s]
        if ev["file"] == mx.get("logo_file") and len(x):
            ax = np.abs(x)
            logo_on.append((float(ev["t"]) + np.argmax(ax > 0.1 * ax.max()) / SR, float(ev["t"]) + np.argmax(ax) / SR))
        placed.append((ev, gain, len(x) / SR, db(np.max(np.abs(x))) if len(x) else -240.0))
    sfx_st = np.stack([sfx, sfx], 1)
    write_wav(stems / "sfx.wav", sfx_st)

    # ---------------- premix + master
    pre_path = tmp / "premix.wav"
    write_wav(pre_path, voice + music_d + sfx_st)
    TI, TTP, TLRA = float(M["i"]), float(M["tp"]), float(M["lra"])
    pregain = TI - media.ebur128(pre_path)["I"]
    lim_path = tmp / "limited.wav"
    for _ in range(int(M.get("iterations", 4))):  # land the limited premix at ~-14.1 LUFS -> loudnorm stays linear
        chain = ("volume=%.3fdB,%s,aresample=192000,alimiter=limit=%.4f:attack=1:release=60:level=false:asc=1,"
                 "aresample=%d" % (pregain, M["bus_comp"], 10 ** (float(M["limit_db"]) / 20), SR))
        media.ffmpeg("-i", pre_path, "-af", chain, "-c:a", "pcm_f32le", lim_path)
        li = media.ebur128(lim_path)["I"]
        if abs(li - (TI - 0.1)) < 0.15:
            break
        pregain += (TI - 0.1) - li
    p = media.run(["ffmpeg", "-hide_banner", "-nostats", "-i", lim_path, "-af",
                   "loudnorm=I=%s:TP=%s:LRA=%s:print_format=json" % (TI, TTP, TLRA), "-f", "null", "-"], text=True)
    js = json.loads(re.findall(r"\{[^{}]*\}", p.stderr)[-1])
    ln = ("loudnorm=I=%s:TP=%s:LRA=%s:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:"
          "offset=%s:linear=true:print_format=json" % (TI, TTP, max(TLRA, float(js["input_lra"]) + 1),
                                                       js["input_i"], js["input_tp"], js["input_lra"],
                                                       js["input_thresh"], js["target_offset"]))
    ln_path = tmp / "loudnorm.wav"
    p = media.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", lim_path, "-af", ln + ",aresample=%d" % SR,
                   "-c:a", "pcm_f32le", ln_path], text=True)
    js2 = json.loads(re.findall(r"\{[^{}]*\}", p.stderr)[-1])
    mix_path = out / "mix.wav"
    write_wav(mix_path, fix_len(decode(ln_path, 2), N), codec="pcm_s24le")

    # ---------------- verification
    fin = media.ebur128(mix_path)
    dur_out = media.duration(mix_path)
    mix_chk = fix_len(decode(mix_path, 2), N)
    peak_s = db(np.max(np.abs(mix_chk)))
    nclip = int(np.sum(np.abs(mix_chk) >= 0.9999))
    # speech mask: 20 ms RMS > -45 dBFS, dilated 80 ms each side, cut at the voice end
    env = np.sqrt(np.maximum(movavg(voice_m ** 2, int(0.02 * SR)), 0))
    d = int(0.08 * SR)
    sp = movavg((env > 10 ** (-45 / 20)).astype(float), 2 * d + 1) > 1e-9
    sp[int(VOICE_END * SR):] = False
    free_in = np.zeros(N, bool)
    edges = np.diff(np.concatenate([[0], (~sp).astype(np.int8), [0]]))
    for i, j in zip(np.where(edges == 1)[0], np.where(edges == -1)[0]):
        if (j - i) / SR > 0.45:
            free_in[i + int(0.3 * SR):j] = True  # skip the compressor's release tail
    free_in[int(VOICE_END * SR):] = False
    ec0 = VOICE_END + 0.2
    endcard = np.zeros(N, bool)
    endcard[int(ec0 * SR):N - fo] = True
    mr, md = music_raw.mean(1), music_d.mean(1)
    lvl = lambda x, m: db(rms(x[m])) if m.any() else float("nan")
    duck = dict(raw_speech=lvl(mr, sp), duck_speech=lvl(md, sp), raw_free=lvl(mr, free_in),
                duck_free=lvl(md, free_in), raw_end=lvl(mr, endcard), duck_end=lvl(md, endcard),
                free_in_s=free_in.sum() / SR, speech_s=sp.sum() / SR)
    duck_db = duck["raw_speech"] - duck["duck_speech"]
    gr = []
    for kk in range(int(VOICE_END)):
        m = np.zeros(N, bool)
        m[kk * SR:(kk + 1) * SR] = True
        gr.append(lvl(mr, m) - lvl(md, m))
    vom = v_I - mdI
    w4 = int(0.4 * SR)
    vend = int(VOICE_END * SR)
    sfx_peak_mom = db(np.sqrt(np.maximum(movavg(sfx ** 2, w4), 0))[:vend].max()) if vend else -240
    v_peak_mom = db(np.sqrt(np.maximum(movavg(voice_m ** 2, w4), 0)).max())
    sfx_pk, v_pk = db(np.abs(sfx[:vend]).max() if vend else 0), db(np.abs(voice_m).max())
    # splice click check (OMA method). Music: max sample step within +/-50 ms of the splice vs the
    # same source material unedited (each section's own audio at that spot). Master: vs the 99.9th
    # percentile of the surrounding +/-8 s. A click = a step well above both references.
    step = lambda x: np.abs(np.diff(x, axis=0)).max(1)
    win = int(0.05 * SR)
    dxx = step(mix_chk)
    sp_rows = []
    for j, t0 in enumerate(splices):
        c = int(t0 * SR)
        a0 = max(0, c - win)
        loc_m = step(music[a0:c + win]).max()
        r_m = max(step(x).max() for x in unedited(a0 / SR, c + win - a0, j))
        lo, hi = max(0, c - 8 * SR), min(N - 1, c + 8 * SR)
        r_x = np.percentile(dxx[lo:hi], 99.9)
        loc_x = dxx[a0:c + win].max()
        # an equal-power crossfade of correlated material can raise the step up to x1.41
        sp_rows.append((t0, loc_m, r_m, loc_x, r_x, loc_m <= r_m * 1.42 and loc_x <= r_x * 1.42))
    splice_ok = all(r[-1] for r in sp_rows)

    CK = mx["checks"]
    checks = [("Integrated %.0f +/-0.5" % TI, abs(fin["I"] - TI) <= 0.5), ("True peak <= %.1f" % TTP, fin["TP"] <= TTP),
              ("no clipping", nclip == 0), ("splice clean", splice_ok),
              ("voice >= %.0f LU over music" % CK["voice_over_music_lu"], vom >= float(CK["voice_over_music_lu"])),
              ("duck >= %.0f dB" % CK["duck_db"], duck_db >= float(CK["duck_db"]))]
    pf = lambda b: "PASS" if b else "FAIL"
    summary = dict(integrated_LUFS=round(fin["I"], 2), true_peak_dBTP=round(fin["TP"], 2), LRA=round(fin["LRA"], 2),
                   sample_peak_dBFS=round(peak_s, 2), clipped_samples=nclip, duration_s=round(dur_out, 3),
                   duck_depth_dB=round(duck_db, 2), voice_above_ducked_music_LU=round(vom, 2),
                   voice_LUFS=round(v_I, 2), ducked_music_LUFS=round(mdI, 2), music_base_db=round(base, 2),
                   pregain_dB=round(pregain, 2), loudnorm=js2.get("normalization_type"),
                   splices=[round(s, 4) for s in splices], checks={n: bool(b) for n, b in checks},
                   report=f"work/{slug}/audio/mix_report.md")
    (out / "mix_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")

    L = [f"# {cfg.get('title', slug)} - audio mix report\n",
         f"Rebuild: `python -m reel mix {slug}` (reads reel.yaml, voice.wav and sfx.json fresh every run).\n",
         "Params: total %.3f s, voice_end %.3f s%s; music `%s` (%s mode).\n"
         % (TOTAL, VOICE_END, ", logo_hit %.3f s" % LOGO_HIT if LOGO_HIT is not None else "", music_path.name, mu["mode"]),
         "**Checks:** " + "; ".join("%s %s" % (n, pf(b)) for n, b in checks) + "\n",
         "## Master (`mix.wav`, 48 kHz stereo, 24-bit)\n", "| metric | value | target |", "|---|---|---|",
         "| Integrated | %.1f LUFS | %.1f +/-0.5 |" % (fin["I"], TI), "| LRA | %.1f LU | - |" % fin["LRA"],
         "| True peak | %.1f dBTP | <= %.1f |" % (fin["TP"], TTP), "| Sample peak | %.2f dBFS | - |" % peak_s,
         "| Clipped samples (>= 0 dBFS) | %d | 0 |" % nclip,
         "| Duration | %.3f s (%d samples) | %.3f |" % (dur_out, len(mix_chk), TOTAL),
         "\nloudnorm pass 1 input: I %s, TP %s, LRA %s, thresh %s; pass 2 normalization_type: **%s** (output I %s, TP %s)."
         % (js["input_i"], js["input_tp"], js["input_lra"], js["input_thresh"], js2.get("normalization_type"),
            js2["output_i"], js2["output_tp"]),
         "Chain before loudnorm: %+.2f dB pre-gain -> %s -> alimiter %.1f dBFS at 192 kHz (4x oversampled).\n"
         % (pregain, M["bus_comp"], float(M["limit_db"])),
         "## Voice clarity\n", "| metric | value | target | result |", "|---|---|---|---|",
         "| Voice stem vs ducked music over speech span 0-%.2f s | %.1f LUFS vs %.1f LUFS = **%.1f LU** | >= %.0f LU | %s |"
         % (VOICE_END, v_I, mdI, vom, CK["voice_over_music_lu"], pf(vom >= float(CK["voice_over_music_lu"]))),
         "| Music duck during speech (same music, unducked vs ducked) | **%.1f dB** | >= %.0f dB | %s |"
         % (duck_db, CK["duck_db"], pf(duck_db >= float(CK["duck_db"]))),
         "\nMusic bed: base gain %.1f dB%s, EQ `%s`, end-card lift %+.1f dB from voice_end%s.\n"
         % (base, " (solved for %.1f LU separation)" % float(target_sep) if target_sep is not None else "",
            mu.get("eq") or "none", lift_db, "; voice stem set to %.1f LUFS" % float(mx["voice_ref_lufs"])
            if mx.get("voice_ref_lufs") is not None else ""),
         "## Ducking (music stem, mono-summed RMS, pre-master levels)\n", "%s.\n" % sc,
         "| window | music before duck | music after duck | reduction |", "|---|---|---|---|",
         "| during speech (%.1f s) | %.1f dBFS | %.1f dBFS | %.1f dB |" % (duck["speech_s"], duck["raw_speech"], duck["duck_speech"], duck_db)]
    if duck["free_in_s"] == 0:
        L.append("| speech-free pauses inside 0-%.2f s | none >= 0.45 s | - | - |" % VOICE_END)
    else:
        L.append("| speech-free pauses > 0.45 s inside 0-%.2f s (%.1f s) | %.1f dBFS | %.1f dBFS | %.1f dB |"
                 % (VOICE_END, duck["free_in_s"], duck["raw_free"], duck["duck_free"], duck["raw_free"] - duck["duck_free"]))
    L += ["| end card %.2f-%.2f s (no speech) | %.1f dBFS | %.1f dBFS | %.1f dB |"
          % (ec0, TOTAL - fo / SR, duck["raw_end"], duck["duck_end"], duck["raw_end"] - duck["duck_end"]),
          "\nPer-second gain reduction 0-%d s (dB): " % int(VOICE_END) + ", ".join("%.0f" % g for g in gr) + "\n",
          "## Music edit\n"]
    if grid_info:
        g = grid_info
        L += ["- Beat grid: %.2f BPM source, max grid residual %.3f s; start->hit %d beats (%s mode) -> varispeed x%.5f (%+.1f cents), %.2f BPM on the timeline."
              % (g["bpm_source"], g["grid_residual_max"], g["beats_start_to_hit"], g["mode"], g["speed"],
                 1200 * np.log2(g["speed"]), g["bpm_timeline"]),
              "- Source %.3f s (beat %s) at 0:00; final hit source %.3f s (beat %s) on logo_hit %.3f s; splice at **%.3f s** into source %.3f s (%s bars before the hit). Grid: `music_grid.json`."
              % (g["source_start"], mu["start_beat"], g["source_hit"], mu["end_beat"], LOGO_HIT, g["splice"],
                 g["source_section2"], mu["ending_bars"])]
    else:
        L.append("Sections (timeline <- source): " + "; ".join("%.3f <- %.3f" % (float(a), float(b)) for a, b in mu["sections"])
                 + "; %.0f ms equal-power crossfades centred on each splice." % (float(mu["xfade"]) * 1000))
    for t0, lm, rm_, lx, rx, ok in sp_rows:
        L.append("- Splice %.3f s: max step +/-50 ms music %.4f (same source unedited: %.4f), master %.4f (99.9th pct +/-8 s: %.4f): %s"
                 % (t0, lm, rm_, lx, rx, "no click" if ok else "CHECK: step above reference"))
    L += ["", "## SFX\n"]
    if logo_on and LOGO_HIT is not None:
        L.append("Logo hit (%s): onset %.3f s, peak %.3f s vs logo_hit %.3f s (onset %+.0f ms)."
                 % (mx["logo_file"], logo_on[0][0], logo_on[0][1], LOGO_HIT, (logo_on[0][0] - LOGO_HIT) * 1000))
    L += ["SFX max 400 ms RMS during speech %.1f dBFS vs voice %.1f dBFS; SFX sample peak (0-%.2f s) %.1f dBFS vs voice %.1f dBFS.\n"
          % (sfx_peak_mom, v_peak_mom, VOICE_END, sfx_pk, v_pk),
          "| t (s) | file | gain dB | kept (s) | peak after gain dBFS |", "|---|---|---|---|---|"]
    for ev, gain, ln_s, pk in placed:
        L.append("| %.3f | %s | %g | %.3f%s | %.1f |" % (float(ev["t"]), ev["file"], gain, ln_s,
                                                         " (trim)" if ev.get("dur") else "", pk))
    L.append("\nPlaced %d of %d events. Missing files: %s\n" % (len(placed), len(events),
             ", ".join(e["file"] for e in missing) if missing else "none"))
    (out / "mix_report.md").write_text("\n".join(L), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    log("\n".join(L[3:13]))
    log("voice %.1f LU above music, duck %.1f dB -> %s" % (vom, duck_db, mix_path))
    if missing:
        warn("missing SFX files:", ", ".join(sorted({e["file"] for e in missing})))
    return summary
