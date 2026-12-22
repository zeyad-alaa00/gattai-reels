# Gattai brand kit for the reels

## Files

| File | Use |
|---|---|
| `logo.png` | Original logo artwork (1684×934, on its own navy background `#031225`). Use it when the logo sits on a navy frame. |
| `logo_transparent.png` | The same logo keyed to a transparent background (867×271, RGBA). Use it for the end card and anything over the glow / UI. |
| `fonts/InterVariable.woff2` | Inter variable font (weights 100–900 in one file). This is the only font in the reels. |
| `fonts/OFL.txt` | SIL Open Font License 1.1 for Inter (© The Inter Project Authors). Keep it next to the font. |

In HyperFrames: `@font-face{font-family:Inter;src:url(assets/InterVariable.woff2) format('woff2');font-weight:100 900}`.

## Colours

| Token | Hex | Where |
|---|---|---|
| Navy (ground) | `#010F23` | Frame background of every reel. |
| Teal gradient | `#04988E` → `#00B79F` → `#00CCAC` | The one accent: key words, highlight boxes, pills, progress, glow and light beams. Use it as a gradient (left→right or along the beam), never as a flat new hue. |
| Ink | `#F8FAFC` | All text on navy. |

No other hues except inside real UI captures. Glows are teal at 15–25 % opacity, soft and off-centre.

## Type (Inter)

| Weight | Use |
|---|---|
| 900 Black | Huge numbers / single-word hits (150–560 px). |
| 800 ExtraBold | Titles and key words (92–148 px). |
| 650–700 | Chips, `gattai.ai` pill text, short labels. |
| 600 SemiBold | Captions (58–64 px, ink, soft 0 2 12 px shadow at 50 %), sub-titles, CTA line (52 px). |
| 500 Medium | Most words in kinetic text; small UI labels (32 px). |
| 100 Thin | Only for contrast in a weight-shift reveal. |

Weight contrast carries emphasis: Medium for most words, Bold/Black + teal on the key word.

## Safe zone (1080×1920, 9:16)

Keep all text and graphics inside **x 120–960, y 220–1670**: clear of the top **220**, the left/right **120**
and the bottom **250** px (Instagram / TikTok / LinkedIn UI). UI captures may overflow the box while they
zoom (they are image, not text), but captions and overlay text never do.

## Logo usage

- Always on navy (`#010F23`) or over the teal glow; never on white, never recoloured, never stretched.
- Clear space around the mark at least the height of the "G".
- End card: logo mark ~220 px tall, centred at x 540, y ≈ 760.
- Use `logo_transparent.png` for compositing; `logo.png` only full-frame on navy.

## CTA end-card rule

Every reel ends on a centred lockup that is **held, settled, for 1.5 s** (no motion except a slow glow):

1. Logo (as above) lands with the sub-bass hit.
2. The CTA line from the script (Inter 600, 52 px, ink) at y ≈ 1040.
3. A `gattai.ai` pill (height 88, Inter 700 at 40 px, 2 px teal outline, teal glow) at y ≈ 1160.

Everything stays inside the safe zone. Details and timing: `docs/MOTION_RECIPES.md` (C6) and `docs/STYLE_BIBLE.md`.
