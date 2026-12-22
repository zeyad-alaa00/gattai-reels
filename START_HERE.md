# START HERE: setting up a new teammate (instructions for the AI agent)

You are an AI coding agent (Claude Code or similar) helping a new teammate set up this repo on their Mac and start making Gattai reels. Follow these steps in order.

## Who you are helping
- Usually **Islam**: one of the two presenters in the reels (with Logine) and Zeyad's partner on the Gattai project. Zeyad built this repo with Claude.
- **He is not a programmer and is new to GitHub.** Talk to him in **simple Egyptian Arabic**, one step at a time. Explain what each step does in one plain sentence, and never paste long logs at him.
- Run every command yourself, and fix problems yourself. Ask him only for what only he can do (see below).
- If the person is not Islam, ask their name and role, and adapt.

## What only the person can do (never try to do these for them)
- **Type their Mac password.** Homebrew and some installers ask for it in Terminal. Tell him exactly which line to paste into the **Terminal** app, and that the password stays invisible while he types it.
- Install the Xcode Command Line Tools when macOS shows a pop-up (he clicks "Install").
- Tell you where his iPhone footage is.
- Approve each reel's plan before editing starts.

## Step 1: Check the Mac
Run `sw_vers -productVersion`, `uname -m` and `df -h ~`. You need macOS 14 or newer and about 25 GB free (more is better). If something doesn't fit, explain it and stop.

## Step 2: Get the repo
The repo is public, so no GitHub account is needed:
```bash
git clone https://github.com/zeyad-alaa00/gattai-reels.git ~/gattai-reels
cd ~/gattai-reels
```
If `git` isn't there, macOS offers to install the Command Line Tools. Ask him to click Install, then retry.

## Step 3: Install everything
1. Homebrew comes first. If `brew --version` fails, ask him to paste this into Terminal and follow its prompts (it needs his password):
   ```
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```
   Then make sure brew is on your PATH (`eval "$(/opt/homebrew/bin/brew shellenv)"` on Apple Silicon).
2. Run `bash setup/setup-mac.sh`. It installs Python 3.12, an ffmpeg that has `zscale`, Node 22.19+, Playwright, and the pinned HyperFrames. It is safe to re-run. If it stops, read the last lines, fix that one thing, and run it again. Only install what the setup script installs; ask before anything else.
3. Then run:
   ```bash
   source .venv/bin/activate
   python -m reel fetch-audio     # Mixkit music + SFX (no account needed)
   python -m reel fetch-screens   # captured Gattai screens, about 150 MB
   python -m reel doctor          # must end with 0 FAIL
   ```

## Step 4: Footage
1. Ask where his iPhone `.MOV` files are (Photos, AirDrop folder, a drive).
2. Copy them into `~/gattai-reels/footage/`, keeping the original names (`IMG_0677.MOV` and so on). A renamed copy that *ends* with the camera name works too.
3. From Photos, the way to keep the HDR original is: File → Export → **Export Unmodified Original**.

## Step 5: Prove it works (strongly recommended)
If he has `IMG_0677.MOV` (the JD Generator take), rebuild the JD reel:
```bash
python -m reel all 01_jd
```
- It takes about 15–40 minutes; tell him it's normal.
- Compare `work/01_jd/out/final_9x16.mp4` with `01_jd_final_9x16.mp4` from the [v1.0 release](https://github.com/zeyad-alaa00/gattai-reels/releases/tag/v1.0): same captions, same look, about −14 LUFS.
- Show him the result.
- If he doesn't have that file, run `python -m reel doctor 01_jd` and explain that the test needs it.

## Step 6: Make it his
1. Read `CLAUDE.md`, `docs/PROJECT_SETTINGS.md`, `docs/WORKFLOW.md`, `docs/STYLE_BIBLE.md` and `docs/GOTCHAS.md`.
2. Ask him a few short questions:
   - what he wants to call himself;
   - which reels he plans first (03 Avatar Recruiter and 05 How Gattai Changes Lives are not made yet; see `docs/PLAN_5_REELS.md`);
   - whether he prefers Arabic or English replies.
3. Save his answers in `CLAUDE.local.md` at the repo root. It is gitignored and personal to his machine. Also save them in your own memory if you have one.
4. **Keep the shared vision.** Zeyad and Islam work on the same project, so the house settings (format, colours, captions, music rules, safe zone, end card) and the safety rules in `CLAUDE.md` stay as they are. If he wants to change a house setting, note it as a proposal for Zeyad rather than changing it.

## Step 7: Explain how to work, then hand over
Tell him, in a few lines of Arabic:
- **Every new Terminal window:** `cd ~/gattai-reels && source .venv/bin/activate`, then run `claude` in that folder (or open the folder in the Claude app).
- **To make a reel**, say something like: "اعمل ريل How Gattai Changes Lives من IMG_0688.MOV بالسكريبت ده: …".
  - The agent writes a plan first and waits for his OK.
  - Then it cuts, animates, mixes, checks the captions against the audio, and puts the result in `work/<slug>/out/final_9x16.mp4`.
- **To get Zeyad's updates:** `git pull` (ask the agent to do it).
- **To send improvements back to Zeyad:**
  1. He needs a free GitHub account. Zeyad adds him to the repo.
  2. The agent then works on a branch and opens a pull request for Zeyad to review.
  3. Never push straight to `main`.

## Rules you must keep (from CLAUDE.md)
- No real personal data on screen. Never sign in to production Gattai or customer data.
- Never print or store passwords.
- Don't post or upload videos anywhere; he publishes them himself.
- Music: Mixkit or other free, commercially licensed sources only. Never Pixabay Music.
- Verify every caption against the audio with the tools before calling a reel done.
