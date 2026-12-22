"""Deliverables + QA: `python -m reel finalize <slug>` -> work/<slug>/out/.

1. final_9x16.mp4: silent render + mix.wav, libx264 High, preset slow, CRF 17, yuv420p, 30 fps,
   BT.709 tags (primaries/trc/matrix, tv range), AAC 320 kb/s 48 kHz, +faststart; cut to the reel
   length (hf root data-duration) / the shortest stream.
2. captions.srt from the caption clips (class "clip cap") of work/<slug>/hf/index.html.
3. timeline.otio: V1 presenter segments (source in/out on the camera files), V2 HyperFrames
   cutaway scenes, A1 the mix.
4. contact_sheet.png: one frame every 2 s with a timestamp; safe-zone QA frames
   (top 220 / right 120 / bottom 250 px tinted red) at every scene start, caption start and near
   the end -> work/<slug>/qa/sz_*.jpg + safezone_sheet.jpg.
5. qa_report.json: ffprobe of the delivery file, integrated loudness + true peak (ebur128),
   blackdetect, freezedetect, caption/frame counts, the mix summary and (if `qa-captions` has
   run) the captions-vs-audio result.
6. preview_phone.mp4: 720x1280, 3.5 Mb/s (hardware encoder when available), AAC 160 kb/s.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from . import common, config, media, paths
from .common import ReelError, log, warn

DEFAULTS = dict(video="render/video.mp4", crf=17, preset="slow", audio_bitrate="320k",
                safe_zone=dict(top=220, right=120, bottom=250), end_frames=[2.0, 0.3],
                contact_every=2.0, preview=dict(width=720, height=1280))


def settings(cfg: dict) -> dict:
    s = dict(DEFAULTS)
    for k, v in common.sub(cfg, "finalize").items():
        s[k] = {**s[k], **v} if isinstance(v, dict) and isinstance(s.get(k), dict) else v
    return s


def ts(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt(caps: list[tuple[float, float, str]]) -> str:
    return "".join(f"{i + 1}\n{ts(a)} --> {ts(a + d)}\n{t}\n\n" for i, (a, d, t) in enumerate(caps))


def write_otio(cfg: dict, slug: str, edl: dict, scenes: list, final, mix, total: float, dst) -> None:
    import opentimelineio as otio

    FPS = common.fps(cfg)
    rt = lambda s: otio.opentime.RationalTime(round(s * FPS), FPS)
    tl = otio.schema.Timeline(name=cfg.get("title", slug))
    v1 = otio.schema.Track(name="Presenter", kind=otio.schema.TrackKind.Video)
    cam0 = common.default_cam(cfg)
    for s in edl["segments"]:
        cam = s.get("cam", cam0)
        try:
            url = str(common.camera_path(cfg, cam))
        except FileNotFoundError:
            url = common.cameras(cfg)[cam]
        v1.append(otio.schema.Clip(name=f"{s['id']}{' ' + cam if 'cam' in s else ''} crop {s['crop']}",
                                   media_reference=otio.schema.ExternalReference(target_url=url),
                                   source_range=otio.opentime.TimeRange(rt(s["src_in"]), rt(s["dur"]))))
    v2 = otio.schema.Track(name="Cutaways (HyperFrames)", kind=otio.schema.TrackKind.Video)
    gfx = otio.schema.ExternalReference(target_url=str(final))
    cur = 0.0
    for sid, a, d in scenes:
        if a > cur:
            v2.append(otio.schema.Gap(source_range=otio.opentime.TimeRange(rt(0), rt(a - cur))))
        v2.append(otio.schema.Clip(name=sid, media_reference=gfx, source_range=otio.opentime.TimeRange(rt(a), rt(d))))
        cur = a + d
    a1 = otio.schema.Track(name="Mix", kind=otio.schema.TrackKind.Audio)
    a1.append(otio.schema.Clip(name="mix", media_reference=otio.schema.ExternalReference(target_url=str(mix)),
                               source_range=otio.opentime.TimeRange(rt(0), rt(total))))
    tl.tracks.extend([v1, v2, a1])
    otio.adapters.write_to_file(tl, str(dst))


def safe_zone_filter(sz: dict, w: int = 1080, h: int = 1920) -> str:
    t, r, b = int(sz["top"]), int(sz["right"]), int(sz["bottom"])
    return (f"drawbox=x=0:y=0:w={w}:h={t}:color=red@0.25:t=fill,"
            f"drawbox=x={w - r}:y=0:w={r}:h={h}:color=red@0.25:t=fill,"
            f"drawbox=x=0:y={h - b}:w={w}:h={b}:color=red@0.25:t=fill")


def run(slug: str, video: str | None = None) -> dict:
    cfg = config.load(slug)
    st = settings(cfg)
    W, H = common.size(cfg)
    FPS = common.fps(cfg)
    wd = paths.work_dir(slug)
    out = paths.work_dir(slug, "out")
    qa = paths.work_dir(slug, "qa")
    vid = Path(video) if video and Path(video).is_absolute() else wd / (video or st["video"])
    mix = wd / "audio" / "mix.wav"
    for f, how in ((vid, "render"), (mix, "mix")):
        if not f.exists():
            raise ReelError(f"{f} is missing. Run: python -m reel {how} {slug}")
    index = common.index_html(slug)
    total = common.root_duration(index) or media.duration(mix)
    final = out / "final_9x16.mp4"

    # 1. mux + delivery encode (always libx264 High CRF 17)
    log(f"finalize: encoding {final.name} ({total:.3f} s)")
    media.ffmpeg("-i", vid, "-i", mix, "-map", "0:v:0", "-map", "1:a:0",
                 "-c:v", "libx264", "-profile:v", "high", "-preset", st["preset"], "-crf", str(st["crf"]),
                 "-pix_fmt", "yuv420p", "-r", str(FPS), *media.BT709, "-color_range", "tv",
                 "-c:a", "aac", "-b:a", st["audio_bitrate"], "-ar", "48000", "-t", f"{total:.3f}", "-shortest",
                 "-movflags", "+faststart", final)

    # 2. captions
    caps = common.captions(index)
    (out / "captions.srt").write_text(srt(caps), encoding="utf-8")

    # 3. OTIO
    scenes = common.scenes(index)
    edl = common.load_edl(slug)
    write_otio(cfg, slug, edl, scenes, final, mix, media.duration(mix), out / "timeline.otio")

    # 4. contact sheet + safe-zone frames
    every = float(st["contact_every"])
    n = max(1, math.ceil(total / every))
    cols = 9 if n <= 27 else 8
    rows = math.ceil(n / cols)
    label = ""
    if media.has_filter("drawtext"):
        ff = media.font_file()
        fopt = f"fontfile='{media.filter_path(ff)}':" if ff else ""
        label = (f",drawtext={fopt}text='%{{pts\\:hms}}':x=4:y=4:fontsize=14:fontcolor=white:box=1:"
                 "boxcolor=black@0.6")
    media.ffmpeg("-i", final, "-vf", f"fps=1/{every:g},scale=216:-2{label},tile={cols}x{rows}",
                 "-frames:v", "1", out / "contact_sheet.png")
    for f in qa.glob("sz_*.jpg"):
        f.unlink()
    cut_times = sorted({0.2} | {a + 0.35 for _, a, _ in scenes} | {a + 0.2 for a, _, _ in caps}
                       | {round(total - float(e), 3) for e in st["end_frames"]})
    cut_times = [t for t in cut_times if 0 <= t < total]
    SZ = safe_zone_filter(st["safe_zone"], W, H)
    for i, t in enumerate(cut_times):
        media.ffmpeg("-ss", f"{t:.3f}", "-i", final, "-frames:v", "1", "-vf", f"{SZ},scale=360:-2",
                     qa / f"sz_{i:03d}_{t:06.2f}.jpg")
    from PIL import Image
    ims = [Image.open(f) for f in sorted(qa.glob("sz_*.jpg"))]
    if ims:
        c = 12
        w, h = ims[0].size
        sheet = Image.new("RGB", (c * w, math.ceil(len(ims) / c) * h))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % c) * w, (i // c) * h))
        sheet.save(qa / "safezone_sheet.jpg", quality=85)

    # 5. QA numbers
    probe = media.probe(final)
    lo = media.ebur128(final)
    det = media.run(["ffmpeg", "-hide_banner", "-nostats", "-i", final, "-vf",
                     "blackdetect=d=0.1:pix_th=0.05,freezedetect=n=-60dB:d=2.5", "-an", "-f", "null", "-"],
                    text=True, check=False).stderr
    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", det)
    freeze = re.findall(r"freeze_start: ([\d.]+)|freeze_end: ([\d.]+)", det)
    report = {"probe": probe, "integrated_LUFS": round(lo["I"], 1), "true_peak_dBTP": round(lo["TP"], 1),
              "black": black, "freeze": freeze, "captions": len(caps), "cut_frames": len(cut_times),
              "safe_zone": {**st["safe_zone"], "sheet": f"work/{slug}/qa/safezone_sheet.jpg"}}
    ms = wd / "audio" / "mix_summary.json"
    if ms.exists():
        report["mix"] = json.loads(ms.read_text(encoding="utf-8"))
    cq = qa / "captions_vs_audio.json"
    if cq.exists():
        report["captions_vs_audio"] = json.loads(cq.read_text(encoding="utf-8"))

    # 6. phone preview
    prev = out / "preview_phone.mp4"
    pv = st["preview"]
    base = ["-i", final, "-vf", f"scale={pv['width']}:{pv['height']}:flags=lanczos"]
    tail = ["-pix_fmt", "yuv420p", *media.BT709, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", prev]
    try:
        media.ffmpeg(*base, *media.encoder("preview"), *tail)
    except ReelError:
        media.ffmpeg(*base, *media.encoder("preview", "libx264"), *tail)
    report["preview_MB"] = round(prev.stat().st_size / 1e6, 1)
    (out / "qa_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")

    v = [s for s in probe["streams"] if s.get("width")][0]
    log(json.dumps({k: report[k] for k in ("integrated_LUFS", "true_peak_dBTP", "black", "freeze", "captions",
                                           "cut_frames", "preview_MB")}))
    log("video:", v["codec_name"], v.get("profile"), f'{v["width"]}x{v["height"]}', v["r_frame_rate"], v["pix_fmt"],
        v.get("color_primaries"), v.get("color_transfer"), v.get("color_space"), "dur", probe["format"]["duration"])
    problems = []
    if not (-15.0 <= lo["I"] <= -13.0):
        problems.append(f"loudness {lo['I']:.1f} LUFS outside -14 +/-1")
    if lo["TP"] > -1.5:
        problems.append(f"true peak {lo['TP']:.1f} dBTP above -1.5")
    if black:
        problems.append(f"black frames at {black}")
    if freeze:
        problems.append(f"frozen frames at {freeze}")
    for p in problems:
        warn(p)
    log(f"-> {out}  (look at {qa / 'safezone_sheet.jpg'} and contact_sheet.png)")
    return report
