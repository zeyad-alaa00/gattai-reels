# Workflow: from iPhone footage to a finished reel

All commands run from the repo root with the repo's Python:
- macOS: `.venv/bin/python -m reel <command> <slug>`
- Windows: `.venv\Scripts\python -m reel <command> <slug>`

Below, `reel` is short for that command. On a Mac, `source .venv/bin/activate` once per Terminal window
makes plain `python -m reel ...` (and `python -m capture ...`) use the venv; without it, macOS has no
`python` command at all (only `python3`, which is the system one without the packages).

## 0. One-time setup
1. Run `bash setup/setup-mac.sh` (or `powershell -ExecutionPolicy Bypass -File setup\setup-windows.ps1`).
2. Run `reel doctor`. Everything must be green.
3. Run `reel fetch-audio` to download the Mixkit music and SFX into `assets/`.
4. Run `reel fetch-screens` to download the captured Gattai UI screens into `screens/`.
5. Copy the iPhone `.MOV` files into `footage/`, or set `FOOTAGE_DIR` to their folder.

## 1. Start a reel
- `reel new 05_changes_lives` creates `projects/05_changes_lives/` from `projects/_template/`.
- Paste the script into `projects/<slug>/script.md`, and set `footage:` in `reel.yaml` to the camera file name (e.g. `IMG_0688.MOV`).

## 2. Listen
- `reel transcribe <slug>` produces a word-level transcript of every camera file in `work/<slug>/build/` (faster-whisper large-v3-turbo, on the CPU; about 1–3 min per minute of footage).
- Compare the transcript with the script line by line, and list every line spoken differently.
- Ask the user about any wording difference. Never silently "correct" the speaker.

## 3. Plan (approval gate)
Write `projects/<slug>/PLAN.md` and **stop for approval**. It covers:
- **Takes:** the chosen take per script line, with in/out times.
- **Shot list:** time, words, shot type, source and duration, with a UI cutaway every 3–5 s of presenter time.
- **Screens to capture:** which ones exist in `screens/` and which are new.
- **Motion graphics:** pick from `docs/MOTION_RECIPES.md` and `hf_kit/README.md`.
- **Music shortlist:** from `assets/music/` (see `docs/MUSIC_LICENCES.md` for BPM and loudness).
- **Risks.**

Use `docs/PLAN_5_REELS.md` as the model.

## 4. Cut the presenter
1. Put the segments into `reel.yaml` (`segments:` with source in/out, crop A/B and text). Use the silence edges in the transcript, and alternate crops at each jump cut.
2. Run `reel bursts <slug>`. It re-transcribes a short window around every cut, so repeats and false starts show up. Fix them by moving in/out points to the clean take.
3. Run `reel presenter <slug>`. It writes `presenter.mp4` (tone-mapped, graded, cropped, 1080×1920), `voice.wav` (cleaned) and `edl.json`.

## 5. Screens (B-roll)
- Reuse `screens/<set>/` where possible.
- To capture new screens, follow `capture/README.md`: isolated local demo with fictional data, or the public website read-only. Never production.

## 6. Animate
1. Write `projects/<slug>/compose.py` with `hf_kit`. Start from `projects/_template/compose.py` and borrow scenes from the three finished reels. It writes the HyperFrames project to `work/<slug>/hf/` and the SFX cues to `work/<slug>/build/sfx.json`.
2. Run `reel compose <slug>`. Then, in `work/<slug>/hf`, run `npx --yes hyperframes@0.10.59 check`, and look at a few `npx --yes hyperframes@0.10.59 snapshot --at <seconds>` frames.
3. Run `reel render <slug>` to get the silent video, `work/<slug>/render/video.mp4` (roughly 10–15 min for 45 s on a laptop).

## 7. Sound
- Run `reel mix <slug>`. It does the music bed (spliced on the beat grid), ducking under the voice, the SFX from `sfx.json`, the logo hit on a beat, and two-pass loudness to −14 LUFS / −1.5 dBTP.
- Read `work/<slug>/audio/mix_report.md`. The voice should sit at least 12 LU above the music.

## 8. Deliver and check
1. Run `reel finalize <slug>`. It writes to `work/<slug>/out/`:
   - `final_9x16.mp4`
   - `preview_phone.mp4`
   - `captions.srt`
   - `timeline.otio`
   - `contact_sheet.png`
   - `qa_report.json`

   It also writes the safe-zone frames to `work/<slug>/qa/`.
2. Run `reel qa-captions <slug>`. It re-transcribes the final mix and compares every caption with the spoken words.
3. Look at the QA frames and the contact sheet, then compare them side by side with the closest finished reel.
4. Fill in `projects/<slug>/notes.md` (decisions, music and SFX credits, QA numbers) and `shot_list.md`.

`reel all <slug>` runs presenter → compose → render → mix → finalize in one go once the plan is approved.

## Revisions
Feedback usually means one of four fixes:
- **"A word repeats at 0:07":** run `bursts` near that time, move the segment edge, then rerun `presenter`, `compose` (captions follow the new cut), `render`, `mix` and `finalize`.
- **"The voice is low":** lower `music.base_db` or raise the voice in `reel.yaml`, then run `mix` and `finalize`. No re-render is needed.
- **"Change the end-card text":** edit `compose.py`, then run `compose`, `render` and `finalize`.
- **Caption wording:** edit the captions in `compose.py`, then run `compose`, `render`, `finalize` and `qa-captions`.
