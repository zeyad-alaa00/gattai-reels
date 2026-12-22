> Historical record: this is the original plan for the first five reels, approved by Zeyad in December 2026. Paths such as `_work/` and `output/` refer to the original working folder, not to this repo. The plans for reels 03 (Avatar Recruiter) and 05 (How Gattai Changes Lives) have not been made yet; start from §3.3 and §3.5.

# PLAN — Gattai reels (for Zeyad's approval; no editing starts before it)

Date 2026-12-21 · Settings: `PROJECT_SETTINGS.md` · Look and rules: `STYLE_BIBLE.md` · Transcripts: `_work/transcripts/*.txt` · Contact sheets: `_work/sheets/`

## 0. Footage map (confirmed from transcripts and frames)

| Video | Presenter on camera | File | Framing |
|---|---|---|---|
| 1 JD Generator | Male presenter (beige blazer) | `JD/IMG_0677` (70 s, one take, O*NET line said twice) | Wide, standing, grey wall |
| 2 OMA | Female presenter (black top) | `OMA/IMG_0683` (wide) + `OMA/IMG_0684` (closer) | Same set, two sizes, so cuts work like a 2-camera shoot |
| 3 Avatar Recruiter | Female presenter | `references/IMG_0686` (65 s) | Wide, standing, bamboo corner |
| 4 Future of HR | Female presenter | `gattai/1/IMG_0637` (139 s; 16 s pause at 84–100 s) | Wide, seated on grey bean bag |
| 5 Changes Lives | Female presenter | `gattai/2/IMG_0688` (74 s) | Wide, seated in leather chair, stone wall |

All files are HLG HDR, converted with tone-map **C**. Every shot is wide (full body), so I crop the presenter to a **mid-shot** (waist-up, eyes on the upper third). That crop is about 1.4–1.6× from a 1080-wide source. With mild sharpening it holds for phone viewing; I check it on every cut. A second, tighter crop (head and shoulders) gives an A/B size for jump-cut cover.

> Names: I don't label the presenters. There are no lower-thirds, as decided.

## 1. ⚠ Lines spoken differently from the script — please listen (`output/_audio_check/*.mp3`)
Captions must match what is heard. Where the audio and the script differ, the choices are: (a) caption what was said; (b) cut the phrase; or (c) cover it with a card/B-roll and say it on screen only. My suggestion is in the last column.

| Clip | Script | Heard (Whisper) | Suggestion |
|---|---|---|---|
| `jd_01` | "legally risky" | "largely risky" (low confidence) | Probably said right; caption the script wording if your ear agrees |
| `jd_02` | "Powered by the **O*NET** academic database" | "Powered by **this** academic database" (both takes, high confidence) | **O*NET is likely not spoken.** Cover the line with the "O*NET Competency Based" card, captioned "Powered by the O*NET academic database" |
| `oma_01/02` | "our **Trojan Horse**" | "our **chosen horse**" (both takes, high confidence) | Cut "The OMA is our chosen horse," and start at "a powerful, often free tool…". A "Trojan horse" framing is risky on screen anyway |
| `oma_03` | "a **concrete** action plan" | "a **concentrated** action plan" (both takes) | Caption "a concrete action plan" under the action-plan B-roll if it's close enough by ear; otherwise trim to "…and, most importantly, an action plan" |
| `oma_0684` | "6 dimensions" | 0684 says "**three**" | Use 0683 ("six") for this line, never 0684 |
| `future_01` | "employers lead" | "employees lead" | Check by ear; if wrong, cover it with the "The Future of Work" card |
| `future_02` | "Balanced **Scorecard**" | "Balanced **Scoreboard**" (low confidence) | Check; the caption must say Scorecard only if that is what was said |
| `future_03` | "A JD approval instantly alerts the Recruiter" | "AGG's approval…" (low confidence) | Probably "A JD approval"; check |
| `future_04` | "global **standard**" | "global **standpoint**" | Check; if wrong, cut to "By 2027… Today, it's your competitive advantage" over a card |
| future (misc) | "infrastructure workspace your HR function runs on" / "compliance guardrails" | "infrastructure workplace where your HR function runs on" / "compliance guardians" | Caption as spoken only if it reads fine; I'll flag each at review |
| `lives_01` | "not guesswork" | "not in gas work" (low confidence) | Almost certainly "guesswork" |
| `rec_01` | "exact **competencies**" | "exact **components**" | Check |
| `rec_02` | "saving hours of administrative burden" | "saving hundreds of administrative burden hours" | "hundreds of hours" adds a claim not in the script. Cut to "…the back-and-forth of interview scheduling." |

