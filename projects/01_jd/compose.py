"""01 · JD Generator - HyperFrames composition (animation layer) + SFX cues.

Run:  python -m reel compose 01_jd      (or: python projects/01_jd/compose.py)
In:   work/01_jd/build/presenter.mp4, edl.json (final v2 cut, 43.167 s), screens/jd_states, brand/
Out:  work/01_jd/hf/ (index.html + assets) and work/01_jd/build/sfx.json

Every time below is a second on the FINAL cut (v2). The music's final hit lands on the logo at 43.5 s.
UI states are real Gattai screens (fictional test org "Northwind Group"), captured at 3840x2160.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hf_kit import (EDL, F, Reel, captions, end_card, glass_card, ground, momentum_out, pills_scene,  # noqa: E402
                    presenter, punch, settle, title_lockup, ui_shot)

SLUG = "01_jd"
edl = EDL.load(SLUG)
PRES_END = edl.total          # 43.167
LOGO_HIT = 43.50              # the music's own final hit (see audio notes)
TOTAL = 46.60                 # logo + CTA held > 1.5 s after the pill lands

r = Reel(total=TOTAL)
r.screens("jd_states")
# the approver e-mail line (test account) on the version screens: filled with the background colour
r.redact = {"H_versions": [(326, 492, 812, 516)], "I_approve__04": [(326, 737, 812, 761)]}

# ----------------------------------------------------------------------------- presenter
presenter(r, PRES_END)
for t, d in [(5.13, 0.7), (7.80, 0.01), (28.567, 0.7), (33.797, 0.01), (39.20, 0.7)]:   # back from cutaways
    settle(r, t, d)
punch(r, 34.98, 35.63)        # "saving time"
punch(r, 41.70)               # "JD Generator" (held into the end card)

# ----------------------------------------------------------------------------- K1 hook "Tedious. Inconsistent. Legally risky."
t0, t1 = 1.40, 5.13
inner = ground(r, "k1", t0, t1, "JD") + """
<div class="k1block">
  <div class="k1l"><span class="w w1">Tedious.</span></div>
  <div class="k1l"><span class="w w2">Inconsistent.</span></div>
  <div class="k1l"><span class="w w3">Legally</span> <span class="w w4 hl"><i class="hlbox"></i><b>risky.</b></span></div>
