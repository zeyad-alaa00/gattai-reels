# hf_kit — HyperFrames building blocks for Gattai reels

`projects/<slug>/compose.py` imports `hf_kit`, places recipes at **absolute seconds on the final cut**, and
calls `r.write(slug)`. That writes `work/<slug>/hf/` (index.html, assets, package.json pinned to
hyperframes@0.10.59, hyperframes.json, meta.json, CLAUDE.md) and `work/<slug>/build/sfx.json`.

```bash
python -m reel compose 01_jd                  # or: python projects/01_jd/compose.py
cd work/01_jd/hf && npx --yes hyperframes@0.10.59 check
npx --yes hyperframes@0.10.59 snapshot --at 3,10,24   # look at the PNGs before rendering
```

Start from `projects/_template/compose.py` (presenter + hook card + one UI card + captions + end card).
The three finished reels (`projects/01_jd`, `02_oma`, `04_future_of_hr`) show every recipe in use.

## Canvas, brand, safe zone (`hf_kit.brand`)
1080×1920, 30 fps. `F(n)` = n frames in seconds. Navy `#010F23`, teal `#04988E → #00B79F → #00CCAC`,
ink `#F8FAFC`, Inter (from `brand/fonts`). Keep text and graphics inside **x 120–960, y 220–1670**
(top 220 / right 120 / bottom 250) and off the presenter's face. UI card: 860×960 at x 100, y 330.

## The Reel object
| call | one-line example |
|---|---|
| `Reel(total, card_x=100)` | `r = Reel(total=46.6)` |
| `r.clip(id, t0, t1, html, z=10)` | `r.clip("k1", 1.4, 5.13, inner)` — timed layer (z: 1 presenter, 10 scenes, 30 captions, 40 end card) |
| `r.tl(*stmts)` | `r.tl('tl.to("#k1 .w1",{opacity:.5,duration:.2},2.58);')` |
| `r.sfx(t, file, db, dur=None, offset=0)` | `r.sfx(4.56, "click-modern-box-check.wav", -24)` |
| `r.css(text)` / `r.css_once(key, text)` | `r.css(".k1block{top:760px}")` — appended after the kit CSS, so it overrides |
| `r.screens(*sets)` | `r.screens("web_states", "jd_states")` — where `assets/ui/<stem>.png` comes from |
| `r.redact` / `r.soften` | `r.redact = {"H_versions": [(326, 492, 812, 516)]}` — CSS-px rects; fill with bg colour / feathered blur (5th value = strength) |
| `r.write(slug)` | writes the HyperFrames project + sfx.json |

## Timing (`hf_kit.timing`)
| call | example |
|---|---|
| `EDL.load(slug)` | `edl = EDL.load("02_oma")` — reads `work/<slug>/build/edl.json` |
| `edl.at(seg, src_s)` | `edl.at("s03", 19.06)` — camera-file second inside a segment → final cut |
| `edl.src(src_s)` | `edl.src(117.30)` — camera-file second → final cut (finds the segment) |
| `edl.start(seg)`, `edl.end(seg)`, `edl.total` | `t1 = edl.end("s05")` |
| `load_words(slug)` | `words = load_words("04_future_of_hr")` |

## Motion primitives (`hf_kit.motion`) — docs/MOTION_RECIPES.md numbers in brackets
| recipe | example |
|---|---|
| `ground(r, sid, t0, t1, ghost="")` [9] | `inner = ground(r, "k1", 1.4, 5.13, ghost="JD") + "<div>…</div>"` — navy ground, drifting blobs, ghost word, vignette |
| `momentum_out(r, sel, t1)` [1] | `momentum_out(r, "#k1 .k1block", 5.13)` — last 5 f: ×0.86 + blur |
| `drift(r, sel, t0, t1, to=1.05)` | `drift(r, "#kn .knblock", 21.5, 23.9)` — continuous slow push |
| `blurin(r, sel, t, dur=7, y=18, blur=12, stagger=0)` [2] | `blurin(r, "#ec1 .w", 3.0, stagger=4)` — blur-to-sharp word build |
| `slam(r, sel, t, frm=3.2, dur=18)` [3] | `slam(r, "#fy .fyn", 75.1)` — title slam that lands on t |
| `highlight(r, scene_sel, t)` [6] | `highlight(r, "#k1", 4.52)` — teal box draws behind `.hl b`, word turns navy |
| `pop(r, sel, t, dur=.6)` [8] | `pop(r, "#U8 .c0", 37.62)` — back-out pop for chips/badges |
| `words(text, cls="w")` | `words("Try the Gattai")` → spans for staggered builds |

## Presenter (`hf_kit.scenes`)
| recipe | example |
|---|---|
| `presenter(r, end)` | `presenter(r, edl.total)` — `<video>` is the timed clip; its wrapper `#presWrap` is untimed |
| `settle(r, t, dur=.7)` | `settle(r, 5.13)` — back from a cutaway: 1.06 → 1.0 (expo.out) |
| `punch(r, t_in, t_out=None)` | `punch(r, 34.98, 35.63)` — hard 108 % punch-in on an emphasis word |
| `creep(r, t0, t1, to=1.035)` | `creep(r, 0, 2.84)` — slow push under the hook |

