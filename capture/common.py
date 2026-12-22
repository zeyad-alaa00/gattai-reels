"""Shared capture technique for every flow.

The proven recipe (used for the first three reels):
- viewport 1920x1080 at device_scale_factor 2, so each PNG is 3840x2160 and survives 2-3x macro zooms;
- before each snapshot: network idle (best effort), finite CSS/WAAPI animations finished, a short wait,
  then a double requestAnimationFrame so the frame is really painted;
- scrollbars and the text caret hidden;
- after EVERY snapshot the set's manifest.json is rewritten with the focus bbox (CSS px, 1920x1080 frame),
  scrollY, url, a note, and the bboxes of any e-mail / phone number visible in the viewport (`pii`).
  HyperFrames then animates eased zooms, cursor glides and clicks over the real states.

Safety:
- the app URL comes from env GATTAI_APP_URL (default http://localhost:5175);
- credentials come only from capture/.env (gitignored) or the environment, never from code;
- login refuses any host that is not localhost / 127.0.0.1 / ::1 / *.localhost / *.test unless the user
  sets GATTAI_ALLOW_REMOTE=1, and it ALWAYS refuses gattai.ai production hosts.
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from reel import paths  # noqa: E402

HERE = Path(__file__).resolve().parent
ENV_FILE = HERE / ".env"
VIEWPORT = {"width": 1920, "height": 1080}
MOBILE_VIEWPORT = {"width": 1080, "height": 1920}
DPR = 2
HIDE_CSS = "::-webkit-scrollbar{display:none!important} *{scrollbar-width:none!important; caret-color:transparent}"
DEFAULT_APP_URL = "http://localhost:5175"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]"}
# Production hosts that must never receive credentials, whatever the env says.
PRODUCTION_SUFFIXES = ("gattai.ai",)
TEST_LABELS = ("staging", "stage", "dev", "test", "qa", "sandbox", "preview")


# --------------------------------------------------------------------------- config / credentials

def load_env() -> dict:
    """capture/.env (KEY=VALUE, '#' comments) overlaid by real environment variables. Never printed."""
    vals: dict[str, str] = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip().strip('"').strip("'")
    for k, v in os.environ.items():
        if k.startswith("GATTAI_"):
            vals[k] = v
    return vals


def app_url() -> str:
    return load_env().get("GATTAI_APP_URL", DEFAULT_APP_URL).rstrip("/")


def is_local_host(host: str) -> bool:
    host = (host or "").lower().strip("[]")
    return host in {"localhost", "127.0.0.1", "::1"} or host.endswith(".localhost") or host.endswith(".test")


def is_production_host(host: str) -> bool:
    host = (host or "").lower().rstrip(".")
    for suf in PRODUCTION_SUFFIXES:
        if host == suf or host.endswith("." + suf):
            first = host[: -len(suf) - 1].split(".")[0] if host != suf else ""
            # staging.gattai.ai style test environments are not production; everything else is.
            # exact label, or label + digits/hyphen suffix (staging2, dev-eu); 'devops' or 'testimonials' do not count
            return not (first and any(re.fullmatch(re.escape(t) + r"(\d+|-[a-z0-9-]+)?", first) for t in TEST_LABELS))
    return False


def check_host(url: str, purpose: str = "login") -> None:
    """Raise unless `url` is a host we may type credentials into."""
    host = urlparse(url).hostname or ""
    if is_production_host(host):
        raise SystemExit(f"Refusing to {purpose} on production host '{host}'. Captures run on the local demo only.")
    if is_local_host(host):
        return
    if load_env().get("GATTAI_ALLOW_REMOTE") == "1":
        print(f"[capture] GATTAI_ALLOW_REMOTE=1: allowing {purpose} on '{host}'", flush=True)
        return
    raise SystemExit(f"Refusing to {purpose} on '{host}': only localhost/127.0.0.1/*.test are allowed. "
                     "Set GATTAI_ALLOW_REMOTE=1 yourself if this is a test environment you own.")


def credentials() -> tuple[str, str]:
    env = load_env()
    email, pw = env.get("GATTAI_EMAIL", ""), env.get("GATTAI_PASSWORD", "")
    if not email or not pw or pw.startswith("change-me"):
        raise SystemExit("No test account. Copy capture/.env.example to capture/.env and fill GATTAI_EMAIL / "
                         "GATTAI_PASSWORD (a fictional account on your local demo), or run "
                         "`python -m capture.account signup` to create one.")
    return email, pw


# --------------------------------------------------------------------------- browser

def launch(p, mobile: bool = False, dpr: int = DPR, **ctx_kw):
    """Chromium with the capture viewport. GATTAI_HEADED=1 shows the window (useful when debugging a flow)."""
    headed = load_env().get("GATTAI_HEADED") == "1"
    browser = p.chromium.launch(headless=not headed)
    ctx = browser.new_context(viewport=MOBILE_VIEWPORT if mobile else VIEWPORT, device_scale_factor=dpr, **ctx_kw)
    page = ctx.new_page()
    return browser, ctx, page


def hide_chrome(page) -> None:
    page.add_style_tag(content=HIDE_CSS)


def goto(page, route: str, base: str | None = None, wait_ms: int = 1200) -> None:
    base = base or app_url()
    page.goto(base + route if route.startswith("/") else route, wait_until="networkidle")
    page.wait_for_timeout(wait_ms)
    hide_chrome(page)


def login(page, base: str | None = None) -> None:
    """Sign in to the app with the test account from capture/.env. Host-guarded twice (before load and before typing)."""
    base = base or app_url()
    check_host(base, "log in")
    email, pw = credentials()
    page.goto(f"{base}/login", wait_until="networkidle")
    if "/login" not in page.url:
        return  # already signed in (storage state)
    check_host(page.url, "type credentials")  # the page may have redirected somewhere else
    page.get_by_label(re.compile("email", re.I)).first.fill(email)
    page.get_by_label("Password", exact=True).fill(pw)
    page.get_by_role("button", name=re.compile("sign in|log in", re.I)).first.click()
    page.wait_for_url(re.compile(r"^(?!.*/login).*$"), timeout=30000)
    page.wait_for_timeout(1500)


def read_only(page, base: str | None = None, allow=("/auth/token/refresh",)) -> list:
    """Abort every non-GET request (and any request to another origin). Returns the list of blocked requests."""
    base = base or app_url()
    blocked: list[str] = []

    def guard(route):
        req = route.request
        if not req.url.startswith(base):
            blocked.append(req.method + " " + req.url)
            return route.abort()
        if req.method in ("GET", "HEAD", "OPTIONS") or any(a in req.url for a in allow):
            return route.continue_()
        blocked.append(req.method + " " + req.url.replace(base, ""))
        return route.abort()

    page.route("**/*", guard)
    return blocked


# --------------------------------------------------------------------------- geometry / waiting

def bbox(loc):
    """CSS-px bbox of a locator (or a dict from `up`). None if not visible."""
    if loc is None:
        return None
    if isinstance(loc, dict):
        return {k: v for k, v in loc.items() if k in ("x", "y", "width", "height")}
    try:
        b = loc.bounding_box()
    except Exception:
        return None
    return None if not b else {k: round(v, 1) for k, v in b.items()}


def up(loc, *needles, max_w: int = 1900):
    """Climb from `loc` to the smallest ancestor whose text contains every needle; return its bbox + text."""
    h = loc.element_handle()
    return h.evaluate("""(e, a) => { const [ns, mw] = a; let x = e;
        while (x && !(ns.every(n => x.innerText.toLowerCase().includes(n.toLowerCase())) && x.getBoundingClientRect().width <= mw)) x = x.parentElement;
        if (!x) return null; const r = x.getBoundingClientRect();
        return {x: Math.round(r.x*10)/10, y: Math.round(r.y*10)/10, width: Math.round(r.width*10)/10,
                height: Math.round(r.height*10)/10, text: x.innerText.replace(/\\s+/g,' ').trim()}; }""",
                      [list(needles), max_w])


def txt(loc) -> str:
    return re.sub(r"\s+", " ", loc.inner_text()).strip()


def btn(page, pattern: str):
    """First button / tab / link whose accessible name matches `pattern` (regex, case-insensitive)."""
    for role in ("button", "tab", "link"):
        l = page.get_by_role(role, name=re.compile(pattern, re.I))
        if l.count():
            return l.first
    return page.get_by_text(re.compile(pattern, re.I)).first


def scroll_to(page, loc, y_frac: float = 0.3, wait_ms: int = 450) -> None:
    """Scroll so the top of `loc` sits at y_frac of the viewport height."""
    b = loc.bounding_box()
    vh = page.viewport_size["height"]
    page.evaluate(f"window.scrollBy(0, {b['y'] - vh * y_frac})")
    page.wait_for_timeout(wait_ms)


def center_on(page, loc, wait_ms: int = 900) -> None:
    page.evaluate("(el)=>el.scrollIntoView({block:'center'})", loc.element_handle())
    page.wait_for_timeout(wait_ms)


def wait_text(page, pattern: str, timeout: float = 60) -> bool:
    t = time.time()
    while time.time() - t < timeout:
        if page.locator(f"text=/{pattern}/i").count():
            return True
        page.wait_for_timeout(300)
    return False


def wait_for(page, cond, timeout: float = 120, step: int = 500) -> bool:
    t = time.time()
    while time.time() - t < timeout:
        if cond():
            return True
        page.wait_for_timeout(step)
    return False


def settle(page, extra_ms: int = 250) -> None:
    """Network idle (best effort) -> running finite animations done -> wait -> double rAF."""
    try:
        page.wait_for_load_state("networkidle", timeout=10000)
    except Exception:
        pass
    for _ in range(30):
        busy = page.evaluate("() => document.getAnimations().filter(a => a.playState === 'running' && "
                             "isFinite(a.effect?.getComputedTiming?.().endTime ?? Infinity)).length")
        if not busy:
            break
        page.wait_for_timeout(100)
    page.wait_for_timeout(extra_ms)
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")


# --------------------------------------------------------------------------- personal data in the frame

PII_JS = r"""() => {
  const em = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g;
  const ph = /\+?\d[\d ()-]{7,}\d/g;
  const out = [];
  const vis = r => r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = w.nextNode())) {
    const t = n.nodeValue; if (!t) continue;
    for (const [kind, re] of [["email", em], ["phone", ph]]) {
      re.lastIndex = 0; let m;
      while ((m = re.exec(t))) {
        if (kind === "phone" && !/\+/.test(m[0]) && m[0].replace(/\D/g, "").length < 9) continue;
        const rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
        for (const r of rg.getClientRects()) if (vis(r))
          out.push({kind, text_len: m[0].length, x: Math.round(r.x), y: Math.round(r.y), width: Math.round(r.width), height: Math.round(r.height)});
      }
    }
  }
  for (const el of document.querySelectorAll("input,textarea")) {
    const v = el.value || ""; const r = el.getBoundingClientRect(); em.lastIndex = 0;
    if (vis(r) && (em.test(v) || /\+?\d[\d ()-]{8,}\d/.test(v)))
      out.push({kind: "input-value", x: Math.round(r.x), y: Math.round(r.y), width: Math.round(r.width), height: Math.round(r.height)});
  }
  return out;
}"""
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def redact(text: str) -> str:
    return EMAIL_RE.sub("[email]", text or "")


# --------------------------------------------------------------------------- recorder (PNG + manifest)

class Recorder:
    """Writes `<shot>__NN_<name>.png` into screens/<set_name>/ and rewrites manifest.json after every snap.

    Manifest shape: {"<shot>": [{"img", "name", "focus", "scrollY", "url", "note", "pii", ...extra}], "_meta": ...}
    `focus` and `pii` boxes are CSS px in the 1920x1080 frame (multiply by 2 for PNG pixels).
    """

    def __init__(self, set_name: str, out: Path | None = None, base: str | None = None):
        self.out = Path(out) if out else paths.screens_dir(set_name)
        self.out.mkdir(parents=True, exist_ok=True)
        self.path = self.out / "manifest.json"
        self.base = base if base is not None else app_url()
        self.man = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}

    def save(self) -> None:
        self.path.write_text(json.dumps(self.man, indent=1, ensure_ascii=False), encoding="utf-8")

    def reset(self, *shots: str) -> None:
        """Forget earlier takes of these shots (entries and PNGs) so numbering restarts at 00."""
        for s in shots:
            self.man.pop(s, None)
            for f in self.out.glob(f"{s}__*.png"):
                f.unlink()
        self.save()

    def meta(self, key: str, value) -> None:
        self.man[key] = value
        self.save()

    def snap(self, page, shot: str, name: str, focus=None, note: str = "", settle_ms: int = 250, **extra) -> Path:
        settle(page, settle_ms)
        path = self.out / f"{shot}__{len(self.man.get(shot, [])):02d}_{name}.png"
        page.screenshot(path=str(path))
        url = page.url.replace(self.base, "") if self.base else page.url
        rec = {"img": path.name, "name": name, "focus": bbox(focus), "scrollY": page.evaluate("scrollY"),
               "url": url, "note": redact(note), "pii": page.evaluate(PII_JS)}
        rec.update(extra)
        self.man.setdefault(shot, []).append(rec)
        self.save()
        flag = f" pii={len(rec['pii'])}" if rec["pii"] else ""
        print(f"  [{shot}] {path.name}{flag}", flush=True)
        return path


# --------------------------------------------------------------------------- cursor + typing

def ease_in_out_cubic(t: float) -> float:
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


class Cursor:
    """Moves the real mouse along an eased path so hover states fire the way a human would trigger them.

    Headless screenshots do not draw the pointer; HyperFrames draws it from the focus bbox. The glide still
    matters: it triggers :hover on everything under the path and keeps tooltips/transitions honest.
    """

    def __init__(self, page, start=(1919, 1079)):
        self.page = page
        self.x, self.y = start

    def park(self) -> None:
        """Move out of the way (bottom-right corner) so no hover state leaks into a 'clean' frame."""
        self.move_to(1919, 1079, ms=0)

    def move_to(self, x: float, y: float, ms: int = 650, fps: int = 60, ease=ease_in_out_cubic) -> None:
        steps = max(1, int(ms / 1000 * fps))
        x0, y0 = self.x, self.y
        for i in range(1, steps + 1):
            k = ease(i / steps)
            self.page.mouse.move(x0 + (x - x0) * k, y0 + (y - y0) * k)
            if ms:
                self.page.wait_for_timeout(ms / steps)
        self.x, self.y = x, y

    def glide(self, loc, ms: int = 650, anchor=(0.5, 0.5)) -> dict | None:
        """Glide to a point inside `loc` (default centre). Returns its bbox."""
        b = bbox(loc)
        if not b:
            return None
        self.move_to(b["x"] + b["width"] * anchor[0], b["y"] + b["height"] * anchor[1], ms=ms)
        return b

    def click(self, loc, ms: int = 650, settle_ms: int = 600) -> None:
        self.glide(loc, ms)
        self.page.mouse.down(); self.page.wait_for_timeout(60); self.page.mouse.up()
        self.page.wait_for_timeout(settle_ms)


def type_snapped(rec: Recorder, page, field, text: str, shot: str, every: int = 2, prefix: str = "type",
                 delay_ms: int = 35) -> None:
    """Type `text` into `field` char by char and snap every `every` characters (+ the last one).

    The resulting frames are the 'typing' animation in the reel: HyperFrames steps through them.
    """
    field.click()
    for i, ch in enumerate(text):
        field.press_sequentially(ch, delay=delay_ms)
        if i % every == every - 1 or i == len(text) - 1:
            rec.snap(page, shot, f"{prefix}{i:02d}", field, settle_ms=60)


def type_words(field, text: str, words_per_chunk: int = 4, delay_ms: int = 12):
    """Type in word chunks (no snapshots). Yields the chunk index after each chunk so callers can snap."""
    words = text.split(" ")
    field.click()
    for i in range(0, len(words), words_per_chunk):
        field.press_sequentially(" ".join(words[i:i + words_per_chunk]) + (" " if i + words_per_chunk < len(words) else ""),
                                 delay=delay_ms)
        yield i


def steps_from(argv: list[str], valid: list[str], default: list[str] | None = None) -> list[str]:
    """Steps named on the command line (validated), or `default` (all valid steps if None)."""
    steps = [a for a in argv if not a.startswith("-")] or list(default if default is not None else valid)
    bad = [s for s in steps if s not in valid]
    if bad:
        raise SystemExit(f"Unknown step(s) {bad}. Choose from: {' '.join(valid)}")
    return steps
