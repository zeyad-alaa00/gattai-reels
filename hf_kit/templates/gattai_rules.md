# Gattai reel - HyperFrames project (generated, do not hand-edit)

This folder is written by `projects/<slug>/compose.py` through `hf_kit` (python -m reel compose <slug>).
**Edit the compose.py, not index.html** - the next compose run overwrites this folder.

## Rules learned the hard way (HyperFrames 0.10.59)
1. Every timed element needs `data-start` + `data-duration` + `class="clip"` + a unique `id`.
2. Never nest a `<video>` inside a timed wrapper. The presenter `<video id="pres">` is the timed element;
   its wrapper `#presWrap` is untimed and only carries the punch-in scale.
3. Animate the cursor with GSAP `x`/`y` transforms, never `left`/`top`.
4. No overlapping tweens on the same property of the same element (later one wins mid-flight and seeks break).
5. `.rim` (rim light) starts at `opacity:0` in CSS; the entry tween fades it in and out.
6. Deterministic only: no `Math.random`, no `Date.now`, no network data. Prefer `tl.set` toggles over callbacks.
7. Keep text and graphics inside x 120-960, y 220-1670 (top 220 / right 120 / bottom 250 safe zone) and off the face.
8. Run `npx --yes hyperframes@0.10.59 check` after every compose, then
   `npx --yes hyperframes@0.10.59 snapshot --at <t1>,<t2>` and LOOK at the frames before rendering.
9. Set `TMP`/`TEMP` to a folder on a drive with space (the repo uses `work/_tmp`).

Brand: navy #010F23, teal #04988E -> #00B79F -> #00CCAC, ink #F8FAFC, Inter (SIL OFL).