## Real UI (`hf_kit.ui`) [5]
| recipe | example |
|---|---|
| `ui_shot(r, sid, t0, t1, label, states, cams, cursor=(), clicks=(), extra="", img=None)` | `ui_shot(r, "A_list", 8.74, 11.22, "Job descriptions", [(8.74, "00_list")], [(8.74, 470, 300, 560, 0, ""), (9.52, 1690, 230, 480, .74, "power2.inOut")], cursor=[(8.74, 700, 420, 0), (9.62, 1782, 168, .85)], clicks=[9.99], img="A_list")` — floating card, tilt-flatten entry, rim light, label pill, camera (screen px centre + view width), cursor + ripple + click SFX, push-in exit |
| `view(cx, cy, vw)` | `view(640, 470, 760)` → (x, y, scale) of the camera layer |
| `chips(*labels)` | `extra=chips("Recruitment", "Performance")` then `pop(r, "#U8 .c0", t)` |
Ease `"gPush"` (slow start, long soft landing) is available for camera pushes; CustomEase loads only when used.

## Scenes (`hf_kit.scenes`)
| recipe | example |
|---|---|
| `title_lockup(r, sid, t0, t1, big, small, t_slam, t_sub)` [3] | `title_lockup(r, "k2", 5.55, 7.80, "JD", "Generator", t_slam=5.56, t_sub=5.76)` |
| `pills_scene(r, sid, t0, t1, head, pills, times, t_focus=None, ghost="")` [7] | `pills_scene(r, "mg", 11.2, 13.2, "4 Interactive Options", ["AI creates JD directly", …], [11.75, 12.0, 12.27, 12.53], t_focus=12.87)` |
| `glass_card(r, sid, t0, t1, word, accent, title, sub)` | `glass_card(r, "k3", 22.67, 25.37, "O*NET", "*", "Competency Based", "Academic competency database")` — stat/claim card |
| `stat_ring(r, sid, t0, t1, value, suffix, title, sub, t_land)` [8] | `stat_ring(r, "rg", 32.4, 35.5, 80, "%", "Automation", "of enterprise HR processes", t_land=33.7)` — only numbers from the script |
| `orbit(r, sid, t0, t1, t_num, t_text, t_nodes, t_link, focus=None)` | `orbit(r, "ag", 37.2, 43.0, 38.5, 38.9, 38.6, 41.5, focus=(3, 42.8))` — hub + 8 agents link up |
| `chain(r, cid, t0, t1, head, steps)` | `chain(r, "ch1", 60.9, 62.6, "Agents trigger each other", [("JD approved", "jd", 61.2), ("Recruiter alerted", "bell", 62.0)])` |
| `end_card(r, t0, logo_hit, total, line, cta="Book a demo", url="gattai.ai")` [10] | `end_card(r, 43.0, 43.5, 46.6, "Try the Gattai JD Generator", cta="Book a demo")` — logo resolve on the music hit, CTA line, url pill, held ≥ 1.5 s |
| `radar_scene(r, sid, t0, t1, mode, marks, data)` | `radar_scene(r, "rd2", 28.6, 31.6, "full", {"poly": 29.2, "score": 29.6}, RadarData(areas=[…], overall=2.4, stage="Stage 2 · Defined", chips=[…]))` — modes "axes" / "full", see `radar.py` docstring |
| `icon(name, size)` / `AGENTS` | `icon("jd", 44)` — line icons: oma strategy jd recruiter lifecycle performance tna payroll check bell door coins vacancy power |

## Captions (`hf_kit.captions`)
Static 2–4 word groups, ≤ 28 characters, bottom edge at y 1630, ids `cap00…`, z 30. Script spelling, never karaoke.
| call | example |
|---|---|
| `captions(r, caps)` | `captions(r, [(0.0, 1.4, "Writing job descriptions is"), …])` |
| `chained(points)` | `chained([(0.27, "How mature is"), (1.68, "your HR function really?"), (2.84, None)])` — each ends at the next start |
| `from_words(edl, words, no_cap=(), fix=None, break_before=None)` | `from_words(edl, load_words(SLUG), no_cap=[(1.35, 4.5)])` — automatic groups from the EDL text + words.json |

## Assets (`hf_kit.assets`, run by `r.write`)
- Font `brand/fonts/InterVariable.woff2`; logo `brand/logo_transparent.png` (or keyed from `brand/logo.png` with `key_logo`);
  presenter `work/<slug>/build/presenter.mp4`; GSAP 3.15.0 from `hf_kit/vendor/` (no CDN at render time).
- Only the UI states the composition references are copied from `screens/<set>/`; `manifest.json` `redact` rects
  are applied automatically, `hide_rows` / `SYNTHETIC` states are refused. Cached in `assets/ui/.prep.json`.

## SFX cues (`work/<slug>/build/sfx.json`)
`[{"t": s, "file": "click-clear-mouse.wav", "db": -18, "gain": -18, "dur": null, "offset": 0}]` sorted by t
(`gain` duplicates `db` for the older mixer). Files live in `assets/sfx/` (`python -m reel fetch-audio`).

## HyperFrames rules (learned the hard way)
1. Every timed element: `data-start` + `data-duration` + `class="clip"` + an id (the kit does this).
2. Never nest a `<video>` inside a timed wrapper. 3. Cursor moves with `x`/`y`, never `left`/`top`.
4. No overlapping tweens on one property of one element. 5. `.rim` starts at `opacity:0`.
6. Deterministic only (no `Math.random`, no `Date.now`). 7. Decorative text (ghost words) carries `data-layout-ignore`.
8. Always `npx --yes hyperframes@0.10.59 check` (must pass) and look at snapshots before rendering.
