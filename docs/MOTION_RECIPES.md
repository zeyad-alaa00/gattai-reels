# MOTION RECIPES — Gattai reels (HyperFrames · HTML + GSAP · 1080×1920 · 30 fps)

Source: the 8 reels in `references/*.mp4`, analysed frame by frame on 2026-12-21. `IMG_0686.MOV` (presenter footage) was excluded. Companion to `output/STYLE_BIBLE.md`; where the two disagree on animation, this file wins.
Method: 30 fps contact sheets with frame numbers burned in (`_work/motion/*.jpg`); per-frame similarity transforms from ORB + RANSAC (`scale.py`, which gives per-frame scale, rotation and translation); element bounding boxes per frame (`bbox.py`, `logo.py`); and audio spectral-flux onsets against visual-change peaks (`onsets.py`).
Units: **f** = frames at 30 fps (1 f = 0.0333 s). **%H** = percent of frame height. Pixel values are converted to our 1080×1920 canvas unless marked "src".

Safe box used throughout: **x 120–960, y 220–1670** (840 × 1450, centre x = 540). Text and graphics stay inside it, so they clear the top 220, right 120 and bottom 250. The 120 px left margin is added for symmetry.

---

## A. Per-reel breakdown (measured)

### A1. `xj2bt28x2y95` ClickUp (1276×718, 10 s, ~162/81 BPM, beat = 11.1 f). **Primary benchmark**
| Beat | Frames | Measurement |
|---|---|---|
| Word build "Work today is broken" | 2–22 | **Per word.** Each word starts at ~40% opacity, blur ≈ 15% of cap height and +0.8%H low, and sharpens in **4–6 f**. Stagger: Work f2, today f6, is f12, broken f16, so **4–6 f**. The line **re-centres as words arrive**: its left edge moves 229→296 src px, so existing words slide left to keep the line centred. No overshoot. |
| Snap punch-in | 22→24 | The whole line scales **~1.8×** in **2 f** with horizontal motion blur on f23. The hit lands on an audio onset (onset f22, visual f24). |
| Keyword highlight | 24→30 | A blue box (≈ #4A8FE0 at 85%) with two round selection handles grows **from the middle letter outward** to cover "broken" in **6 f** (ease-out). The word's text turns dark inside the box. |
| Hold + drift | 30→50 | Line width 788→715 (**−9% over 20 f**, linear) and drifts left ~1.5 px/f. |
| Exit / cut | 50→55 | Accelerating shrink (width 737→593 in 4 f) plus blur, then a **hard cut** into a shot that is *already* zoomed in and still pulling back. |
| Orbit rings | 55→122 (68 f) | Camera pull-back, with scale per frame measured: 0.914, 0.937, 0.956, 0.964, 0.966, 0.970 … 0.996. That is **2.1× → 1.0× in 48 f, expo.out** (log-speed decays exponentially). It holds ~0.4%/f, then **accelerates** again for f104–122 (per-frame 0.995 → 0.80, **power3.in, 18 f**) into the hard cut at f123. The rings rotate **0.6–0.8°/f**. Icons sit on 3 rings, ring stroke ≈ 2.5% of frame width, with teal glow. |
| White "Everything is just… everywhere" | 123→177 | Hard cut to white. Words blur-in 4–6 f each. Device mock-ups orbit around the text in 3D (continuous rotation). |
| Prompt-bar morph | 178→240 | A glowing ring tilts in 3D (rotateX/Y ≈ 40–60°). The centre dot **stretches into a capsule in 4 f** (f191→194). Teal light fills the capsule left→right, then the query types at **~2–3 chars/f**. |
| Logo resolve | 240→299 | **1 black frame (f240)**, then the wordmark. Brightness (p99.5 luma) 99→247 over **16 f** in steps 22, 18, 18, 14, 12, 10, 8 … (**power2.out**). Sharpness (Laplacian variance) 98→600 over 14 f (blur-to-sharp). Rises **6.4%H** in 16 f. A planet horizon rises from the bottom (y 700→330 src) and a vertical teal light beam grows behind the logo. **Static hold f256–299 = 44 f (1.47 s).** |

### A2. `2etjs04jhc90` Gemini (1276×718, 11 s, beat ≈ 9.9 f). Secondary benchmark
| Beat | Frames | Measurement |
|---|---|---|
| Word build | 0–15 | Words **slide in from the right ~2% of width** with horizontal motion blur and settle in **2–3 f**. Stagger **2 f** ("starts" f9, "with" f11). The line re-centres (FLIP), with "Everything" shifting left ~9% of width over 4 f. |
| Text implode | 66–72 | Text collapses into the star mascot. Curved light streaks are used as a zoom-through (glitchy feel, **excluded**). |
| UI push-in | 88→131 | Scale **1.00→1.37 in 43 f**. Creep 0.5%/f for 13 f, peak **2.4%/f at f105–107**, then a long tail (0.1%/f by f127). The ease is asymmetric: slow start, early peak, long decay ≈ **CustomEase `M0,0 C0.5,0 0.15,1 1,1`**. A small upward drift runs at the same time (ty −2…−9 src px/f). |
| Pan | 131→165 | Lateral move peaking at 79 src px/f with motion blur. This is a **whip-pan, excluded**. |
| Streamed answer | 180→198 | Text streams at **~2.2 chars/f**. The newest ~8 characters carry a colour gradient that settles to white. |
| Image cards | 186→249 | Cards fly in (blurred, 3 f) and land in a **3D fanned stack** (rotateY ≈ −35°, overlapping 30%). They float, then flatten into a row in **~9 f** (f240–249). |
| Logo | 267→330 | The star swoops in on an arc and its trail wipes the wordmark on (f285–291, mask reveal). The star then lands as the dot (f294–300). **Hold ≥ 33 f.** |

### A3. `142zsbujo2d5` Apple widgets (720×720, 12.7 s, 120 BPM, beat = 15 f)
| Beat | Frames | Measurement |
|---|---|---|
| "Introducing" | 3→12 | **Per letter, ~1 letter/f**, blur-in with no travel. The word drifts up-left ~1%H per 3 f. |
| Widget swarm | 27→80 | Cards fly in from every edge with depth scaling and converge around the logo. Then a camera push (≈ 1→1.6) sends the cards flying outward past the lens. |
| "Widgets" reveal | 57→69 | The word **slides out from behind the logo**, a mask reveal of ~12 f in which the logo acts as the occluder. |
| Morph chain | 87→108 | Wordmark → pill → dot → particle burst → widget card. Each morph takes **3–6 f**. |
| Counter | 108→144 | 4→204 cal sampled every 3 f: normalised 0, .105, .345, .565, .705, .80, .865, .915, .945, .97, .985, .995, 1. This is **power3.out over 36 f** (≈ 3 f slow start). The rings fill on the same curve. |
| Card resize | 150→210 | Container width morphs square→wide in **~9 f**, and content cross-fades. List rows reveal **per letter with tiny rotate/scale jitter** (≈ ±6°). Coloured blurred blobs (blur ≈ 15% of frame) drift behind. |
| Card spin-settle | 252→285 | Card rotates −45°→−10° while scaling down, then −10°→+2°→0° (**overshoot ≈ 2°**, ≈ back.out(1.4), ~24 f). It has a **coloured glow shadow** (red, spread ≈ 12% of card width, ~60% opacity). |
| Ground change | 291→300 | White → grey → black in **6–9 f** behind the card (a background dissolve, not a cut). |
| Logo | 336→379 | A textured logo resolves its colour to flat white in **~9 f**. **Hold ≥ 30 f.** "Endless creativity" before it is per letter with a blue glow (text-shadow ≈ 0 0 20px). |

### A4. `DamzkLfAFYy` editorial (716×1274, 15.3 s, 136 BPM, beat = 13.2 f)
| Beat | Frames | Measurement |
|---|---|---|
| Two-line hierarchy | 12→37 | Line 1 is small and light ("getting good"); line 2 is ~1.7× larger and bold ("at editing"). Each word goes from ~30% grey + slight blur → white in **8–10 f**, with **no travel**. Stagger **4–6 f** (getting f12, good f20, at f21, editing f26). |
| Background camera | 0→40 | Pull-out: scale 1.0→0.83 over 40 f (−1.1%/f decaying to −0.3%/f, **expo.out-like**), counter-rotating about −3° total. Collage layers move at different rates (**parallax**: red disc, figure and UI ticks each have their own speed). |
| Ghost word | 44→90, 316→390 | A giant background word ("SKILLS", "implementing") about 20%H tall and wider than the frame, at ~35% grey, **blurred**, scrolling ~1–2 px/f. It is the depth layer. |
| Zoom-through exit | 127→133 | The text scales **1→≈3.2× in 6 f**, accelerating (≈ 1.1, 1.25, 1.4, 1.8, 2.4, 3.2: **expo.in**). The earth layer exits faster (parallax), then a **hard cut**. |
| Cut timing | all | 9 of 10 visual cuts land **within ±3.5 f of an audio onset**. |
| End wordmark | 392→453 | Width 551→468→413→389→368→352 (src px). That is **scale 1.56→1.0 over ~30 f, expo.out**, with half the travel done in 4 f. At f405–406 the weight **steps from bold to regular**. **Hold ≈ 45 f (1.5 s)**, static. |

### A5. `y2lcodzgj2nw` editorial paper (720×1280, 18.7 s, 109 BPM, beat = 16.5 f)
- **Random-order letter reveal** ("Structure / Problem", f150–160): letters appear in shuffled order, blur→sharp, ~10 f per word.
- **Hand-drawn ellipse draw-on** around a keyword ("Weak", f224–236): **~10 f**, stroke ≈ 4% of word height, dark red.
- **Label chip**: a black rounded box appears first (f124), then its text fades in inside it (f128–132).
- **Condensed-caps slam** ("INVISIBLE", "USELESS", "OVEREDITING"): drops in with vertical motion blur in ~4 f. A red light streak through "INVISIBLE" is a chromatic streak and is **excluded**.
- **Magnifier mask reveal** (f320–340): a circle mask travels and reveals "hides the Problem".
- **CTA pill** (f488–520): pill **rises in 8 f** (from ~+40 px, blurred), then its text types **~1 char/1.3 f** with per-character blur. Hold ≈ 40 f. A dashed ring rotates slowly behind the object (~0.5°/f).
- 9 of 11 visual events land **within ±2 f of an onset**.

### A6. `flpil141v31w` Arabic teal one-take (720×1280, 25 s, no cuts)
- Infinite-canvas camera. Beats are reached by **camera travel**, e.g. f380→406: 26 f, velocity bell peaking at **83 src px/f mid-move** (4 px/f at the ends), total ≈ 83% of frame width plus a 30% push, with motion blur. That is expo.inOut. **Too fast for our rules** (it reads as a whip-pan); a slow version is noted in §C as optional.
- Line paths **draw on** to lead the eye to the next element.
- Cut-out photos with a **white sticker outline** appear through a blob/ink mask in ~8 f.
- Tag boxes draw their border, then fill with text.

### A7. `o8e1xbd75v7s` green-on-white one-take (720×1280, 26 s, 72 BPM, beat = 25 f)
| Beat | Frames | Measurement |
|---|---|---|
| Title slam "Attention" | 3→22 | Cap height 268→195→158→132→114→100→90→82→75→70→65→62→58 → settles ≈ 45 (src px). That is **scale ≈ 4.3→1.0 in ~18 f, expo.out** (frame-to-frame ratio 0.81 rising to 0.95). Heavy blur on f3–6, sharp by f9. |
| Keyword colour | 20–30 | "expensive" reveals per letter in green (~1 letter/f, blur-in). A **soft green radial glow** (≈ 1.5× word width, ~15% opacity) fades in behind it, with tiny "$" particles drifting up 1–2 px/f. |
| Corner brackets | 84–120 | Viewfinder brackets expand outward from the subject (~10 f) and frame it. They are lines only, ~2% of width long. |
| Counter ring | 183→203 | The ring rises in from below with blur, its arc fills **near-linearly** and the number increments **~1 every 1.5–2 f**. The ring has a green outer glow (≈ 0 0 30px at 40%). The caption under it reveals per letter. |
| Hex badge pop | 248→268 | Height 19→56→91→129→167→207→220→226→**228 (f256)**→205 (f262)→210 final. **Overshoot +8.5% at 8 f, undershoot −3% at 14 f, settled at 20 f** (≈ back.out(1.5)). The connector line and label draw on 2–3 f behind it. |
| **Pills stacking** | 484→500 | The new pill slides in from the right edge with horizontal motion blur. Left-edge distance remaining per frame: 325, 260, 216, 182, 154, 130, 110, 92, 76, 62, 50, 39, 29, 21, 13, 6, 0. That is a **constant ratio ≈ 0.83/f, i.e. expo.out, 17 f**. Travel ≈ **46% of frame width**. Pills alternate solid green and outlined, and alternate side (right, left). Spacing between pills follows the voice (~40 f). |
| Sync | all | Visual events **lead the audio onset by 2–5 f**: motion starts before the hit and lands on it. |

### A8. `y1vqbzjtwnht` showreel (1276×718, 74 s, 33 cuts)
- **UI panel showcase (f560–690), the model for our UI treatment.** A dark UI panel sits at a heavy 3D angle (≈ rotateY −35°, rotateX 10°) with an **orange rim light** (1–2 px bright edge plus ~20 px bloom) tracing its border.
  - Push 1: scale **1.00→1.49 in 25 f** (f590–615), velocity peak mid-move (**power2.inOut**).
  - Push 2: 1.50→1.84 in 20 f with +2° roll (too whippy; excluded).
  - Pull-out: **1.80→1.15 in ~25 f** (f655–680) while the panel **rotates flat to camera**.
  - List rows stagger in: icon first, then label, ~3 f apart. The title "Smart Control" reveals per letter with blur.
- 3D image staircase (f948–984): cards recede diagonally in z, about 12 cards, each offset ~6% of width.
- Glass feature cards over coloured glow blobs (f1056–1092), drifting laterally ~1 px/f.
- Logo lockup (f2052–2214): a large mark scales down into the lockup over ~36 f. Name, year pill and contact lines stagger in ~4 f apart under a green eclipse rim glow. **Hold ≈ 126 f.**
- Pixel/blocky dissolves (f132, f1992, f2064) are glitch-like and **excluded**.

### A9. Cross-reel rhythm summary
- Visual landings sit within **±2–3 f of a music onset** in every reel. Ease-out moves start 2–5 f **before** the hit so the settle lands on it; slams and cuts land **on** the hit.
- Word stagger is a sub-beat: **4–6 f** (≈ ⅓ beat at 120–140 BPM). Letter stagger is **1 f**. Pill or bullet spacing follows the voice (10–40 f).
- Nothing in any reel is fully static except the **logo hold (30–45 f)**. Every other shot carries a 0.3–1%/f camera drift.

---

## B. Top-10 techniques, ranked, as GSAP recipes

Conventions:
- `const F = n => n/30;` gives seconds from frames.
- Every scene is a paused `gsap.timeline()` that the renderer seeks frame by frame.
- No `Math.random()`: use a seeded PRNG (e.g. mulberry32) so renders are deterministic.
- Put `will-change: transform, filter, opacity` on animated layers.
- Keep blur ≤ 24 px for render speed.

### 1. Momentum-matched hard cut (speed ramp across the cut) — ClickUp f50→123
Every graphic shot **ends accelerating** and the next shot **starts already moving in the same direction and decelerates**. A hard cut then reads as one continuous camera move, which is what makes the ClickUp reel feel expensive. It is legal under our rules because it is still a hard cut.
```js
// outgoing shot: last 5 f
tl.to(shotA, {scale: 0.82, filter: 'blur(6px)', duration: F(5), ease: 'power3.in'}, cutT - F(5));
// incoming shot: starts zoomed in, pulls back (same direction)
tl.fromTo(shotB, {scale: 1.6}, {scale: 1.0, duration: F(36), ease: 'expo.out'}, cutT);
// optional mid-shot ramp to the next cut
tl.to(shotB, {scale: 0.9, duration: F(18), ease: 'power3.in'}, nextCutT - F(18));
```
Push-in version: A ends `scale 1→1.15, power3.in, 5 f`, and B starts at `0.85→1.0, expo.out, 30 f`. Put `cutT` on a music onset.

### 2. Blur-to-sharp word build with re-centring line and weight hierarchy — ClickUp, Gemini, Damzk
```css
.word{display:inline-block; margin-right:.22em}
.line{display:flex; justify-content:center}   /* line re-centres as words appear */
```
```js
// words start with display:none -> set to inline-block on their frame; animate a FLIP of siblings
words.forEach((w,i)=>{
  const t = start + F(5*i);                       // stagger 4-6 f (use VO timing if given)
  tl.set(w, {display:'inline-block'}, t);
  tl.fromTo(w, {opacity:0.0, y:16, filter:'blur(12px)'},   // blur ≈ 12-15% of cap height
               {opacity:1, y:0, filter:'blur(0px)', duration:F(6), ease:'power2.out'}, t);
});
// re-centre: wrap the build in Flip.from(state,{duration:F(6),ease:'power2.out'}) per word
```
- Hierarchy (Damzk): line 1 at Inter 500 and 0.55× size, colour `#F8FAFC` at 70%; line 2 at Inter 800 and 1.0× size.
- Variant without layout shift: lay out the final line invisibly and reveal in place, opacity 0.3→1 grey→white over 9 f.
- No overshoot. Upward travel ≤ 1%H.

### 3. Scale-down slam for titles — o8 "Attention", Damzk end wordmark
```js
tl.fromTo(title, {scale:3.2, opacity:0, filter:'blur(24px)'},
                 {scale:1, opacity:1, duration:F(18), ease:'expo.out'}, t)
  .to(title, {filter:'blur(0px)', duration:F(8), ease:'power2.out'}, t)   // sharp by 8 f
  .to(title, {scale:1.04, duration:F(60), ease:'none'}, t+F(18));         // never static
```
- Land the end of the first 4 f (≈ 50% of the travel) on the beat. Start 2–3 f before the onset.
- Optional Damzk touch: switch weight 800→600 at +13 f (variable Inter, `font-variation-settings:'wght'`, 2 f tween).

### 4. Asymmetric UI push-in — Gemini f88–131, showreel f590–615
```js
gsap.registerPlugin(CustomEase);
CustomEase.create('gPush','M0,0 C0.5,0 0.15,1 1,1');   // creep, early peak, long tail
tl.to(uiCard, {scale:1.4, xPercent:-6, yPercent:-4, duration:F(42), ease:'gPush'}, t);
// set transformOrigin to the clicked element's centre BEFORE the tween (px within the card)
```
- Targets: 1.0→**1.35–1.5** over **36–45 f**. The peak speed should not exceed ~2.5% scale per frame.
- For a symmetric dolly (showreel), use `power2.inOut` over 25 f.
- After the push, keep a residual drift: `scale +0.02, 60 f, none`.

### 5. Floating 3D UI card: flatten on arrival, rim light, coloured glow — showreel f560–690, Apple f252–285
```css
.stage{perspective:1600px}
.uicard{border-radius:28px; overflow:hidden; background:#0B1222;
  box-shadow:0 0 0 1px rgba(248,250,252,.08),
             0 40px 90px -20px rgba(0,0,0,.65),
             0 0 80px 10px rgba(45,212,191,.16);      /* coloured glow (Apple) */
  transform-style:preserve-3d}
.rim{position:absolute; inset:-1px; border-radius:29px; padding:1.5px;
  background:conic-gradient(from var(--a), transparent 0 70%, #2DD4BF 80%, #CCFBF1 83%, transparent 90%);
  -webkit-mask:linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite:xor; mask-composite:exclude; filter:drop-shadow(0 0 10px #2DD4BF)}
```
```js
tl.fromTo(uicard, {rotationY:-30, rotationX:12, scale:0.88, y:60, opacity:0},
  {rotationY:-8, rotationX:4, scale:1, y:0, opacity:1, duration:F(25), ease:'power2.inOut'}, t);
tl.fromTo(rim, {'--a':'0deg'}, {'--a':'360deg', duration:F(36), ease:'power1.inOut'}, t+F(6)); // one lap
tl.to(uicard, {rotationY:-4, rotationX:2, y:-10, duration:F(90), ease:'sine.inOut'}, t+F(25)); // float
```
(Register `--a` with `@property --a {syntax:'<angle>'; inherits:false; initial-value:0deg}`.)
- Tilt never exceeds **30°** on entry. Settle at **≤ 8°** so the UI stays readable.
- Spin-settle variant (Apple): rotationZ −10→0 with `back.out(1.4)` over 24 f (≈ 2° overshoot).

### 6. Keyword highlight box (text-selection style) — ClickUp f24–30
```js
// box absolutely positioned behind the keyword; scaleX from the centre of the word
tl.fromTo(box, {scaleX:0, transformOrigin:'50% 50%'}, {scaleX:1, duration:F(6), ease:'power3.out'}, t)
  .fromTo(handles, {scale:0}, {scale:1, duration:F(4), ease:'back.out(2)', stagger:F(1)}, t+F(4))
  .to(keyword, {color:'#0F172A', duration:F(3)}, t+F(2));
```
- Box: teal `#2DD4BF` at 90%, radius 6 px, padding 0 .12em.
- Handles: 10 px circles with 2 px stems at the box corners.
- Pair it with a 3 f snap punch-in (`scale 1→1.18, power2.out`) on the same onset.

### 7. Expo-out pill stack with directional motion blur — o8 f484–500
```html
<!-- one filter per pill: pill i uses style="filter:url(#mbx_i)" -->
<svg width="0" height="0"><filter id="mbx_0" x="-20%" width="140%"><feGaussianBlur id="mbxg_0" stdDeviation="0 0"/></filter><!-- …_1.._3 --></svg>
```
```js
pills.forEach((p,i)=>{
  const fromX = (i%2 ? 1 : -1) * 520;                // alternate sides, ≈ 48% of 1080
  const t = start + F(gap*i);                         // gap: VO-synced, else 12 f
  tl.fromTo(p, {x:fromX, opacity:0}, {x:0, opacity:1, duration:F(17), ease:'expo.out'}, t)
    .fromTo('#mbxg_'+i, {attr:{stdDeviation:'28 0'}}, {attr:{stdDeviation:'0 0'}, duration:F(8), ease:'power2.out'}, t);
});
```
- Use one filter per pill.
- Pill: height 96 px, radius 48 px, padding 0 40 px, Inter 600 at 40 px.
- Style 1 is solid teal with navy text; style 2 is a 2 px `rgba(248,250,252,.55)` outline with white text. Alternate them.
- Pills must land inside x 120–960. They only pass through the right margin while moving.

### 8. Back-out pop for icons and badges, plus count-up — o8 hex f248–268, Apple f108–144
```js
tl.fromTo(icon, {scale:0, opacity:0}, {scale:1, opacity:1, duration:F(20), ease:'back.out(1.5)'}, t); // +8% peak at ~8 f
tl.fromTo(stem, {scaleY:0, transformOrigin:'50% 0'}, {scaleY:1, duration:F(4), ease:'power2.out'}, t-F(3));
// counter
const o={v:0}; tl.to(o,{v:80, duration:F(36), ease:'power3.out', onUpdate:()=>num.textContent=Math.round(o.v)+'%'}, t);
tl.fromTo(ringArc,{strokeDashoffset:C},{strokeDashoffset:C*(1-0.8), duration:F(36), ease:'power3.out'}, t);
```
- The ring glow is `filter: drop-shadow(0 0 18px rgba(45,212,191,.45))`.
- Use `power3.out` for "hero" numbers (Apple). Use `none` for ticking seconds (o8).

### 9. Depth stack: drifting glow blobs, ghost word, DOF — ClickUp ground, Damzk ghost word, o8 glow, Apple blobs
```css
.blob{position:absolute; width:900px; height:900px; border-radius:50%;
  background:radial-gradient(circle, rgba(45,212,191,.22), rgba(45,212,191,0) 65%); filter:blur(40px)}
.ghost{position:absolute; font:900 380px/0.85 Inter; color:rgba(248,250,252,.06);
  filter:blur(6px); white-space:nowrap; letter-spacing:-.04em}
```
```js
tl.to('.blob.a', {x:120, y:-80, duration:F(240), ease:'sine.inOut'}, 0);   // ~0.5 px/f
tl.to('.blob.b', {x:-90, y:60,  duration:F(240), ease:'sine.inOut'}, 0);
tl.fromTo('.ghost', {x:0}, {x:-180, duration:F(150), ease:'none'}, t);    // 1.2 px/f marquee
// parallax: foreground card 1.0x, mid text 0.6x, ghost 0.3x of the same camera move
```
- Keep the ground navy `#0F172A`. Blob opacity ≤ 0.25. The ghost word stays inside the safe box vertically and may bleed off left and right.

### 10. Logo resolve with light beam and a held CTA — ClickUp f240–299, Damzk f392–453, y2 CTA pill
```js
const T=t;
tl.set(lockup,{autoAlpha:0},T)                                                // frame T = 1 f dip to bare navy
  .set(lockup,{autoAlpha:1},T+F(1))
  .fromTo(logo,{opacity:.35, y:60, filter:'blur(10px) brightness(.45)'},
               {opacity:1, y:0, filter:'blur(0px) brightness(1)', duration:F(16), ease:'power2.out'}, T+F(1))
  .fromTo(logo,{scale:1.12},{scale:1, duration:F(30), ease:'expo.out'}, T+F(1))   // separate tween: no property overlap
  .fromTo(beam,{opacity:0, scaleY:.4, transformOrigin:'50% 100%'},{opacity:.55, scaleY:1, duration:F(20), ease:'power2.out'}, T+F(2))
  .fromTo(horizon,{y:220},{y:0, duration:F(20), ease:'power3.out'}, T+F(2))
  .fromTo(ctaPill,{y:40, opacity:0, filter:'blur(8px)'},{y:0, opacity:1, filter:'blur(0px)', duration:F(8), ease:'power2.out'}, T+F(14))
  .to(ctaChars,{opacity:1, duration:F(2), stagger:F(1.3)}, T+F(20));       // types in ~1 char/1.3 f
// hold: everything static except logo scale 1→1.01 (linear); HOLD = 45 f after the last character
```
Sound: the sub-bass hit sits on frame `T+1`, the logo's first visible frame.

---

## C. Gattai JD reel: concrete pieces

Ground: `#0F172A` with 2 teal blobs (recipe 9). Teal is `#2DD4BF` until it is sampled from `LOGO (1).png`; replace the value then. Type is Inter in `#F8FAFC`. Captions stay where the caption spec puts them. Cards never overlap the caption band: keep cards in **y 260–1250** whenever captions are on screen.

### C1. Kinetic hook card: "Tedious. Inconsistent. Legally risky." (≈ 2.4–3.0 s)
- Layout: 3 stacked lines, centred at x 540, block centre y ≈ 820. Inter 800 at 100 px (measure with JS and auto-fit so the widest line ≤ 820 px), line-height 1.04, tracking −0.02em.
  - Line 3 "Legally **risky.**": "risky." in teal, or white inside a teal highlight box (recipe 6).
- Timing (one word per music sub-beat; if VO is present, use VO word times):
  - f0: card is up via a hard cut. Blobs and ghost word "JD" (recipe 9) are already drifting.
  - "Tedious." blur-in (recipe 2) over 6 f, at f0. "Inconsistent." at f9. "Legally" at f18. "risky." at f22.
  - f22: snap punch-in of the whole block `scale 1→1.15, 3 f, power2.out` (recipe 6, ClickUp f22–24). Highlight box on "risky." over f24–30.
  - Hold with linear drift `scale 1.15→1.10` and `x −20` until the exit.
  - Exit: last 5 f `scale ×0.82, blur 6px, power3.in`. Hard cut into the title card, which starts at scale 1.6 and pulls back (recipe 1).
- Optional: dim each earlier line to 55% opacity when the next one lands (Damzk), so focus moves down the stack.

### C2. Title card: "JD Generator" (≈ 1.5–2.0 s)
- Inter 800 at 150 px, centred, y ≈ 860 (fits in 840 px: ~12 chars × 0.6 em ≈ 1080 px at 150, so **use 128 px** or two lines, "JD" at 220 px with "Generator" at 96 px underneath). **Recommended: two-line hierarchy.**
  - "JD" in teal at 220 px, Inter 900. "Generator" in white at 96 px, Inter 600.
- Motion: recipe 3 slam on "JD" (scale 3.2→1, 18 f, expo.out, blur 24→0 in 8 f). "Generator" blur-in 6 f starting at +6 f.
  - The teal radial glow behind "JD" (o8) goes from opacity 0→0.22 over 20 f.
  - Small corner brackets (o8 f84–120) expand from 0.8→1.0 around the lockup in 10 f, power2.out, with 2 px teal strokes 48 px long.
- Exit: momentum cut (recipe 1). The next shot (presenter or UI card) starts at 1.06 and settles.

### C3. Four option pills stacking in
Pills: "AI creates JD directly", "AI works with line managers", "AI-driven JD review", "User & LM JD review".
- Header (optional, Damzk 2-line): "4 ways to build a JD" in Inter 500 at 44 px, 70% white, at y 420.
- Pills: recipe 7. Width auto (max 840), height 104, radius 52, Inter 600 at 40 px. Left-aligned column at x 150, or centred. Rows at y = 560, 700, 840, 980.
  - Index chip "01–04" (Inter 700 at 28 px, teal) inside the left of each pill.
  - Styles alternate solid teal / outline. Entry sides alternate left / right. Each takes 17 f expo.out with 28→0 px directional blur over 8 f.
- Gap: synced to the VO mention of each option. Without VO, use **12 f**.
- After all 4 have landed: the pill for the option being discussed gets the rim-light lap (recipe 5 `.rim`, 30 f), and the others dim to 45% over 6 f.
- Exit: the stack pulls back (`scale 1→0.92, blur 6px, 5 f, power3.in`) into a hard cut.

### C4. "O*NET Competency Based" card
- Glass card 760×420, radius 32, background `rgba(15,23,42,.72)` plus `backdrop-filter: blur(20px)`. Shadow, glow and rim as in recipe 5.
- Content: "O*NET" in Inter 900 at 120 px (white, with the `*` in teal); "Competency Based" in Inter 500 at 48 px, 75% white; a hex or check badge top-right.
- Motion:
  - Card: recipe 5 entry (rotationY −30→−8, 25 f, power2.inOut) with the rim-light lap.
  - "O*NET": per letter, 1 f stagger, blur-in over 5 f (Apple "Introducing").
  - "Competency Based": blur-in starting at +8 f.
  - Badge: back.out(1.5) pop at +14 f (recipe 8), on a music onset.
  - 3 small competency chips ("Skills", "Knowledge", "Abilities") are optional. They would pop under the card with back.out(1.5), 4 f stagger. Text in them must come from the real product.
- Float for the hold: `y −10, rotationY −8→−4, 90 f, sine.inOut`.

### C5. UI macro-zoom of real screen recordings as floating cards
- Source is a `<video>` element inside `.uicard` (recipe 5), at radius 28 with a 1 px inner border. Navy ground plus blobs behind.
- **Card size on entry ≈ 880×560** for a 16:10 capture (fits the 840 px safe width plus ≤ 20 px overhang while tilted). On push-in the card may exceed the safe box, because the UI is image, not overlay text. Overlay text and captions still respect the safe zones.
- Sequence per UI beat (2.0–3.0 s):
  1. Entry: tilt-flatten over 25 f, power2.inOut, with the rim-light lap starting at +6 f.
  2. Hold-drift for 10–15 f while the action starts.
  3. Push to the clicked element: `scale 1→1.4` (up to 1.6 if UI text would be under 22 px x-height), 42 f, CustomEase `gPush`. Set `transformOrigin` to the element's centre in card pixels before the tween. Rotation goes to 0° during the push, so text is square-on when readable.
  4. Optional focus pulse on the clicked element: a teal 2 px ring with radius matching the control, scale 1.15→1, opacity 0→1→0 over 12 f.
  5. Exit: momentum cut (recipe 1). If the next shot is another UI card, the outgoing card ends with `scale ×1.08, 5 f, power3.in` and the incoming one starts at 0.94.
- Readability: at the push end, the UI's body text should render at **≥ 22 px x-height** on the 1080 canvas. Test one frame before committing.
- Keep the video's own playback rate at 1.0. Do not speed-ramp the recording itself.

### C6. Logo end card with CTA, held 1.5 s
- Lockup centred at x 540: logo mark 220 px tall at y ≈ 760, CTA line from the script (Inter 600 at 52 px) at y ≈ 1040, `gattai.ai` pill (height 88, Inter 700 at 40 px, teal outline 2 px, teal glow) at y ≈ 1160.
  - The horizon arc stays above y 1500. The beam is a vertical teal gradient 260 px wide behind the logo, from y 220 to y 1500.
- Timing (recipe 10):
  - f0: 1 dip frame.
  - f1–16: logo resolve (brightness, blur and +60 px rise; scale 1.12→1 over 30 f expo.out).
  - f2–22: beam and horizon rise.
  - f14–22: CTA line blur-in (recipe 2, per word, 3 f stagger).
  - f22–30: pill rises.
  - f28: URL types in at 1 char/1.3 f, done ≈ f40.
  - **f40–85: hold 45 f = 1.5 s**, static except a linear 1% scale drift. Then end.
- Sound: the sub-bass hit lands on f1. A soft whoosh at −24 dB peaks at f14.

### C7. Excluded from Gattai builds (seen in the references)
- Whip-pans and fast lateral camera travel: Gemini f131–165, flpil f380–406, showreel push-2.
- Pixel/block dissolves (showreel) and the chromatic red streak (y2).
- Curved light-streak zoom-through (Gemini f72).
- Optional slow version of the flpil camera travel: ≤ 30% of frame height, power2.inOut, ≥ 24 f, no motion blur. Use it only inside one section, never as a section transition.
- Section transitions stay **hard cuts (recipe 1) or 6–8 f dissolves**. A blur-dissolve is `opacity 0→1` over 7 f, with an 8 px blur peak on the outgoing shot at the mid-frame.

---

Scratch evidence (contact sheets, measurement scripts): `_work/motion/` (`cu_*.jpg`, `gm_*.jpg`, `ap_*.jpg`, `dm_*.jpg`, `y2_*.jpg`, `fl_*.jpg`, `o8_*.jpg`, `y1_*.jpg`; `scale.py`, `bbox.py`, `logo.py`, `onsets.py`, `sheet.py`, `crop.py`).
