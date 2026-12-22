# Gattai Reels: instructions for Claude Code

New teammate setting up? Follow `START_HERE.md` first.

This repo makes Gattai's short marketing reels (Instagram, TikTok and LinkedIn, 9:16, 1080×1920). Each reel has iPhone footage of a presenter, real Gattai UI shown as animated floating cards, captions, music and a logo end card. Three reels have been made with it already: `projects/01_jd`, `projects/02_oma` and `projects/04_future_of_hr`. Treat them as the standard to match.

## Read first, every session
1. `docs/PROJECT_SETTINGS.md`: the fixed house settings. Don't ask about them again.
2. `docs/STYLE_BIBLE.md`: what the reference reels measured, and the checklist every render must pass.
3. `docs/MOTION_RECIPES.md`: the animation recipes, with GSAP code.
4. `docs/GOTCHAS.md`: problems already solved. Check it before debugging anything.
5. `docs/WORKFLOW.md`: the stages and commands.

For a new reel, also read the closest finished project (its `reel.yaml`, `compose.py`, `notes.md` and `shot_list.md`) and copy its approach.

## How a reel is made (summary; details in docs/WORKFLOW.md)
`python -m reel new <slug>` → put the script in `projects/<slug>/script.md` → `transcribe` → `bursts` (find repeats/false starts) → choose segments in `reel.yaml` → `presenter` → capture or reuse UI screens → write `compose.py` → `compose` → `render` → `mix` → `finalize` → `qa-captions`. Everything lands in `work/<slug>/out/`.

## The approval gate
Before any editing on a new reel, write `projects/<slug>/PLAN.md`, then stop and wait for the user's approval. The plan covers:
- the chosen takes per script line, and why;
- a shot list (time, words, shot type, source, duration), with a cutaway every 3–5 s of presenter time;
- the screens to capture;
- the motion graphics;
- a music shortlist;
- risks.

## Quality bar (do not hand over a reel that fails any of these)
- Every caption matches the spoken words. Verify it yourself by re-transcribing the final mix (`qa-captions`) and listening to burst windows around every cut. The user may not be able to judge audio. Never claim "verified" without running the check.
- No repeated words or false starts left at a cut.
- Text clear of the safe zone (top 220, right 120, bottom 250 px) and of the face. Look at the safe-zone QA frames in `work/<slug>/qa/`.
- −14 ±1 LUFS, TP ≤ −1.5 dBTP, voice clearly above the music (≥ 12 LU).
- No black or frozen frames. H.264 High 1080×1920 30 fps yuv420p with BT.709 tags.
- Picture changes at least every ~2.5 s. Real UI only. Hard cuts plus 6–8-frame dissolves; no whip-pans or glitch effects.
- Compare frames side by side with the matching finished reel before handing over.

## Safety rules (binding)
- **No real personal data on screen.** Capture only from the isolated local demo with fictional data, or the public website read-only. Blur or fill any email, phone number or person's name that is not fictional.
- **Never sign in to production Gattai** or any customer organisation. Never touch UNRWA or other customer data. The user types any credentials themselves. Never print, store or commit passwords; `capture/.env` is gitignored.
- **Never modify Gattai's code, database, settings or deployments.** This repo only reads the UI.
- **Isolated demo rules:** never run `docker compose down -v`, never touch ports 5173/8001 or the Docker project named `gattai`, and never modify the demo repo. See `capture/README.md`.
- **Don't post or upload anything.** The user publishes the reels.
- **Don't send footage to any cloud API or paid service** without asking.
- Music and SFX come from free, commercially licensed sources only (Mixkit first). Ask before anything that costs money or needs an account. Never register tracks with Content ID.
- Ask before installing anything not in `setup/`.

## Technical notes
- Python package `reel/` (stages + CLI), `hf_kit/` (HyperFrames building blocks), `capture/` (Playwright screen capture). Run with the repo venv: `.venv/bin/python -m reel ...` (macOS) or `.venv\Scripts\python -m reel ...` (Windows). Wherever the docs say `python -m reel` / `python -m capture`, use that venv Python (on a Mac there is no bare `python` outside the venv; `python3` is the system one without the packages).
- macOS: ffmpeg must be Homebrew's `ffmpeg-full` (linked as `ffmpeg`) or the `homebrew-ffmpeg` tap build with zimg; plain `brew install ffmpeg` lacks zscale/libass/freetype. If `doctor` says a filter is missing, re-run `bash setup/setup-mac.sh`; don't install another ffmpeg by hand. Node must be 22.19+ (HyperFrames). The hardware encoder for intermediates is `h264_videotoolbox`, chosen automatically.
- HyperFrames is pinned to `0.10.59`. Run `npx --yes hyperframes@0.10.59 check` in `work/<slug>/hf` after every compose. Every timed element needs `data-start`, `data-duration`, `class="clip"` and an id.
- `work/`, `screens/`, `assets/music`, `assets/sfx` and `footage/` are gitignored. Fill them with `fetch-audio`, `fetch-screens`, and by copying footage into `footage/` (or setting `FOOTAGE_DIR`).
- Use the agents in `.claude/agents/` for parallel work (screen capture, audio mix, motion, QA) when the user asks for speed.
- Skills: `.claude/skills/make-reel` (the end-to-end flow), `.claude/skills/verify-captions`, `.claude/skills/analyse-reference`.
