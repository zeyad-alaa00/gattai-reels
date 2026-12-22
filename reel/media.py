"""ffmpeg/ffprobe helpers, the house colour settings, and hardware encoder/decoder selection.

Everything that shells out to ffmpeg goes through :func:`run`, which sets TMP/TEMP/TMPDIR to
``work/_tmp`` (system temp drives can be tiny) and raises :class:`ReelError` with ffmpeg's last
lines on failure.
"""
from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from . import paths
from .common import ReelError

# ----------------------------------------------------------------------------- colour
#: iPhone HLG (BT.2020, arib-std-b67) -> Rec.709 SDR. Setting "C", picked by Zeyad 2026-12-21:
#: linearise at 203 nits, hable tone curve without desaturation, back to BT.709 limited range.
TONEMAP_C = ("zscale=t=linear:npl=203:tin=arib-std-b67:pin=bt2020:min=bt2020nc,format=gbrpf32le,"
             "zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
#: Named tone-maps usable as `look.tonemap` in reel.yaml. "none" = SDR footage.
TONEMAPS = {"C": TONEMAP_C, "none": "format=yuv420p"}
#: Light house grade (JD / Future of HR). OMA uses sat 0.88 and less red (see its reel.yaml).
GRADE = "eq=contrast=1.06:saturation=0.9:gamma=0.98,colorbalance=bs=0.03:bm=0.01:rh=-0.01,unsharp=5:5:0.6:5:5:0"
#: BT.709 tags written on every video file we encode.
BT709 = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
#: Voice chain used on JD and OMA (Future of HR adds presence, see its reel.yaml).
VOICE_CHAIN = ("highpass=f=80,afftdn=nr=10:nf=-45,equalizer=f=6500:t=q:w=2:g=-2,"
               "equalizer=f=180:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.5:g=1.5,"
               "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3")
#: Filters the pipeline cannot work without (checked by `doctor`).
REQUIRED_FILTERS = ["zscale", "tonemap", "sidechaincompress", "loudnorm", "afftdn",
                    "ebur128", "alimiter", "acompressor", "equalizer", "highpass", "aresample",
                    "blackdetect", "freezedetect", "drawbox", "tile", "concat"]
#: Nice-to-have filters (timestamps on the contact sheet).
OPTIONAL_FILTERS = ["drawtext", "subtitles"]


def tonemap(name_or_filter: str | None) -> str:
    """Resolve `look.tonemap` (a preset name like "C", or a literal filter chain)."""
    if not name_or_filter:
        return TONEMAP_C
    return TONEMAPS.get(str(name_or_filter), str(name_or_filter))


def crop(w: int, h: int, x: int, y: int) -> str:
    return f"crop={int(w)}:{int(h)}:{int(x)}:{int(y)}"


def crop_9x16(src_w: int, src_h: int, width: int, cx: float, cy: float) -> str:
    """A 9:16 crop box `width` px wide centred on (cx, cy), clamped inside the source frame.

    Use it to start a new crop: e.g. face centre (440, 1120) on a 1080x1920 frame, width 675
    gives a mid-shot like Future of HR crop A. Fine-tune by eye on a gridded frame.
    """
    w = int(round(width))
    h = int(round(w * 16 / 9))
    if w > src_w or h > src_h:
        raise ValueError("crop larger than the frame")
    x = int(round(min(max(cx - w / 2, 0), src_w - w)))
    y = int(round(min(max(cy - h / 2, 0), src_h - h)))
    return crop(w, h, x, y)


def picture_chain(tm: str, crop_f: str, grade: str, w: int = 1080, h: int = 1920, fps: int = 30) -> str:
    """tone-map -> crop -> lanczos scale to the reel size -> grade -> constant fps."""
    return f"{tm},{crop_f},scale={w}:{h}:flags=lanczos,{grade},fps={fps}"


# ----------------------------------------------------------------------------- running tools
def tool_env() -> dict:
    """Environment for child processes: temp files on the repo drive."""
    env = os.environ.copy()
    t = str(paths.tmp_dir())
    env["TMP"] = env["TEMP"] = env["TMPDIR"] = t
    return env


#: Homebrew `ffmpeg-full` (keg-only, has zimg) on Apple Silicon / Intel Macs.
_BREW_FULL = ["/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin"]


@lru_cache(maxsize=None)
def _tool(name: str) -> str:
    """ffmpeg/ffprobe to use: $REEL_FFMPEG / $REEL_FFPROBE, else the one on PATH; if that ffmpeg
    lacks zscale and Homebrew's ffmpeg-full is installed, use ffmpeg-full instead."""
    env = os.environ.get("REEL_" + name.upper())
    if env:
        return env
    full = [Path(d) / name for d in _BREW_FULL if (Path(d) / name).exists()]
    if full:
        try:
            out = subprocess.run([shutil.which("ffmpeg") or "ffmpeg", "-hide_banner", "-filters"],
                                 capture_output=True, text=True).stdout
        except OSError:
            out = ""
        if not re.search(r"^\s*\S+\s+zscale\s", out, re.M):
            return str(full[0])
    return name


def ffmpeg_bin() -> str:
    return _tool("ffmpeg")


def ffprobe_bin() -> str:
    return _tool("ffprobe")


def run(cmd: list, inp: bytes | None = None, check: bool = True, text: bool = False,
        cwd: str | Path | None = None) -> subprocess.CompletedProcess:
    """Run a command, capture stdout/stderr. On failure raise ReelError with the stderr tail."""
    cmd = [str(c) for c in cmd]
    if cmd[0] == "ffmpeg":
        cmd[0] = ffmpeg_bin()
    elif cmd[0] == "ffprobe":
        cmd[0] = ffprobe_bin()
    try:
        p = subprocess.run(cmd, input=inp, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=tool_env(), cwd=cwd)
    except FileNotFoundError as e:
        raise ReelError(f"{cmd[0]} not found on PATH ({e}). Run setup/ and `python -m reel doctor`.")
    if text:
        p = subprocess.CompletedProcess(p.args, p.returncode, p.stdout.decode("utf-8", "replace"),
                                        p.stderr.decode("utf-8", "replace"))
    if check and p.returncode != 0:
        err = p.stderr if isinstance(p.stderr, str) else p.stderr.decode("utf-8", "replace")
        tail = "\n".join(err.strip().splitlines()[-15:])
        raise ReelError(f"command failed ({p.returncode}): {' '.join(cmd[:12])} ...\n{tail}")
    return p


def ffmpeg(*args, inp: bytes | None = None) -> subprocess.CompletedProcess:
    """`ffmpeg -v error -y <args>`."""
    return run(["ffmpeg", "-v", "error", "-y", *args], inp=inp)


def probe(path: str | Path, entries: str = "stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,"
          "color_primaries,color_transfer,color_space,sample_rate,bit_rate:format=duration") -> dict:
    out = run(["ffprobe", "-v", "error", "-show_entries", entries, "-of", "json", path], text=True).stdout
    return json.loads(out)


def duration(path: str | Path) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
              text=True).stdout.strip()
    return float(out)


