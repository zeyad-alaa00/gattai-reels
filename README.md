# Gattai Reels

A kit for making Gattai's vertical marketing reels (Instagram, TikTok, LinkedIn). Each reel combines:
- iPhone footage of a presenter;
- real Gattai screens as animated floating cards;
- captions, music and the logo end card.

It's the same pipeline that made the JD Generator, OMA and Future of HR reels. You drive it by talking to Claude Code; the repo teaches Claude Code the style, the rules and every lesson learned.

> **بالعربي باختصار:** نزّل الريبو، شغّل ملف الـ setup مرة واحدة، حط فيديوهات الآيفون في فولدر `footage`، وافتح Claude Code في الفولدر وقوله: "اعمل ريل من الفيديو ده بالسكريبت ده". هيمشي على نفس الخطوات والستايل بتاع الفيديوهات اللي عملناها، وهيوريك خطة الأول قبل ما يبدأ.

## Quick start (macOS)

You need: macOS 14 Sonoma or newer (Apple Silicon or Intel), about 25 GB free disk and [Homebrew](https://brew.sh).
No GitHub account is needed: the repo is public. Run everything in **Terminal**.

**Easiest way:** open Claude Code and say: *"Clone https://github.com/zeyad-alaa00/gattai-reels.git to ~/gattai-reels, then read START_HERE.md there and follow it to set me up."* The agent does all of the steps below for you.

```bash
# 0. Once per Mac: Homebrew (skip if `brew --version` works) and Claude Code
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
#    (then run the two `eval ...` lines Homebrew prints, or open a new Terminal window)
curl -fsSL https://claude.ai/install.sh | bash      # Claude Code (see docs.claude.com if this changed)

# 1. Get the repo
git clone https://github.com/zeyad-alaa00/gattai-reels.git ~/gattai-reels
cd ~/gattai-reels

# 2. Install everything (Python 3.12, ffmpeg with zimg/libass, Node 22+, Playwright, HyperFrames + its Chrome)
bash setup/setup-mac.sh

# 3. Use the repo's Python in this Terminal, then download the music/SFX and the captured Gattai screens
source .venv/bin/activate
python -m reel fetch-audio
python -m reel fetch-screens

# 4. Put the iPhone .MOV files in ./footage (AirDrop, or Photos > File > Export > Export Unmodified Original),
#    then open Claude Code here
claude
```

Every new Terminal window: `cd ~/gattai-reels && source .venv/bin/activate` (or call `.venv/bin/python` directly).
If `setup-mac.sh` stops, read the last lines, fix that one thing (or paste them to Claude Code) and run it again;
it skips what is already done.

Then tell Claude Code, for example: *"Make the How Gattai Changes Lives reel from IMG_0688.MOV with this script: …"*. It will:
1. transcribe the footage;
2. write a plan and wait for your OK;
3. cut, animate, mix and check the reel;
4. hand you `work/<slug>/out/final_9x16.mp4`.

On Windows, use `setup\setup-windows.ps1` and `.venv\Scripts\python`.

## What's inside

| Folder | What |
|---|---|
| `CLAUDE.md` | Rules and the quality bar Claude Code follows in this repo |
| `docs/` | House settings, style bible (measured from the reference reels), motion recipes, workflow, gotchas, the plan for all five scripts, music licences |
| `reel/` | The pipeline: transcribe, find repeats, cut and colour the presenter, render, mix, finalize, QA (`python -m reel --help`) |
| `hf_kit/` | HyperFrames building blocks: UI cards with camera moves, cursor and clicks, word builds, pills, stat cards, captions, end card |
| `capture/` | Playwright kit that captures Gattai screens from the isolated demo or the public website |
| `projects/` | The finished reels (JD, OMA, Future of HR) as worked examples, plus `_template` for new ones |
| `brand/` | Logo, Inter fonts, colours |
| `.claude/` | Skills (make-reel, verify-captions, analyse-reference) and agents (screen-capture, audio-mixer, motion-designer, qa-reviewer) |
| `setup/` | One-command setup for macOS and Windows |

These are not in git (too big, private or licensed). You get them like this:

| Folder | How to get it |
|---|---|
| `footage/` | Your iPhone files |
| `screens/` | `reel fetch-screens` (from the GitHub release) |
| `assets/music`, `assets/sfx` | `reel fetch-audio` (downloads from Mixkit) |
| `work/` | Created by the build |

The three finished reels are attached to the [GitHub release v1.0](https://github.com/zeyad-alaa00/gattai-reels/releases/tag/v1.0) for reference.

## Rules that matter
- Real Gattai UI only, from the isolated demo with fictional data or the public website. Never production, never customer data. No personal data on screen.
- Captions are checked against the audio by the tools, not by ear alone.
- Music: Mixkit (free, commercial use, no sign-up). No Pixabay Music.
- Nothing gets posted automatically. You publish the reels yourself.
