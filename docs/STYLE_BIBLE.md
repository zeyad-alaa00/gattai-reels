> Measured from reference reels kept outside this repo (they belong to other companies). The file names identify them; the numbers are what matter.

# STYLE BIBLE — Gattai reels

Source: the 8 reference reels in `references/*.mp4`, measured on 2026-12-21 (PySceneDetect content detector, ffmpeg `signalstats` at 2 fps, `ebur128`), plus frame strips at 0.5 s (`_work/refs/strip_*.jpg`). `references/IMG_0686.MOV` is Avatar Recruiter presenter footage, **not** a reference, so it is excluded. The guardrails doc was not found in the repo, so the binding rules come from report §2.2 and master prompt §3.1 (repeated in §7 below).

## 1. Measurements

| Reel | Look | Length | Hard cuts | Avg shot | Luma (YAVG) | Sat (SATAVG) | Loudness |
|---|---|---|---|---|---|---|---|
| `xj2bt28x2y95` ClickUp | dark teal glow, orbit rings, push-in | 10.1 s | 2–4 | 2.5 s | 78 | 11.6 | −14.4 LUFS |
| `2etjs04jhc90` Gemini | navy/blue gradient, UI prompt bar | 11.1 s | 4 | 2.2 s | 30 | 10.7 | −14.1 |
| `142zsbujo2d5` Apple widgets | white + blurred colour blobs, 3D cards | 12.7 s | 4–6 | 2.1 s | 140 | 7.8 | −14.2 |
| `DamzkLfAFYy` editorial | B/W + red, word-by-word type | 15.3 s | 8 | 1.7 s | 73 | 3.9 | −14.2 |
| `y2lcodzgj2nw` editorial | off-white paper, condensed caps | 18.7 s | 4–9 | 1.9 s | 201 | 3.0 | −14.1 |
| `flpil141v31w` Arabic | teal ground, 3D props, line paths | 25.1 s | 0–2 | one-take | 87 | 30.2 | −14.2 |
| `o8e1xbd75v7s` green-on-white | pills, counters, hex icons | 26.4 s | 0 | one-take | 229 | 2.6 | −14.2 |
| `y1vqbzjtwnht` showreel | mixed | 73.9 s | 33 | 2.1 s | 101 | 18.4 | −14.2 |

**Pacing:** cut-based reels change picture every **1.7–2.5 s**, about **4–6 visual changes per 10 s**. One-take reels have no cuts but a new text or graphic beat every **1.0–1.5 s**. Nothing sits static for more than **~2.5 s**.

**Colour:** saturation is low (SATAVG **2.6–12** in 6 of 8 reels), with one accent colour per reel (green, red, teal or blue). The dark reels sit at luma 30–80 with glows; the light reels sit at 140–230.

**Loudness:** every reel measures **−14.1 to −14.4 LUFS**. Their true peaks run hot (up to +1.3 dBTP). We match −14 LUFS but hold TP ≤ −1.5 dBTP.

## 2. Gattai look (derived)
- **Primary benchmark: the ClickUp reel.** Its dark teal glow on near-black, light beams and orbit rings match the Gattai logo (navy + teal "G") almost exactly. The Gemini reel is the secondary benchmark (navy gradient + real UI prompt bar).
- Ground `#0F172A`, with a radial teal glow from the logo gradient (sampled from `LOGO (1).png` at build time), soft and off-centre, at 15–25% opacity.
- Type `#F8FAFC` Inter. Teal is the one accent. No other hues except inside real UI captures.
- Presenter footage: tone-map C, then a slight cool lift in the shadows, saturation −10–15% and skin kept natural. Blacks stay near navy, never crushed.