def ebur128(path: str | Path) -> dict:
    """Integrated loudness, LRA and true peak of a file: {"I", "LRA", "TP"}."""
    s = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
            text=True, check=False).stderr
    s = s[s.rfind("Summary:"):]
    if not s:
        raise ReelError(f"ebur128 failed on {path}")

    def g(pat):
        m = re.search(pat, s, re.S)
        return float(m.group(1)) if m and m.group(1) != "-inf" else float("-inf")

    return dict(I=g(r"I:\s+(-?[\d.]+|-inf) LUFS"), LRA=g(r"LRA:\s+(-?[\d.]+) LU"),
                TP=g(r"True peak:.*?Peak:\s+(-?[\d.]+|-inf) dBFS"))


# ----------------------------------------------------------------------------- capabilities
@lru_cache(maxsize=None)
def _listing(flag: str) -> str:
    try:
        return run(["ffmpeg", "-hide_banner", flag], text=True, check=False).stdout
    except ReelError:
        return ""


def has_filter(name: str) -> bool:
    return re.search(rf"^\s*\S+\s+{re.escape(name)}\s", _listing("-filters"), re.M) is not None


def check_filters(names: list[str] | None = None) -> dict[str, bool]:
    """{filter: available} for the filters the pipeline needs (default REQUIRED + OPTIONAL)."""
    return {n: has_filter(n) for n in (names or REQUIRED_FILTERS + OPTIONAL_FILTERS)}


@lru_cache(maxsize=None)
def has_soxr() -> bool:
    return "--enable-libsoxr" in run(["ffmpeg", "-hide_banner", "-version"], text=True, check=False).stdout


def _has_encoder(name: str) -> bool:
    return re.search(rf"^\s*V\S*\s+{re.escape(name)}\s", _listing("-encoders"), re.M) is not None


def _test_encode(name: str) -> bool:
    """Encode one 1080x1920 frame with `name`; True if the hardware is really there."""
    p = run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=gray:s=1080x1920:r=30:d=0.2",
             "-frames:v", "1", "-pix_fmt", "yuv420p", "-c:v", name, "-f", "null", "-"], check=False)
    return p.returncode == 0


def _hw_candidates() -> list[str]:
    if sys.platform == "darwin":
        return ["h264_videotoolbox"]
    if sys.platform.startswith("win"):
        return ["h264_qsv", "h264_amf", "h264_nvenc"]
    return ["h264_nvenc"]


