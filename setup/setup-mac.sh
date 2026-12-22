#!/usr/bin/env bash
# One-time setup on macOS (Apple Silicon or Intel; macOS 14 Sonoma or newer recommended).
# Run from the repo folder:
#   bash setup/setup-mac.sh
# Safe to run again: it skips what is already installed.
#
# What it installs (all through Homebrew, nothing else):
#   python@3.12, node (>= 22.19, needed by HyperFrames), git, gh,
#   an ffmpeg WITH zimg (zscale = iPhone HDR tone-map), libass (subtitles), freetype (drawtext) and libsoxr,
#   then the repo's .venv (pip), Playwright's Chromium, and HyperFrames' pinned Chrome.
# Written for macOS's own bash 3.2 (no bash-4 features).
set -euo pipefail
cd "$(dirname "$0")/.."

HF_VERSION="0.10.59"
REQUIRED_FILTERS="zscale tonemap loudnorm sidechaincompress afftdn subtitles ebur128 alimiter acompressor drawtext"

say()  { printf '\n\033[1;36m== %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33mWARN: %s\033[0m\n' "$*"; }

# Read `ffmpeg -filters` into a variable first: piping it straight into `grep -q` under `pipefail`
# can report a filter that IS there as missing (grep exits early, ffmpeg gets SIGPIPE -> status 141).
ffmpeg_filters() { ffmpeg -hide_banner -filters 2>/dev/null || true; }
has_filter() { grep -Eq "[[:space:]]$1[[:space:]]" <<<"$2"; }
missing_filters() {
  local all f out=""
  all="$(ffmpeg_filters)"
  for f in $REQUIRED_FILTERS; do
    has_filter "$f" "$all" || out="$out $f"
  done
  printf '%s' "${out# }"
}

# Node.js >= 22.19 ? (HyperFrames' requirement)
node_ok() {
  command -v node >/dev/null 2>&1 || return 1
  node -e 'const [a,b]=process.versions.node.split(".").map(Number); process.exit(a>22||(a===22&&b>=19)?0:1)' 2>/dev/null
}

say "Homebrew"
if ! command -v brew >/dev/null 2>&1; then
  # Installed but not on PATH in this Terminal yet (fresh install, ~/.zprofile not re-read)?
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [ -x "$b" ]; then eval "$("$b" shellenv)"; break; fi
  done
fi
if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew is not installed. Install it first (paste this in Terminal and follow what it prints):"
  echo '  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
  echo "Then open a new Terminal window and run this script again."
  exit 1
fi
ARCH="$(uname -m)"
echo "  $(brew --version | head -1), macOS $(sw_vers -productVersion), $ARCH"
if [ "$ARCH" != "arm64" ]; then
  warn "Intel Mac: Homebrew has no ffmpeg bottles for Intel, so ffmpeg is compiled once (20-40 min)."
fi

say "Tools: python 3.12, node, git, gh"
brew list python@3.12 >/dev/null 2>&1 || brew install python@3.12
command -v git >/dev/null 2>&1 || brew install git
command -v gh  >/dev/null 2>&1 || brew install gh
if ! node_ok; then
  if brew list node >/dev/null 2>&1; then brew upgrade node || true; else brew install node; fi
  hash -r
fi
if node_ok; then
  echo "  ok  node $(node --version)"
else
  warn "HyperFrames needs Node.js 22.19+, but $(command -v node || echo 'node') is $(node --version 2>/dev/null || echo 'missing')."
  warn "Another Node (nvm / volta) comes first on PATH: run 'nvm install 22 && nvm alias default 22', or remove it."
fi

say "ffmpeg with zimg (zscale), libass (subtitles), freetype (drawtext), libsoxr"
hash -r
if command -v ffmpeg >/dev/null 2>&1; then MISSING="$(missing_filters)"; else MISSING="ffmpeg"; fi
if [ -n "$MISSING" ]; then
  echo "  current ffmpeg lacks: $MISSING"
  if [ "$ARCH" = "arm64" ]; then
    # Homebrew's plain `ffmpeg` formula has no zimg / libass / freetype / soxr since 2025.
    # `ffmpeg-full` (Homebrew core, bottled for Apple Silicon) has all of them. It is keg-only,
    # so link it in place of the plain one; `ffmpeg` on PATH is then the full build.
    brew install ffmpeg-full
    brew unlink ffmpeg >/dev/null 2>&1 || true
    brew link --force --overwrite ffmpeg-full
  else
    # Intel: build the homebrew-ffmpeg tap formula with just the extras we need.
    # It conflicts with the core formula of the same name, so remove that first.
    brew tap homebrew-ffmpeg/ffmpeg
    brew uninstall --ignore-dependencies ffmpeg >/dev/null 2>&1 || true
    brew install homebrew-ffmpeg/ffmpeg/ffmpeg --with-zimg --with-libsoxr
  fi
  hash -r
fi
echo "  using $(command -v ffmpeg || echo 'NO ffmpeg')"
ALL="$(ffmpeg_filters)"
for f in $REQUIRED_FILTERS; do
  if has_filter "$f" "$ALL"; then echo "  ok  $f"; else echo "  MISSING  $f"; fi
done
VER="$(ffmpeg -hide_banner -version 2>/dev/null || true)"
case "$VER" in *--enable-libsoxr*) echo "  ok  libsoxr" ;; *) echo "  MISSING  libsoxr (optional)" ;; esac
ENC="$(ffmpeg -hide_banner -encoders 2>/dev/null || true)"
case "$ENC" in *h264_videotoolbox*) echo "  ok  h264_videotoolbox (hardware encoder)" ;; esac

say "Python virtual environment (.venv)"
PY="$(brew --prefix python@3.12)/bin/python3.12"
# A .venv copied from Windows (Scripts\python.exe) or made with another Python is useless here.
if [ -d .venv ] && ! .venv/bin/python -c 'import sys; sys.exit(sys.version_info[:2] != (3, 12))' >/dev/null 2>&1; then
  echo "  .venv is not a macOS Python 3.12 venv: recreating it"
  rm -rf .venv
fi
[ -d .venv ] || "$PY" -m venv .venv
.venv/bin/python -m pip install --upgrade pip wheel >/dev/null
# --prefer-binary: on an older macOS, take an older wheel instead of compiling a source release.
.venv/bin/python -m pip install --prefer-binary -r requirements.txt
.venv/bin/python -m playwright install chromium

say "HyperFrames ${HF_VERSION} (renders the animation) and its pinned Chrome"
npx --yes "hyperframes@${HF_VERSION}" telemetry disable >/dev/null 2>&1 || true
npx --yes "hyperframes@${HF_VERSION}" browser ensure || warn "could not download HyperFrames' Chrome now; the first render will try again"
npx --yes "hyperframes@${HF_VERSION}" doctor || true

say "Folders"
mkdir -p footage assets/music assets/sfx screens work
[ -f capture/.env ] || cp capture/.env.example capture/.env

say "Check"
.venv/bin/python -m reel doctor || warn "doctor reported a FAIL above: fix it (or ask Claude Code) before making a reel"

cat <<'EOF'

Setup done. Next, in this Terminal:
  source .venv/bin/activate                 # after this, `python -m reel ...` works (once per Terminal window)
  python -m reel fetch-audio                # Mixkit music + SFX
  gh auth login                             # once, if you have not logged in to GitHub yet
  python -m reel fetch-screens              # captured Gattai UI screens (GitHub release)
  copy your iPhone .MOV files into ./footage
Then run `claude` in this folder and ask it to make a reel.
The first transcription downloads the Whisper model (about 1.6 GB) once.
EOF
