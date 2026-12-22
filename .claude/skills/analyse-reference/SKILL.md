---
name: analyse-reference
description: Measure a new reference reel (pacing, colour, loudness, motion) and add what it teaches to the style docs. Use when the user shares a reel they like and wants Gattai reels to look or move like it.
---

# Analyse a reference reel

Reference reels belong to other companies. Keep them on the local machine only (`references/` is gitignored), and never commit or upload them. Commit only the measurements and recipes.

1. **Cuts:** `scenedetect -i <file> detect-content list-scenes`. Note the cut times, the average shot length and the changes per 10 s.
2. **Look:** `ffmpeg -i <file> -vf "fps=2,signalstats,metadata=print" -f null -`. Average YAVG (luma) and SATAVG (saturation).
3. **Loudness:** `ffmpeg -i <file> -af ebur128=peak=true -f null -`. Note the integrated LUFS and true peak.
4. **Tempo:** run `python -m reel beats` on the extracted audio to get the BPM and the beat grid. Check whether reveals land on beats.
5. **Motion:**
   - Export a frame strip every 0.5 s, plus frame-by-frame crops of each interesting move.
   - Measure start and end scale and position, the duration in frames, and the easing (compare the curve with `power2`/`power3`/`expo`/`back`).
   - Write the move as a GSAP recipe in the format used in `docs/MOTION_RECIPES.md` §B.
6. **Add the results:**
   - a row in `docs/STYLE_BIBLE.md` §1;
   - any new recipe in `docs/MOTION_RECIPES.md`;
   - if it's reusable, a function in `hf_kit` with an example in `hf_kit/README.md`.
7. **Check against the guardrails:** anything the guardrails exclude, such as whip-pans, glitch or RGB split, goes under "Excluded" (MOTION_RECIPES C7), not into the kit.