@lru_cache(maxsize=None)
def hw_encoder() -> str | None:
    """The first working hardware H.264 encoder for this machine, or None.

    macOS: h264_videotoolbox. Windows: h264_qsv / h264_amf / h264_nvenc. Each must be listed by
    ffmpeg AND pass a 1-frame test encode. Set REEL_ENCODER=libx264 to force software.
    """
    forced = os.environ.get("REEL_ENCODER")
    if forced:
        return None if forced == "libx264" else forced
    for name in _hw_candidates():
        if _has_encoder(name) and _test_encode(name):
            return name
    return None


def encoder(mode: str = "intermediate", prefer: str | None = "auto") -> list[str]:
    """ffmpeg video-encoder arguments.

    mode "intermediate": near-lossless graded segments (libx264 CRF 10 slow, qsv global_quality 16,
    videotoolbox 40 Mb/s...). mode "preview": 3.5 Mb/s phone preview.
    prefer: "auto" (hardware if it works, else libx264), "libx264", or an encoder name.
    The final delivery encode does NOT use this: it is always libx264 High CRF 17.
    """
    name = hw_encoder() if prefer in (None, "auto") else prefer
    name = name or "libx264"
    if mode == "preview":
        br = ["-b:v", "3500k", "-maxrate", "3500k"]
        return {"libx264": ["-c:v", "libx264", "-preset", "medium", "-b:v", "3500k"],
                "h264_amf": ["-c:v", "h264_amf", "-quality", "quality", "-rc", "cbr", *br],
                "h264_qsv": ["-c:v", "h264_qsv", "-preset", "slow", *br],
                "h264_nvenc": ["-c:v", "h264_nvenc", "-preset", "p6", "-rc", "cbr", *br],
                "h264_videotoolbox": ["-c:v", "h264_videotoolbox", "-profile:v", "high", *br],
                }.get(name, ["-c:v", name, *br])
    return {"libx264": ["-c:v", "libx264", "-preset", "slow", "-crf", "10"],
            "h264_qsv": ["-c:v", "h264_qsv", "-global_quality", "16", "-preset", "slow"],
            "h264_amf": ["-c:v", "h264_amf", "-quality", "quality", "-rc", "cqp",
                         "-qp_i", "14", "-qp_p", "14", "-qp_b", "14"],
            "h264_nvenc": ["-c:v", "h264_nvenc", "-preset", "p6", "-rc", "constqp", "-qp", "14"],
            "h264_videotoolbox": ["-c:v", "h264_videotoolbox", "-profile:v", "high", "-b:v", "40M"],
            }.get(name, ["-c:v", name])


def _hwaccel_name() -> str | None:
    forced = os.environ.get("REEL_HWACCEL")
    if forced:
        return None if forced == "none" else forced
    acc = _listing("-hwaccels")
    if sys.platform == "darwin" and "videotoolbox" in acc:
        return "videotoolbox"
    if sys.platform.startswith("win") and "d3d11va" in acc:
        return "d3d11va"
    return None


@lru_cache(maxsize=None)
def _decode_ok(name: str, path: str) -> bool:
    p = run(["ffmpeg", "-v", "error", "-hwaccel", name, "-i", path, "-frames:v", "1", "-f", "null", "-"],
            check=False)
    return p.returncode == 0


def decode_args(path: str | Path | None = None, prefer: str | None = "auto") -> list[str]:
    """`-hwaccel videotoolbox` (mac) / `-hwaccel d3d11va` (Windows) when it decodes `path`, else [].

    The decoded frames come back to system memory, so the zscale tone-map works unchanged.
    REEL_HWACCEL=none (or presenter.hwaccel: none) turns it off.
    """
    if prefer == "none":
        return []
    name = _hwaccel_name() if prefer in (None, "auto") else prefer
    if not name:
        return []
    if path is not None and not _decode_ok(name, str(path)):
        return []
    return ["-hwaccel", name]


# ----------------------------------------------------------------------------- misc
def font_file() -> str | None:
    """A TTF for ffmpeg drawtext labels (system Arial/Helvetica, else None = fontconfig default)."""
    cands = []
    if sys.platform.startswith("win"):
        windir = os.environ.get("WINDIR", "C:/Windows")
        cands += [Path(windir) / "Fonts" / "arial.ttf", Path(windir) / "Fonts" / "segoeui.ttf"]
    elif sys.platform == "darwin":
        cands += [Path("/System/Library/Fonts/Supplemental/Arial.ttf"), Path("/Library/Fonts/Arial.ttf"),
                  Path("/System/Library/Fonts/Helvetica.ttc")]
    else:
        cands += [Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    cands += sorted(paths.brand_dir().glob("fonts/*.ttf"))
    for c in cands:
        if c.exists():
            return str(c)
    return None


def filter_path(p: str) -> str:
    """Escape a file path for use inside an ffmpeg filter option ('C:/x' -> 'C\\:/x')."""
    return str(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def machine() -> str:
    return f"{platform.system()} {platform.machine()} ({platform.platform()})"


def which(name: str) -> str | None:
    return shutil.which(name)
