"""Fetch the inputs that are not in git: music/SFX (from Mixkit) and the captured UI screens package.

    python -m capture fetch-audio                 # assets/music + assets/sfx from assets/manifest.json
    python -m capture fetch-screens               # screens/ from the GitHub release asset screens.zip
    python -m capture pack-screens [dir ...]      # (maintainer) scan for personal data and build dist/screens.zip

`python -m reel fetch-audio` / `fetch-screens` call the same functions.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from reel import paths  # noqa: E402

MANIFEST = paths.REPO / "assets" / "manifest.json"
SCREEN_SETS = ["jd_states", "oma_states", "future_states", "web_states"]
PUBLIC_SCREENS_URL = os.environ.get(
    "GATTAI_SCREENS_URL", "https://github.com/zeyad-alaa00/gattai-reels/releases/latest/download/screens.zip")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Referer": "https://mixkit.co/"})
    part = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(req, timeout=60) as r, open(part, "wb") as f:
        shutil.copyfileobj(r, f)
    part.replace(dest)


# --------------------------------------------------------------------------- audio

def fetch_audio(dest_root: Path | None = None, only: list[str] | None = None, force: bool = False) -> dict:
    """Download every music/SFX file listed in assets/manifest.json that is missing.

    dest_root: folder that receives music/ and sfx/ (default: the repo's assets/).
    only: restrict to these file names. Hash mismatches are reported, not fatal (Mixkit may re-encode).
    Returns {"downloaded": [...], "skipped": [...], "mismatch": [...], "failed": [...]}.
    """
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    root = Path(dest_root) if dest_root else paths.REPO / "assets"
    res = {"downloaded": [], "skipped": [], "mismatch": [], "failed": []}
    for item in man["files"]:
        name = Path(item["path"]).name
        if only and name not in only:
            continue
        dest = root / Path(item["path"]).relative_to("assets")
        if dest.exists() and not force:
            res["skipped"].append(name)
            continue
        try:
            _download(item["url"], dest)
        except Exception as e:  # network, 403, ...
            print(f"  FAILED {name}: {e}  ({item['url']})", flush=True)
            res["failed"].append(name)
            continue
        got = sha256(dest)
        if got != item["sha256"]:
            print(f"  WARNING {name}: sha256 differs from the copy used in the reels "
                  f"(Mixkit may have re-encoded it). Kept the download.", flush=True)
            res["mismatch"].append(name)
        else:
            print(f"  ok {name} ({dest.stat().st_size // 1024} KB)", flush=True)
        res["downloaded"].append(name)
    print(f"audio: {len(res['downloaded'])} downloaded, {len(res['skipped'])} already there, "
          f"{len(res['mismatch'])} hash warnings, {len(res['failed'])} failed -> {root}", flush=True)
    return res


def build_audio_manifest(src_assets: Path, licences_md: Path, out: Path = MANIFEST) -> dict:
    """(Maintainer) Write assets/manifest.json from a folder with music/ + sfx/ and the LICENCES.md table."""
    text = licences_md.read_text(encoding="utf-8")
    url_for = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) > 5 and re.match(r"^[\w.-]+\.(mp3|wav)$", cells[0]):
            urls = [c for c in cells if c.startswith("https://assets.mixkit.co/")]
            if urls:
                url_for[cells[0]] = {"url": urls[0], "row": cells}
    files = []
    for kind in ("music", "sfx"):
        for f in sorted((src_assets / kind).iterdir()):
            if f.suffix.lower() not in (".mp3", ".wav"):
                continue
            meta = url_for.get(f.name)
            if not meta:
                raise SystemExit(f"{f.name}: no direct Mixkit URL in {licences_md.name}")
            row = meta["row"]
            files.append({
                "kind": kind,
                "path": f"assets/{kind}/{f.name}",
                "url": meta["url"],
                "title": row[1] if kind == "music" else row[2],
                "mixkit_id": row[3],
                "licence": "Mixkit Stock Music Free License" if kind == "music" else "Mixkit Sound Effects Free License",
                "sha256": sha256(f),
                "size": f.stat().st_size,
            })
    data = {"source": "Mixkit (mixkit.co), no account needed. Licences: docs/MUSIC_LICENCES.md",
            "files": files}
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return data


# --------------------------------------------------------------------------- screens

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\+\d[\d ()-]{7,}\d|\b\d{3}[ -]\d{3}[ -]\d{4}\b")


def scan_screens(src: Path) -> dict:
    """Look for personal data in the text of a screens folder (manifests, READMEs) and count images
    whose manifest lists visible e-mails / phones (`pii` or `redact` boxes). Never prints passwords."""
    report = {"emails": {}, "phones": {}, "images_with_pii_boxes": {}, "files": 0}
    for f in sorted(src.rglob("*")):
        if f.suffix.lower() in (".json", ".md", ".txt"):
            report["files"] += 1
            t = f.read_text(encoding="utf-8", errors="replace")
            rel = f.relative_to(src).as_posix()
            for m in set(EMAIL_RE.findall(t)):
                report["emails"].setdefault(m, []).append(rel)
            for m in set(PHONE_RE.findall(t)):
                report["phones"].setdefault(m, []).append(rel)
            if f.name == "manifest.json":
                man = json.loads(t)
                imgs = [e["img"] for v in man.values() if isinstance(v, list) for e in v
                        if isinstance(e, dict) and (e.get("pii") or e.get("redact"))]
                if imgs:
                    report["images_with_pii_boxes"][rel] = imgs
    return report


def pack_screens(sources: list[Path] | None = None, out: Path | None = None) -> Path:
    """Build dist/screens.zip from screen-set folders (PNGs + manifest.json + *.md). Prints the PII scan."""
    out = Path(out) if out else paths.REPO / "dist" / "screens.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    roots = [Path(s) for s in sources] if sources else [paths.REPO / "screens"]
    sets = []
    for r in roots:
        for name in SCREEN_SETS:
            if (r / name).is_dir():
                sets.append(r / name)
        if r.name in SCREEN_SETS:
            sets.append(r)
    if not sets:
        raise SystemExit(f"no screen sets ({', '.join(SCREEN_SETS)}) under {roots}")
    for s in sets:
        rep = scan_screens(s)
        print(f"PII scan {s.name}: emails={list(rep['emails'])} phones={list(rep['phones'])} "
              f"images with pii boxes={sum(len(v) for v in rep['images_with_pii_boxes'].values())}", flush=True)
    tmp = out.with_suffix(".zip.part")
    n = 0
    with zipfile.ZipFile(tmp, "w") as z:
        for s in sets:
            for f in sorted(s.iterdir()):
                if f.suffix.lower() == ".png":
                    z.write(f, f"{s.name}/{f.name}", compress_type=zipfile.ZIP_STORED); n += 1
                elif f.name == "manifest.json" or f.suffix.lower() == ".md":
                    z.write(f, f"{s.name}/{f.name}", compress_type=zipfile.ZIP_DEFLATED); n += 1
    tmp.replace(out)
    print(f"wrote {out} ({n} files, {out.stat().st_size / 1e6:.1f} MB)", flush=True)
    return out


def _safe_extract(zpath: Path, dest: Path) -> int:
    dest = dest.resolve()
    n = 0
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            target = (dest / info.filename).resolve()
            if target != dest and dest not in target.parents:
                raise SystemExit(f"unsafe path in zip: {info.filename}")
            if info.is_dir():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)
            n += 1
    return n


def fetch_screens(force: bool = False) -> Path:
    """Get screens.zip (GitHub release of this repo via `gh`, else env GATTAI_SCREENS_ZIP = path or URL)
    and unzip it into screens/."""
    dest = paths.REPO / "screens"
    if not force and all((dest / s / "manifest.json").exists() for s in SCREEN_SETS):
        print(f"screens already present in {dest} (use --force to re-download)")
        return dest
    work = Path(tempfile.mkdtemp(prefix="screens_", dir=paths.tmp_dir()))
    zpath = work / "screens.zip"
    alt = os.environ.get("GATTAI_SCREENS_ZIP")
    try:
        if alt and not alt.startswith(("http://", "https://")):
            zpath = Path(alt).expanduser()
            if not zpath.exists():
                raise SystemExit(f"GATTAI_SCREENS_ZIP points to a missing file: {zpath}")
        elif alt:
            print("downloading", alt, flush=True)
            _download(alt, zpath)
        else:
            # The repo is public: a plain HTTPS download works without a GitHub account.
            print("downloading", PUBLIC_SCREENS_URL, "(about 150 MB) ...", flush=True)
            try:
                _download(PUBLIC_SCREENS_URL, zpath)
            except Exception as e:  # private repo or no network: try the GitHub CLI
                if not shutil.which("gh"):
                    raise SystemExit(f"download failed ({e}). Check the internet connection, or set "
                                     "GATTAI_SCREENS_ZIP to a local path / URL of screens.zip.")
                print(f"direct download failed ({e}); trying `gh release download` ...", flush=True)
                r = subprocess.run(["gh", "release", "download", "--pattern", "screens.zip", "--dir", str(work),
                                    "--clobber"], cwd=paths.REPO, capture_output=True, text=True)
                if r.returncode != 0:
                    raise SystemExit("gh release download failed:\n" + (r.stderr or r.stdout).strip() +
                                     "\nCheck `gh auth status`, or set GATTAI_SCREENS_ZIP.")
        n = _safe_extract(zpath, dest)
        print(f"unzipped {n} files into {dest}", flush=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return dest


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    cmd = argv[0] if argv else ""
    rest = argv[1:]
    if cmd == "fetch-audio":
        res = fetch_audio(force="--force" in rest)
        sys.exit(1 if res["failed"] else 0)
    elif cmd == "fetch-screens":
        fetch_screens(force="--force" in rest)
    elif cmd == "pack-screens":
        pack_screens([Path(a) for a in rest if not a.startswith("-")] or None)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