## 3. Typography and text animation
- **Word-by-word build** (DamzkLfAFYy, ClickUp "Work today is broken"): each word fades up over **6–8 frames** with a 20–30 px rise and a slight blur-to-sharp, staggered **3–5 frames** per word. No bounce and no overshoot beyond 2%.
- **Weight contrast:** Inter Medium for most words, Inter Bold/Black on the key word, with the key word in teal or in a teal highlight box (the ClickUp "broken" box, drawn left to right over 8 frames).
- Card text: 2–4 words, 84–120 px cap-height on 1080 width, centred, tracking −1%.
- **Pills/chips** (o8e1 "They're clearer / Sharper / …"): rounded pills that stack in one at a time every **~10 frames**. This is the model for the **four JD options** and for **External / Internal / Referral**.
- **Counter ring** (o8e1 "14 / Is a second"): a ring fills while the number counts up over 20–30 frames. This is the model for the **80%** stat.
- Captions (ours): static 2–4-word groups, Inter SemiBold 58–64 px, `#F8FAFC` with a soft 0 2 12 px shadow at 50%. Each group cuts in and out with no animation beyond a 2-frame fade.

## 4. Camera moves and zooms
- **Continuous slow push** on every graphic: scale **100 → 106–110%** over the length of the shot, with a linear or very soft ease-out, so the frame is never dead.
- **Feature push-in** (ClickUp planet, Gemini prompt bar): **100 → 120%** over **0.8–1.2 s** with a cubic ease-in-out (≈ `power2.inOut`), then hold or drift. This is the template for our **UI macro zoom**, which targets the element being clicked and keeps it readable at 1080 width.
- **3D card float** (Apple widgets): UI panels shown as rounded cards (radius 24–32 px, soft shadow) with a 2–4° tilt drift. We use this for real Gattai UI panels on the navy ground.
- **Orbit rings with icons** (ClickUp "too many disconnected apps"): the model for **8 agents joined by glowing lines**, as a ring of 8 agent nodes that link up in sequence.
- Presenter punch-in: 100 → 108% hard-cut zoom on emphasis words, used to hide jump cuts.

## 5. Transitions
- In the references, most changes are hard cuts on the beat, plus blur/scale cross-fades (DamzkLfAFYy) and motion-blurred fast moves (y2lc).
- **For us (guardrails):** hard cuts on beats, and **6–8-frame dissolves** (optionally with an 8 px blur peak) between sections only. No whip-pans, glitch or RGB split. The fast-move blur effect seen in y2lc is **not** used.

## 6. Sound
- All references use one driving music bed with hits aligned to the reveals (every text beat lands on a beat or sub-beat), and a riser into the logo.
- Ours: one music bed per reel, with section edits on downbeats. Soft whoosh (−24 dB) on card reveals, crisp click (−20 dB) on UI clicks, light typing, a short chime on generation complete, and a sub-bass hit (40–60 Hz, about 0.6 s decay) on the logo. Music is ducked −10 dB under speech.

## 7. Binding guardrails (checklist for every render)
- 1080×1920, 30 fps, yuv420p, BT.709 tags.
- Text and graphics **clear of the top 220 px, right 120 px and bottom 250 px**, and never over the presenter's face.
- Hook within 0–5 s, exactly as scripted. A 1.2 s pattern interrupt before the first software cut.
- Captions in 2–4-word static groups, no karaoke.
- Real Gattai UI only (no mock-ups), shown as ~120% macro zooms, never a full unreadable dashboard.
- Hard cuts plus 6–8-frame dissolves only.
- Centred logo + CTA held **1.5 s**, with the sub-bass hit.
- −14 ±1 LUFS integrated, TP ≤ −1.5 dBTP. Music −10 dB under dialogue.

## 8. Scoring sheet (each cut is compared with the closest reference, 1–5 each)
Pacing (change ≤2.5 s) · zoom motion (eased, 120%, readable) · type animation (stagger, weight contrast) · transitions (clean) · SFX/music sync · colour (navy/teal, low sat, natural skin). Anything scoring below 4 is reworked before review.

## Gaps
- **The Microsoft talking-head reference is not in the repo.** None of the 8 reels show a presenter, so presenter framing follows the report's description (mid-shot, soft background, few cuts) and the tone-mapped footage.
- The guardrails doc was not found locally. §7 is taken from the report and the master prompt.