## 2. Recording source for all B-roll (decision needed)
No old recordings exist in the repo, so everything is captured fresh:
- **Website:** public `https://gattai.ai`, read-only, with Playwright.
- **Product:** `DEMO/gattai-demo` on its **isolated `gattai-e2e` Docker project** (localhost:5175) with the **recorded-AI walkthrough overlay**. Its documentation confirms that project has its own Postgres containing only `gattai_verify`, so the protected `gattai` database is unreachable. AI generation replays saved fixtures, so JD/OMA generate **cannot fail or stall** on camera, which solves the 20 Dec audit risk without waiting for fixes. All data is local and synthetic: no customer tenants, no PII, and no change to any Gattai code, settings or deployment. Records created there (test JD, test assessment) live only in the throwaway e2e database.
- Commands (from `docs/setup.md`, run as written): `docker compose -p gattai-e2e -f infrastructure/compose.yml -f infrastructure/compose.walkthrough.yml -f infrastructure/compose.verify.yml -f infrastructure/compose.e2e.yml up …`, plus `assert_db_target --expect gattai_verify` before migrate. I never use `down -v` and never touch ports 5173/8001.
- If you'd rather record a hosted test environment instead (you sign in yourself), say so first; never production or a customer organisation.

## 3. Per-video plans
Shot types: **P** presenter (mid-shot) · **P2** tight crop · **UI** macro zoom on a real screen (~120%, eased 0.8–1.2 s) · **K** kinetic text card · **MG** motion graphic · **EC** end card. Timecodes are estimates on the cut timeline; final cuts snap to word boundaries.

### 3.1 JD Generator — ≈ 55 s (template)
**Takes** (single take): 0.00–5.66 hook · 6.16–8.70 · 9.72–14.54 · 14.84–16.72 · 16.92–32.94 (four options; dead air trimmed) · **40.86–49.08** (the 2nd O*NET take is complete; the 1st stops at "accurate.") · 49.08–52.86 · 53.42–62.00 · 62.76–66.74 CTA. The 66.7–70 s end is chatter and is dropped.

| Cut TC | Words | Shot | Source | Dur |
|---|---|---|---|---|
| 0:00.0 | "Writing job descriptions…" | **P2** hook, punch-in 108% on "tedious" | 0677 | 1.2 |
| 0:01.2 | "…tedious, inconsistent, and often legally risky" | **K** "Tedious. Inconsistent. Legally risky." word-by-word, presenter dimmed behind | HyperFrames | 3.8 |
| 0:05.0 | "Gattai's JD Generator solves this instantly." | **P** → **K** "JD Generator" title with teal box | 0677 + HF | 3.0 |
| 0:08.0 | "core piece of our product-led growth strategy" | **UI** JD list page, push-in to "New JD" | R-JD1 | 4.5 |
| 0:12.5 | "It offers four distinct options" | **MG** four teal pills stack in ("4 Interactive Options") | HF | 2.0 |
| 0:14.5 | "AI creates JD directly" | **UI** start card: click "AI creates JD", type title, Generate, progress, draft appears | R-JD1 | 4.5 |
| 0:19.0 | "AI works with line managers" | **UI** manager request form sent to the line manager | R-JD2 | 3.0 |
| 0:22.0 | "AI-driven JD review" | **UI** AI suggestion review, accept a suggestion | R-JD3 | 2.5 |
| 0:24.5 | "and user & LM JD review" | **P** + pill 4 highlights | 0677 + HF | 2.5 |
| 0:27.0 | "Powered by the O*NET academic database…" | **K** "O*NET Competency Based" → **UI** competencies section of the draft | HF + R-JD1 | 4.0 |
| 0:31.0 | "…accurate and aligned with global standards" | **P** | 0677 | 4.0 |
| 0:35.0 | "With built-in version control…" | **UI** Versions tab, diff highlights | R-JD4 | 4.0 |
| 0:39.0 | "This isn't just about saving time;" | **P2** | 0677 | 4.0 |
| 0:43.0 | "…flawless foundation for recruitment and performance management" | **UI** final JD scroll, approved state | R-JD1/4 | 4.5 |
| 0:47.5 | "Standardize your roles with AI…" | **P** (dissolve 8 f into EC) | 0677 | 4.0 |
| 0:51.5 | — | **EC** logo + sub-bass hit; "Try the Gattai JD Generator · gattai.ai · Book a demo", held 1.5 s | HF | 3.0 |