</div>"""
r.clip("k1", t0, t1, inner)
for sel, t in [(".w1", 1.80), (".w2", 2.58), (".w3", 3.74), (".w4", 4.44)]:
    r.tl(f'tl.fromTo("#k1 {sel}",{{opacity:0,y:22,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(7):.3f},ease:"power2.out"}},{t:.3f});')
    r.sfx(t, "whoosh-fast-small-sweep.wav", -27)
r.tl('tl.to("#k1 .w1",{opacity:0.5,duration:0.2},2.58);tl.to("#k1 .w2",{opacity:0.5,duration:0.2},3.74);',
     'tl.fromTo("#k1 .hlbox",{scaleX:0},{scaleX:1,duration:0.2,ease:"power3.out"},4.52);',
     'tl.to("#k1 .w4 b",{color:"#010F23",duration:0.1},4.56);',
     'tl.fromTo("#k1 .k1block",{scale:1},{scale:1.1,duration:0.1,ease:"power2.out"},4.58);',
     'tl.to("#k1 .k1block",{scale:1.06,x:-10,duration:0.28,ease:"none"},4.68);',
     'tl.fromTo("#k1 .k1block",{opacity:0},{opacity:1,duration:0.01},1.40);')
momentum_out(r, "#k1 .k1block", t1)
r.sfx(4.56, "click-modern-box-check.wav", -24)

# ----------------------------------------------------------------------------- K2 title "JD Generator"
title_lockup(r, "k2", 5.55, 7.80, "JD", "Generator", t_slam=5.56, t_sub=5.76)

# ----------------------------------------------------------------------------- MG four option pills
pills_scene(r, "mg", 11.217, 13.217, "4 Interactive Options",
            ["AI creates JD directly", "AI works with line managers", "AI-driven JD review", "User &amp; LM JD review"],
            times=[11.747, 12.007, 12.267, 12.527], t_focus=12.867, ghost="4")

# ----------------------------------------------------------------------------- UI shots (real screens)
# UI1 list -> New JD -> method cards
ui_shot(r, "A_list", 8.737, 11.217, "Job descriptions",
        [(8.737, "00_list"), (9.517, "01_hover_new"), (10.087, "02_new_page")],
        [(8.737, 470, 300, 560, 0, ""), (9.517, 1690, 230, 480, .74, "power2.inOut"),
         (10.087, 1690, 230, 480, 0.01, "none"), (11.167, 640, 470, 760, 0.95, "power2.inOut")],
        cursor=[(8.737, 700, 420, 0), (9.617, 1782, 168, .85), (10.267, 1782, 168, .1), (10.967, 560, 470, .7)],
        clicks=[9.987], img="A_list")
# UI2 type role title -> Generate -> progress -> suggestions
st = [(13.217, "00_empty")] + [(13.387 + i * 0.14, f) for i, f in enumerate(
    ["01_type01", "02_type03", "03_type05", "04_type07", "05_type09", "06_type11", "07_type13", "08_type14"])]
st += [(14.617, "09_hover_generate"), (14.967, "10_progress1"), (15.287, "11_progress2"), (15.617, "12_suggestions")]
ui_shot(r, "C_create", 13.217, 15.917, "01 · AI creates JD directly", st,
        [(13.217, 600, 740, 540, 0, ""), (14.567, 540, 840, 520, 1.2, "power1.inOut"),
         (14.967, 1100, 520, 960, .01, "none"), (15.617, 1100, 520, 960, .01, "none"), (15.917, 900, 380, 820, .3, "power2.out")],
        cursor=[(13.217, 700, 800, 0), (14.567, 432, 1094, .6)],
        clicks=[14.887], img="C_create")
r.sfx(13.387, "typing-short-electronic.wav", -26, 1.2)
r.sfx(15.617, "chime-confirmation-tone.wav", -22)
# UI3 Ask the line manager
ui_shot(r, "D_lm", 15.917, 18.217, "02 · AI works with line managers",
        [(15.917, "00_hover_card"), (16.517, "01_form"), (16.917, "02_filled_manager"), (17.217, "03_filled_department"),
         (17.517, "04_filled_manager"), (17.817, "05_filled_role"), (18.047, "06_hover_send")],
        [(15.917, 1500, 470, 700, 0, ""), (16.517, 1560, 470, 640, .5, "power2.out"), (16.527, 640, 560, 700, .01, "none"),
         (17.217, 610, 600, 600, .6, "power2.inOut"), (17.817, 1300, 600, 600, .6, "power2.inOut"),
         (18.167, 760, 820, 700, .35, "power2.inOut")],
        cursor=[(15.917, 1500, 520, 0), (16.367, 1630, 440, .4), (16.967, 480, 600, .3), (17.267, 820, 600, .3),
                (17.567, 1200, 600, .3), (17.867, 1600, 600, .3), (18.117, 395, 1000, .25)],
        clicks=[16.417, 18.147], img="D_lm")
r.sfx(16.867, "typing-short-electronic.wav", -28, 1.0)
# UI4 AI-driven JD review
ui_shot(r, "E_review", 18.217, 20.417, "03 · AI-driven JD review",
        [(18.217, "00_hover_review"), (18.617, "01_review_list"), (18.967, "02_hover_apply0"), (19.217, "03_applied0"),
         (19.467, "04_hover_apply1"), (19.717, "05_applied1"), (19.917, "06_hover_apply2"), (20.117, "07_applied2")],
        [(18.217, 640, 980, 760, 0, ""), (18.627, 600, 360, 600, .01, "none"), (20.367, 590, 380, 560, 1.6, "power1.inOut")],
        cursor=[(18.217, 760, 1060, 0), (18.517, 640, 984, .25), (18.947, 537, 340, .3), (19.447, 537, 376, .2),
                (19.897, 537, 412, .2)],
        clicks=[18.547, 19.187, 19.687, 20.097], img="E_review")
# UI5 User & LM review -> approve
ui_shot(r, "I_approve", 20.417, 22.667, "04 · User &amp; LM JD review",
        [(20.417, "00_hover_approve"), (20.867, "01_dialog"), (21.417, "02_dialog_checked"), (21.867, "03_dialog_hover_approve"),
         (22.287, "04_approved_top")],
        [(20.417, 560, 930, 700, 0, ""), (20.877, 960, 560, 960, .01, "none"), (21.467, 820, 545, 680, .5, "power2.inOut"),
         (21.967, 1140, 600, 680, .45, "power2.inOut"), (22.297, 760, 420, 820, .01, "none")],
        cursor=[(20.417, 520, 1060, 0), (20.667, 371, 1008, .22), (21.317, 548, 533, .35), (21.817, 1190, 626, .35)],
        clicks=[20.717, 21.367, 22.167], img="I_approve")
r.sfx(22.317, "chime-positive-notification.wav", -24)
# UI6 competencies
ui_shot(r, "G_draft", 25.367, 28.567, "Competency-based",
        [(25.367, "03_doc_top"), (26.117, "04_competencies")],
        [(25.367, 700, 300, 900, 0, ""), (26.067, 620, 300, 760, .7, "power1.inOut"), (26.127, 760, 320, 760, .01, "none"),
         (28.467, 595, 290, 530, 2.3, "power2.inOut")], img="G_draft")
# UI7 version control
ui_shot(r, "H_versions", 31.417, 33.797, "Built-in version control",
        [(31.417, "00_versions"), (32.617, "01_hover_v1"), (33.117, "02_v1_open")],
        [(31.417, 820, 420, 960, 0, ""), (32.667, 600, 420, 620, 1.2, "power2.inOut"), (33.767, 560, 430, 600, 1.0, "none")],
        cursor=[(31.417, 900, 650, 0), (32.567, 526, 394, .9)],
        clicks=[33.067], img="H_versions")
# UI8 foundation for recruitment (interview questions) and performance management (KPIs)
ui_shot(r, "U8", 35.63, 39.20, "Interview questions · KPIs",
        [(35.63, "03_doc_top"), (37.58, "06_interview"), (38.33, "05_kpis")],
        [(35.63, 700, 300, 760, 0, ""), (37.50, 620, 250, 600, 1.85, "power1.inOut"), (37.59, 610, 300, 580, .01, "none"),
         (38.34, 610, 330, 580, .01, "none"), (39.15, 600, 330, 540, .8, "power1.inOut")],
        extra='<div class="chips"><span class="chip c0">Recruitment</span><span class="chip c1">Performance</span></div>',
        img="G_draft")

# ----------------------------------------------------------------------------- K3 O*NET card
glass_card(r, "k3", 22.667, 25.367, "O*NET", "*", "Competency Based", "Academic competency database", ghost="O*NET")

# ----------------------------------------------------------------------------- end card
end_card(r, 43.00, LOGO_HIT, TOTAL, "Try the Gattai JD Generator", cta="Book a demo")

# ----------------------------------------------------------------------------- captions (word times from words.json)
CAPS = [
    (0.00, 1.40, "Writing job descriptions is"),
    (5.13, 6.28, "Gattai's JD Generator"), (6.28, 7.80, "solves this instantly."),
    (7.80, 8.62, "The JD Generator"), (8.62, 9.48, "is a core piece"), (9.48, 10.24, "of our product-led"),
    (10.24, 11.20, "growth strategy."),
    (11.20, 12.25, "It offers four"), (12.25, 13.22, "distinct options."),
    (13.22, 13.92, "The first one is"), (13.92, 15.67, "AI creates JD directly."),
    (15.92, 17.06, "Then AI works"), (17.06, 17.74, "with line managers,"), (17.74, 19.92, "or AI-driven JD review,"),
    (19.92, 21.62, "and user &amp; LM"), (21.62, 22.67, "JD review."),
    (22.67, 23.70, "Powered by the O*NET"), (23.70, 24.74, "academic database,"), (24.74, 25.70, "it ensures that every"),
    (25.70, 26.58, "job description is"), (26.58, 28.68, "competency-based, accurate,"), (28.68, 29.34, "and aligned"),
    (29.34, 30.54, "with global standards."),
    (30.56, 31.88, "With built-in version control,"), (31.88, 33.02, "you never lose track"), (33.02, 33.80, "of the changes."),
    (33.80, 34.48, "This isn't just"), (34.48, 35.63, "about saving time."),
    (35.63, 36.56, "It's about creating"), (36.56, 37.60, "the flawless foundation"), (37.60, 38.36, "for recruitment"),
    (38.36, 39.20, "and performance management."),
    (39.20, 40.16, "Standardize your roles"), (40.16, 40.74, "with AI."), (40.74, 42.10, "Try the Gattai"),
    (42.10, 43.10, "JD Generator."),
]
captions(r, CAPS)

# chips in UI8
r.tl('tl.fromTo("#U8 .c0",{scale:0,opacity:0},{scale:1,opacity:1,duration:.6,ease:"back.out(1.6)"},37.62);',
     'tl.fromTo("#U8 .c1",{scale:0,opacity:0},{scale:1,opacity:1,duration:.6,ease:"back.out(1.6)"},38.36);')
r.sfx(37.62, "pop-explainer-light-whoosh.wav", -24)
r.sfx(38.36, "pop-explainer-light-whoosh.wav", -24)

if __name__ == "__main__":
    r.write(SLUG)
