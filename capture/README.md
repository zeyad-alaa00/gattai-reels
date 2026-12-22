# capture/ — real Gattai UI states for the reels

The reels never use screen recordings. They use **still UI states**: real screenshots of the product at
3840×2160, each with the bounding box of the element in focus. HyperFrames then animates eased zooms,
cursor glides, clicks and typing over those stills, which keeps everything sharp at 2–3× zoom.

You usually **do not need to capture anything**: `python -m reel fetch-screens` downloads the states used
for the first reels into `screens/`. Capture again only when the product UI changed or a new reel needs
new screens.

## What is here

| File | What it does |
|---|---|
| `common.py` | The technique: 1920×1080 viewport at DPR 2 → 3840×2160 PNG; before each snapshot network idle, finite animations done, double `requestAnimationFrame`; scrollbars and caret hidden; `Recorder` rewrites `manifest.json` after **every** snapshot; `Cursor` eased mouse glides; `type_snapped` typing frames; `read_only` request guard; host-guarded `login`. |
| `flows/jd.py` | Job description: list → create (typed title) → review suggestions → draft → approve → line-manager form → versions. → `screens/jd_states/` |
| `flows/oma.py` | Maturity assessment: list → new form → wizard + "Suggest levels with AI" → results → executive report → confirm. → `screens/oma_states/` |
| `flows/future.py` | Platform overview, **read-only** (all non-GET requests aborted): home metrics, sidebar, 9 locked modules, approvals, notifications, Ask Gattai, audit log. → `screens/future_states/` |
| `flows/website.py` | Public https://gattai.ai, **read-only**, no login: hero, modules, journey stages, scroll frames, CTAs, mobile 9:16 stills. → `screens/web_states/` |
| `account.py` | Creates the fictional test account on your **local** demo (sign-up, Mailpit verification, onboarding). |
| `explore.py` | Screenshots routes and prints their headings / buttons / labels so you can write selectors. |
| `fetch.py` | `fetch_audio()` (Mixkit music + SFX from `assets/manifest.json`), `fetch_screens()` (GitHub release `screens.zip`), `pack_screens()` (maintainer: personal-data scan + build `dist/screens.zip`). |

## Run

From the repo root, with the repo's Python environment active (see the main README / `setup/`):

```sh
python -m playwright install chromium          # once
cp capture/.env.example capture/.env           # then edit, or: python -m capture.account signup
python -m capture.flows.jd                     # all default steps
python -m capture.flows.jd create review draft # only some steps (always in the flow's own order)
python -m capture.flows.oma
python -m capture.flows.future                 # run after jd + oma so there is data to show
python -m capture.flows.website
python -m capture.explore /jd /oma             # look at pages before writing a new flow
GATTAI_HEADED=1 python -m capture.flows.jd lm  # watch the browser while debugging
```

`python -m capture <jd|oma|future|website|account|explore|fetch-audio|fetch-screens|pack-screens>` is the same.
Each step first deletes its earlier takes (`rec.reset`) so file numbering restarts at `00`.

### Output: `screens/<set>/`

- `<SHOT>__NN_<name>.png` — 3840×2160 (mobile web stills 2160×3840).
- `manifest.json` — `{"<SHOT>": [{"img", "name", "focus", "scrollY", "url", "note", "pii", ...}], "_meta": ...}`.
  `focus` and `pii` boxes are **CSS px in the 1920×1080 frame**: multiply by 2 for PNG pixels.
  `pii` lists every visible e-mail / phone (and input holding one): compose must blur those boxes.
  The older `oma_states` manifest stores the same information as `redact: [[x0,y0,x1,y1], ...]`.
- `future_states/README.md` and `web_states/site_text.md` describe every shot and the exact on-screen text.

## The isolated demo (where captures run)

Captures run against the **isolated `gattai-e2e` Docker project** of the Gattai app, never against
production and never against the owner's protected stack.

| Service | Address |
|---|---|
| Frontend | http://localhost:5175 — a **host Vite copy** (`VITE_API_PROXY_TARGET=http://127.0.0.1:8003 npx vite --port 5175 --strictPort`), because the containerised Vite stalls on the Carbon SCSS compile while another stack polls the same disk |
| Backend | http://127.0.0.1:8003 |
| Mailpit | http://127.0.0.1:8028 (verification codes, format `XXXX-XXXX`) |
| AI | `AI_PROVIDER_MODE=recorded`: replays recorded AI fixtures, no API key, no cost |

Quirks the flows already handle:
- Recorded AI fixtures only match some roles. **Product Manager** works; an unknown role may stall at "Analysing".
- The JD **Approve** dialog has an "I have reviewed this content" checkbox that must be ticked before Approve.
- JD **version selectors are buttons** ("Version 1", "Version 2"), not tabs.
- The Free plan allows **2 maturity assessments**; `oma rename` reuses a leftover draft when both are used.
- Native `<select>` popups cannot be screenshotted headless; one frame is marked `_SYNTHETIC` in its name.

### Protected-database rules (summary of the app's `docs/setup.md`)

- Use only the `gattai-e2e` project (`docker compose -p gattai-e2e … -f infrastructure/compose.e2e.yml`).
- **Never** `down -v`, `volume rm` or `system prune` — that deletes databases.
- **Never** point Playwright at ports 5173 / 8001, and never touch the compose project named `gattai`.
- Stop with `docker compose -p gattai-e2e … down` (no `-v`).
- Never modify the app's own repository (the DEMO folder); the capture kit only drives a browser.
- On a fresh Mac without the protected stack, start the e2e project as in the app's `docs/setup.md`
  ("Isolated E2E stack"), then run `python -m capture.account signup`.

## Data rules

- **Fictional organisation only**: "Northwind Group", people such as "Sara Haddad" and "Omar Nasser",
  e-mails on `northwind-demo.test`. Never a real customer organisation, never a real person's account.
- **Blur every e-mail, phone number and personal name** that is visible in a frame used in a reel
  (the manifest's `pii` / `redact` boxes tell compose where). The test-account e-mail shows on the
  locked-module pages, approvals, audit log, members and settings.
- Credentials live only in `capture/.env` (gitignored). The kit never prints the password.
- Login refuses any host other than localhost / 127.0.0.1 / ::1 / *.localhost / *.test unless **you** set
  `GATTAI_ALLOW_REMOTE=1`, and it always refuses `gattai.ai` production hosts. `account.py` is local-only.
- The `future` and `website` flows are read-only: every non-GET request is aborted and listed in
  `_blocked_requests`. Hover, never click, buttons that would write (Notify me, Send, Approve).

## Writing a new flow

1. `python -m capture.explore /the/route` and read the printed headings / buttons / labels.
2. Copy `flows/future.py` (read-only) or `flows/jd.py` (writes to the demo DB) as a template.
3. For each beat of the shot list: scroll the element to a calm position (`scroll_to(page, loc, 0.3)`),
   `cur.glide(loc)` for hovers, `rec.snap(page, "<SHOT>", "<name>", focus_locator, note)`.
4. Snap every state the reel will animate between: empty → typed frames → hover → clicked → result.
5. Keep shot and frame names stable: `projects/<slug>/compose.py` refers to images by file name.

## Packaging screens for others (maintainer)

```sh
python -m capture pack-screens            # scans screens/ for e-mails/phones, writes dist/screens.zip
gh release upload <tag> dist/screens.zip --clobber
```

`fetch-screens` downloads `screens.zip` from the repo's GitHub release with `gh release download
--pattern screens.zip` (needs `gh auth login` and access to the repo). Fallback: set `GATTAI_SCREENS_ZIP`
to a local path or a URL of the zip.
