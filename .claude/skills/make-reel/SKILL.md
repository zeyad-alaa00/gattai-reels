---
name: make-reel
description: Make a new Gattai marketing reel (9:16 presenter + animated UI + captions + music) from iPhone footage and a script, to the same standard as the finished JD, OMA and Future of HR reels. Use when the user asks to make, edit, cut, revise or re-render a reel or video in this repo.
---

# Make a Gattai reel

Follow `docs/WORKFLOW.md` step by step. This skill lists the order and the checks you must not skip.

## Before anything
1. Read `CLAUDE.md`, `docs/PROJECT_SETTINGS.md`, `docs/STYLE_BIBLE.md` and `docs/GOTCHAS.md`.
2. Run `python -m reel doctor`. (`python` means the repo venv: `.venv/bin/python` on macOS, `.venv\Scripts\python` on Windows, or plain `python` after `source .venv/bin/activate`. A bare `python` on a Mac without the venv does not exist or is the wrong one.) Fix anything red before continuing (only with the commands in `setup/`; ask before installing anything else).
3. Find the closest finished reel in `projects/` and read its `reel.yaml`, `compose.py`, `notes.md` and `shot_list.md`. That is your template.

## Steps
1. `python -m reel new <slug>`, then add the script and set `footage:`.
2. `transcribe`. Compare the transcript with the script and list every difference.
3. Write `projects/<slug>/PLAN.md`: takes, a shot list with a cutaway every 3–5 s, screens, motion graphics, music shortlist and risks. **Stop and wait for the user's approval.**
4. Put the segments into `reel.yaml`, then run `bursts` and fix every repeat or false start at a cut. Then run `presenter`.
5. Screens: reuse what's in `screens/`. For new captures, follow `capture/README.md` and its safety rules. Use the `screen-capture` agent if the user wants speed.
6. Write `compose.py` with `hf_kit`. Run `compose`, then `npx --yes hyperframes@0.10.59 check`, then snapshots at each scene. Fix anything outside the safe zone or covering the face.
7. `render` → `mix` (read `mix_report.md`) → `finalize` → `qa-captions`.
8. Self-review:
   - Read the QA frames and the contact sheet.
   - Compare frames side by side with the matching finished reel, and score each cut on the STYLE_BIBLE §8 sheet. Rework anything below 4.
   - Every caption is checked against the audio by the `verify-captions` skill.
9. Fill in `notes.md` and `shot_list.md`. Report to the user:
   - the file path;
   - the duration, LUFS and true peak;
   - what you checked;
   - any wording that differs from the script;
   - open decisions, as short questions.

## Never
- Hand over a reel you haven't checked against the audio yourself.
- Use mock-up UI, real personal data, production Gattai, or paid or sign-up music without asking.
- Upload or post anything.