**Recordings R-JD (gattai-e2e):** R-JD1 `/jd` → New → StartCard "AI creates" → type "Senior HR Business Partner" → Generate → wait for draft → scroll to competencies/O*NET section · R-JD2 `/jd/requests`: create line-manager request, show the form · R-JD3 draft → Analysis/AI review tab → accept a suggestion · R-JD4 Versions tab → open diff · (extra) `/jd/upload` file upload, kept as a spare cutaway.

### 3.2 OMA — ≈ 52 s
**Takes:** hook 0683 0.00–7.14 · *(drop "The OMA is our chosen horse,")* 0684 ~9.0–14.7 "a powerful, often free tool that provides Gattai immense value immediately" (closer size) · 0683 15.38–25.40 (six dimensions + initial/reassessment) · 0684 26.28–32.46 (analyses practices) · 0683 35.86–44.04 · 0683 44.04–54.48 · CTA 0684 54.84–58.58 ("take the Gattai OMA now!", cleaner than 0683's stumble).

| Cut TC | Words | Shot | Source | Dur |
|---|---|---|---|---|
| 0:00 | "How mature is your HR function really?" | **P2** (0684 size) | 0683 | 2.4 |
| 0:02.4 | "Stop guessing and start measuring…" | **MG** radar outline drawing on, "AI & OMA Assessment" | HF | 4.6 |
| 0:07 | "a powerful, often free tool…" | **P** | 0684 | 5.0 |
| 0:12 | "6 critical dimensions" | **MG** 6 axes appear one by one, labelled with the real dimension names from the OMA framework | HF | 4.0 |
| 0:16 | "initial assessment or quarterly reassessment" | **UI** `/oma/new`: Initial vs Reassessment choice, click | R-OMA1 | 4.0 |
| 0:20 | "the AI deeply analyses your current practices…" | **UI** AnswerWizard answering 2 questions | R-OMA2 | 5.0 |
| 0:25 | "It doesn't just give you a score…" | **P** | 0683 | 3.0 |
| 0:28 | "…a visual radar chart" | **UI** Results tab, radar forms (real UI) → **K** "Maturity Score" | R-OMA3 | 4.0 |
| 0:32 | "and, most importantly, a concrete action plan" | **UI** Report/action-plan items | R-OMA4 | 4.0 |
| 0:36 | "exactly what is broken and the precise steps…" | **P2** | 0683 | 5.0 |
| 0:41 | "evidence-based foundation…" | **K** "Maturity Score & Action Plan" | HF | 4.5 |
| 0:45.5 | "Discover your maturity score today. Take the Gattai OMA now." | **P** | 0683/0684 | 4.0 |
| 0:49.5 | — | **EC** "Take the Gattai OMA · gattai.ai · Book a demo" | HF | 3.0 |

**R-OMA (gattai-e2e):** R-OMA1 `/oma/new` → choose type → create · R-OMA2 `/oma/:id/answer` → answer 2–3 items (recorded AI) · R-OMA3 Results tab radar + score · R-OMA4 Report tab action plan.

### 3.3 Avatar Recruiter — ≈ 56 s
**Takes:** 0.00–10.22 hook · 10.62–20.02 · 20.02–30.38 · 30.84–34.80 · 35.12–~40.5 (cut before "saving hundreds…") · 43.86–~52.0 "…allowing you to focus on" + **55.70–59.34** cleaner ending "…on the human connection during interviews." · CTA 59.66–63.48.

| Cut TC | Words | Shot | Source | Dur |
|---|---|---|---|---|
| 0:00 | "Finding the right talent takes time you don't have." | **P2** | 0686 | 3.5 |
| 0:03.5 | "What if an AI could screen, match, and schedule…" | **K** "Screen. Match. Schedule." | HF | 4.5 |
| 0:08 | "The Gattai Avatar Recruiter transforms talent acquisition" | **P** + **K** title "Avatar Recruiter" | 0686 | 4.0 |
| 0:12 | "External, Internal, Referral hiring" | **MG** three-way split cards light up in turn | HF | 5.0 |
| 0:17 | "Instead of manually reviewing hundreds of CVs" | **UI** CandidateImport: CV list arrives | R-REC1 | 4.0 |
| 0:21 | "reads, understands, and scores candidates…" | **UI** candidate scoring, zoom on a match % | R-REC2 | 5.0 |
| 0:26 | "It doesn't just filter keywords…" | **P** | 0686 | 4.0 |
| 0:30 | "the AI handles the back-and-forth of interview scheduling" | **UI** Interviews page / InterviewPlan slots | R-REC3 | 5.0 |
| 0:35 | "a curated shortlist of the best talent, complete with detailed match scores" | **UI** shortlist with scores → **K** "Match Scores & Scheduling" | R-REC2 + HF | 6.0 |
| 0:41 | "allowing you to focus on the human connection during interviews" | **P** | 0686 | 4.0 |
| 0:45 | "Stop screening. Start connecting…" | **P2** | 0686 | 4.0 |
| 0:49 | — | **EC** "Try the Avatar Recruiter today · gattai.ai · Book a demo" | HF | 3.0 |

**R-REC (gattai-e2e):** R-REC1 `/recruiter` → candidate import · R-REC2 matching/scores view · R-REC3 `/interviews` scheduling. *Risk:* if the demo's recruiter screens show no match scores, I'll tell you before using a different screen. No mock-ups.

### 3.4 The Future of HR Has Arrived — ≈ 110 s
**Takes:** 5.22–84.24 (body; trimmed between sentences) · *skip 84.24–100.2 pause* · 100.2–134.76 · drop the "Thank you" tail. Flagged lines are in §1.

Structure (one cutaway every 3–5 s):
- 0:00 hook: **P2** "Imagine taking weeks of HR admin…", then **K** "Weeks of admin →" collapsing into one glowing button ("One Press.") on "single press of a button", then **K** logo flash on "Welcome to Gattai".
- "disconnected HR tools… hire / manage performance / run payroll": **MG** three scattered app tiles drifting apart (ClickUp orbit style).
- "Gattai changes everything… not just another HR platform… infrastructure": **P**, then **UI** gattai.ai hero (W1).
- "automate 80%": **MG** counter ring 0 → 80% "80% Automation".
- "Our vision is simple…": **P**.
- "8 intelligent agents… unified system": **MG** 8 agent nodes on an orbit, connecting with glowing teal lines (agent names from gattai.ai).
- "Avatar Recruiter… HR Strategy Generator… JD generation… Payroll": **UI** gattai.ai module sections (W2–W5), one macro zoom per agent named.
- "modular by design… trigger each other": **K** "Modular by Design", then **MG** cascade "JD approved → Recruiter alerted" and "Resignation → Final settlement → New vacancy" (Rippling-style chain).
- "iPhone of HR… one ecosystem": **P**, then the 8 nodes collapsing into the logo.
- "By 2027…": **K** "The Future of Work".
- CTA: **P**, then "One Press. Complete HR.", then **EC** "Discover Gattai · gattai.ai · Book a demo" (W6: Book-a-demo button zoom).

**Website recordings (public, read-only):** W1 hero · W2–W5 one per module/agent section · W6 "Book a demo" CTA. Smooth scroll with a 120% zoom on the key headline.

### 3.5 How Gattai Changes Lives — ≈ 72 s
**Takes:** 0.00–72.10 in one pass (clean read; trim breaths). Drop the gibberish tail.
- Hook **P2**, then **K** "Elevating Human Potential".
- "automate 80%… the 20% that truly matters": **MG** 80/20 split bar, with "strategy, culture, growth" chips.
- HR professionals: **K** "No more spreadsheets", then **UI** approvals inbox (one click).
- Employees: **K** "Fairness & Transparency", then **UI** performance/training screen (light).
- Organizations: **K** "Data-Driven Decisions", then **UI** dashboard macro zoom (one metric card only).
- "bias minimized, potential maximized… evidence-based": **P** + **K**.
- CTA "Join the revolution…": **P**, then **EC**.
- *Gap:* the script asks for "faces, emotions, coaching session", but there is no people B-roll. So this film leans on the presenter plus kinetic cards. If you have team or office footage, it would lift this one.

## 4. Motion graphics (HyperFrames, brand navy/teal, Inter)
Four-option pills (JD) · O*NET card · radar forming over 6 dimensions (OMA) · External/Internal/Referral split · 8 agents on an orbit with glowing links · 80% counter ring · automation cascade chain · 80/20 split · title cards per video · end card (logo + CTA + sub-bass).

## 5. Music shortlist (Mixkit, Stock Music Free Licence — I confirm the terms and that the track is instrumental on each track page before download; YouTube Audio Library only with your OK)
| Video | Candidates |
|---|---|
| JD | "Close Up" (Michael Ramir C., 1:35, futuristic corporate) · "Ramp It Up" (Ahjay Stelino, 1:42) · "New Bass 01" (Lily J, 1:36) |
| OMA | "Uplifting Bass" (Lily J, 1:36) · "Coffee or Tea" (Michael Ramir C., 2:05) · "Close Up" |
| Avatar Recruiter | "Cat Walk" (Arulo, 2:04, driving house) · "Talent in the Air" (Diego Nava, 1:54) · "Ramp It Up" |
| Future of HR | "Better Times are Coming" (A. Magaña, 1:40; loop/edit to 110 s) · "Motivating Mornings" (Ahjay Stelino, 1:36) · "Sun in Your Eyes" (A. Magaña) |
| Changes Lives | "Running Out of Time" (Ahjay Stelino, 1:37, confident) · "It's Love" (Michael Ramir C., 1:37, uplifting) · "Digital Clouds" (A. Magaña, softer) |
SFX: Mixkit SFX (clicks, whoosh, typing, chime, sub-bass impact), each logged.

## 6. Gaps and risks
- **Spoken deviations** (§1) are the biggest content risk. They need your ear before captions are locked.
- **Mid-shot crop softness** from wide 1080 footage: mitigated with mild sharpening and a 2-size limit, and checked on every frame.
- **Future of HR at ≈110 s** is long for a reel. It follows "as long as the script needs", but the 16 s pause is cut.
- **People B-roll** for Changes Lives does not exist.
- **Demo recruiter UI** may not show match scores the way the script describes. I'll check before relying on it.
- **Laptop speed:** HyperFrames renders and 4K captures are slow on 4 cores, so they run in the background.
- No Gattai code, settings or deployment is touched. The isolated e2e Docker project is started and stopped only (never `-v`).

## 7. Time, pros/cons, impact
| Part | Time (est.) | Pros | Cons / your effort |
|---|---|---|---|
| Start e2e stack + record JD/OMA/REC (~20 takes) | 3–4 h | deterministic AI, safe data, no sign-in | Docker uses ~8 GB RAM while running |
| Website captures | 1 h | public, no risk | — |
| JD template edit + QA | 6–8 h | sets every reusable piece | you review once |
| OMA, REC, Lives | 3–4 h each | reuse template | — |
| Future of HR | 5–6 h | most graphics | longest |
| **Your part** | ~20 min | listen to the 12 clips in `_audio_check/`, approve this plan | — |

## Decisions I need
1. Approve this plan (shot lists + recording source = isolated gattai-e2e with recorded AI).
2. Verdicts on the §1 audio clips (or "use your suggestions").
