"""02 · OMA (Organisational Maturity Assessment) - HyperFrames composition + SFX cues.

Run:  python -m reel compose 02_oma      (or: python projects/02_oma/compose.py)
In:   work/02_oma/build/presenter.mp4 + edl.json, screens/oma_states, brand/
Out:  work/02_oma/hf/ and work/02_oma/build/sfx.json

All cue times are SOURCE-word times pushed through the EDL: edl.at("s03", 19.06) = when the presenter
says that word on the final cut, so re-trimming the voice never desyncs graphics.
The radar uses the real assessment scores of the demo org (fictional "Northwind Group").
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hf_kit import (EDL, F, RadarData, Reel, captions, chained, creep, end_card, ground, momentum_out,  # noqa: E402
                    punch, presenter, radar_scene, settle, ui_shot)

SLUG = "02_oma"
edl = EDL.load(SLUG)
T, SEG = edl.at, edl.seg
PRES_END = edl.total
LOGO_HIT = round(PRES_END + 0.40, 3)
TOTAL = round(LOGO_HIT + 3.10, 3)

r = Reel(total=TOTAL)
r.screens("oma_states")    # manifest.json 'redact' rects (test e-mails) are applied automatically

# real OMA result of the demo org, 12 areas in wizard order (maturity 1-5); the AI areas are flagged (weakest)
RADAR = RadarData(
    areas=[(["Leadership"], 3, False), (["Trust &", "Accountability"], 3, False), (["Financial"], 2, False),
           (["Customer", "Experience"], 4, False), (["Measurement"], 2, False), (["Process"], 3, False),
           (["Tools &", "Technology"], 3, False), (["Innovation", "& Growth"], 2, False), (["Training"], 3, False),
           (["<b>AI</b>", "Strategy"], 1, True), (["<b>AI</b>", "Adoption"], 2, True), (["Data & <b>AI</b>"], 1, True)],
    overall=2.4, stage="Stage 2 · Defined", chips=[("Organizational", 2.8, "org"), ("AI", 1.3, "ai")])

# ============================================================================= cue times (source words -> timeline)
C = dict(
    really=T("s01", 2.38), k1=T("s01", 2.84), stop=T("s01", 2.92), guessing=T("s01", 3.14), start=T("s01", 3.74),
    measuring=T("s01", 4.10), k2=T("s01", 4.62), with_=T("s01", 4.58), gattais=T("s01", 4.88), org=T("s01", 5.48),
    mat=T("s01", 6.18), assess=T("s01", 6.70),
    s02=SEG["s02"]["start"], free=T("s02", 12.84), ui_new=T("s02", 13.12), provides=T("s02", 13.66), immense=T("s02", 14.72),
    s03=SEG["s03"]["start"], across=T("s03", 17.02), critical=T("s03", 18.46), dims=T("s03", 19.06), hr=T("s03", 19.88),
    ui_type=T("s03", 21.12), initial=T("s03", 22.46), or_=T("s03", 23.38), quarterly=T("s03", 24.14), reass=T("s03", 24.48),
    s04=SEG["s04"]["start"], analyses=T("s04", 27.58), ui_ai=T("s04", 28.20), current=T("s04", 28.80), practices=T("s04", 29.22),
    against=T("s04", 29.70), industry=T("s04", 30.68),
    s05=SEG["s05"]["start"], score=T("s05", 37.22), radar=T("s05", 37.90), generates=T("s05", 38.30), visual=T("s05", 39.12),
    chart=T("s05", 39.46), radar_end=T("s05", 40.90), importantly=T("s05", 40.94),
    s06=SEG["s06"]["start"], action=T("s06", 42.84),
    tells=T("s07", 44.50), exactly=T("s07", 44.68), broken_shot=T("s07", 45.06), broken=T("s07", 46.02),
    steps_shot=T("s07", 46.92), precise=T("s07", 47.16), fix=T("s07", 48.60),
    s08=SEG["s08"]["start"], found=T("s08", 51.40), for_=T("s08", 52.12), entire=T("s08", 52.84), hrt=T("s08", 53.24),
    s09=SEG["s09"]["start"], ui_score=T("s09", 55.02), score9=T("s09", 55.48), take=T("s09", 56.74), oma=T("s09", 57.62),
)

# ----------------------------------------------------------------------------- presenter
presenter(r, PRES_END)
for t in [C["s02"], C["s03"], C["s04"], C["radar_end"], C["s08"], C["take"]]:   # back from cutaways
    settle(r, t)
creep(r, 0, C["k1"])                              # hook creep 1 -> 1.035
punch(r, C["really"])                             # punch on "really?"
punch(r, C["s05"] + 1.1, C["radar"])
punch(r, C["oma"] - 0.06)                         # punch on "OMA now"

# ----------------------------------------------------------------------------- K1 "Stop guessing. Start measuring."
t0, t1 = C["k1"], C["k2"]
inner = ground(r, "k1", t0, t1) + """
<div class="k1block">
  <div class="k1l l1"><span class="w w1">Stop</span> <span class="w w2 strike"><b>guessing.</b><i class="strk"></i></span></div>
  <div class="k1l l2"><span class="w w3">Start</span> <span class="w w4 hl"><i class="hlbox"></i><b>measuring.</b></span></div>
</div>"""
r.clip("k1", t0, t1, inner)
for sel, t in [(".w1", C["stop"] - F(2)), (".w2", C["guessing"] - F(2)), (".w3", C["start"] - F(2)), (".w4", C["measuring"] - F(2))]:
    r.tl(f'tl.fromTo("#k1 {sel}",{{opacity:0,y:22,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(6):.3f},ease:"power2.out"}},{t:.3f});')
    r.sfx(t, "whoosh-fast-small-sweep.wav", -27)
r.tl(f'tl.fromTo("#k1 .strk",{{scaleX:0}},{{scaleX:1,duration:{F(6):.3f},ease:"power3.out"}},{C["guessing"] + 0.30:.3f});',
     f'tl.to("#k1 .l1",{{opacity:0.42,duration:{F(6):.3f}}},{C["start"]:.3f});',
     f'tl.fromTo("#k1 .hlbox",{{scaleX:0}},{{scaleX:1,duration:{F(6):.3f},ease:"power3.out"}},{C["measuring"] + F(4):.3f});',
     f'tl.to("#k1 .w4 b",{{color:"#010F23",duration:{F(3):.3f}}},{C["measuring"] + F(6):.3f});',
     f'tl.fromTo("#k1 .k1block",{{scale:1}},{{scale:1.12,duration:{F(3):.3f},ease:"power2.out"}},{C["measuring"] + F(4):.3f});',
     f'tl.to("#k1 .k1block",{{scale:1.07,x:-12,duration:{t1 - C["measuring"] - F(12):.3f},ease:"none"}},{C["measuring"] + F(7):.3f});')
momentum_out(r, "#k1 .k1block", t1)
r.sfx(C["guessing"] + 0.30, "click-mouse-close.wav", -26)
r.sfx(C["measuring"] + F(4), "click-modern-box-check.wav", -24)

# ----------------------------------------------------------------------------- K2 OMA title (bespoke: pre-line, orbit rings, 3 words)
t0, t1 = C["k2"], C["s02"]
inner = ground(r, "k2", t0, t1) + """
<div class="k2glow"></div><div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
<div class="k2lock"><div class="k2pre">Gattai&rsquo;s</div><div class="k2jd">OMA</div>
 <div class="k2gen"><span class="ow">Organisational</span> <span class="ow">Maturity</span> <span class="ow">Assessment</span></div>
 <i class="br tl"></i><i class="br tr"></i><i class="br bl"></i><i class="br brr"></i></div>"""
r.clip("k2", t0, t1, inner)
ts = C["k2"] + F(1)
r.tl(f'tl.fromTo("#k2 .k2pre",{{opacity:0,y:14,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(6):.3f},ease:"power2.out"}},{C["k2"] + F(1):.3f});',
     f'tl.fromTo("#k2 .k2jd",{{scale:3.2,opacity:0.5,filter:"blur(18px)"}},{{scale:1,opacity:1,duration:{F(18):.3f},ease:"expo.out"}},{ts:.3f});',
     f'tl.to("#k2 .k2jd",{{filter:"blur(0px)",duration:{F(8):.3f},ease:"power2.out"}},{ts:.3f});')
for i, t in enumerate([C["org"], C["mat"], C["assess"]]):
    r.tl(f'tl.fromTo("#k2 .ow:nth-child({i + 1})",{{opacity:0,y:16,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(6):.3f},ease:"power2.out"}},{t - F(2):.3f});')
r.tl(f'tl.fromTo("#k2 .k2glow",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:{F(20):.3f},ease:"power2.out"}},{ts:.3f});',
     f'tl.fromTo("#k2 .br",{{scale:.7,opacity:0}},{{scale:1,opacity:1,duration:{F(10):.3f},ease:"power2.out"}},{ts + F(6):.3f});')
for i, (a, b) in enumerate([(0.55, 40), (0.75, -28), (0.95, 18)]):
    r.tl(f'tl.fromTo("#k2 .o{i + 1}",{{scale:{a - .25:.2f},opacity:0,rotation:0}},{{scale:{a:.2f},opacity:1,rotation:{b},duration:{t1 - ts:.3f},ease:"expo.out"}},{ts + F(2 * i):.3f});')
r.tl(f'tl.to("#k2 .k2lock",{{scale:1.05,duration:{t1 - ts - F(20):.3f},ease:"none"}},{ts + F(15):.3f});')
momentum_out(r, "#k2 .k2lock", t1)
r.sfx(ts - 0.58 + F(3), "impact-cinematic-whoosh-deep.mp3", -22, 1.4)   # peak (0.58 s in) on the OMA slam

# ----------------------------------------------------------------------------- UI: new assessment (name + description typing)
st = [(C["ui_new"], "00_empty"), (C["ui_new"] + 0.40, "01_name_typed")]
st += [(C["ui_new"] + 1.25 + i * 0.30, f) for i, f in enumerate(["05_desc00", "06_desc12", "07_desc24", "08_desc36"])]
ui_shot(r, "U_new", C["ui_new"], C["s03"], "New maturity assessment", st,
        [(C["ui_new"], 700, 560, 900, 0, ""), (C["ui_new"] + 1.0, 575, 420, 560, 1.0, "power2.inOut"),
         (C["s03"] - 0.05, 565, 590, 540, 1.6, "power2.inOut")],
        cursor=[(C["ui_new"], 760, 700, 0), (C["ui_new"] + 0.35, 520, 413, .35), (C["ui_new"] + 1.15, 520, 600, .5)],
        clicks=[C["ui_new"] + 1.18], img="O2_new")
r.sfx(C["ui_new"] + 0.10, "typing-short-electronic.wav", -28, 0.5)
r.sfx(C["ui_new"] + 1.25, "typing-soft-digital-keyboard-long.wav", -28, 1.6)

# ----------------------------------------------------------------------------- MG radar: critical dimensions (axes build)
radar_scene(r, "rd1", C["across"], C["ui_type"], "axes",
            {"head": C["across"] + 0.05, "axes_start": C["critical"] - 0.25, "axes_end": C["hr"] + 0.55}, RADAR)

# ----------------------------------------------------------------------------- UI: Initial vs Reassessment
ui_shot(r, "U_type", C["ui_type"], C["s04"], "Initial or reassessment",
        [(C["ui_type"], "02_type_hover_initial"), (C["reass"] - 0.04, "03_type_reassessment")],
        [(C["ui_type"], 700, 470, 760, 0, ""), (C["initial"] + 0.2, 575, 470, 560, 1.2, "power2.inOut"),
         (C["s04"] - 0.05, 555, 500, 520, C["s04"] - C["initial"] - 0.3, "power1.inOut")],
        cursor=[(C["ui_type"], 900, 640, 0), (C["initial"] + 0.1, 980, 494, .7), (C["or_"] + 0.4, 1040, 494, .5)],
        clicks=[C["initial"] + 0.18, C["reass"] - 0.10], img="O2_new",
        extra='<div class="chips"><span class="chip c0">Initial assessment</span><span class="chip c1">Quarterly reassessment</span></div>')
r.tl(f'tl.fromTo("#U_type .c0",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{F(18):.3f},ease:"back.out(1.6)"}},{C["initial"]:.3f});',
     f'tl.fromTo("#U_type .c1",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{F(18):.3f},ease:"back.out(1.6)"}},{C["quarterly"]:.3f});',
     f'tl.to("#U_type .c0",{{opacity:.45,duration:{F(6):.3f}}},{C["quarterly"]:.3f});')
r.sfx(C["initial"], "pop-explainer-light-whoosh.wav", -24)
r.sfx(C["quarterly"], "pop-explainer-light-whoosh.wav", -24)

# ----------------------------------------------------------------------------- UI: AI suggests levels -> accept
ta = C["ui_ai"]
ui_shot(r, "U_ai", ta, C["s05"], "AI analyses your practices",
        [(ta, "01_hover_suggest_ai"), (ta + 0.30, "02_suggesting0"), (ta + 0.85, "03_ai_suggestion1"),
         (ta + 2.00, "04_hover_accept1"), (ta + 2.45, "05_accepted1")],
        [(ta, 1690, 416, 620, 0, ""), (ta + 0.84, 1700, 416, 560, .84, "power1.out"), (ta + 0.86, 625, 470, 640, .01, "none"),
         (ta + 2.35, 605, 470, 580, 1.45, "power1.inOut"), (C["s05"] - 0.05, 640, 540, 700, .6, "power2.inOut")],
        cursor=[(ta, 1560, 520, 0), (ta + 0.22, 1700, 416, .22), (ta + 0.87, 700, 520, .01), (ta + 1.95, 395, 433, .6)],
        clicks=[ta + 0.24, ta + 2.35], img="O3_answer")
r.sfx(ta + 0.85, "chime-confirmation-tone.wav", -22)

# ----------------------------------------------------------------------------- MG radar: full chart with the real scores
radar_scene(r, "rd2", C["radar"], C["radar_end"], "full", {"poly": C["visual"] - 0.15, "score": C["chart"] - 0.25}, RADAR)

# ----------------------------------------------------------------------------- UI: action plan / what is broken / precise steps
ui_shot(r, "U_plan", C["s06"], C["broken_shot"], "Action plan",
        [(C["s06"], "04_priority1")],
        [(C["s06"], 700, 330, 900, 0, ""), (C["broken_shot"] - 0.05, 560, 250, 560, C["broken_shot"] - C["s06"] - 0.05, "power2.inOut")],
        img="O5_plan")
ui_shot(r, "U_prof", C["broken_shot"], C["steps_shot"], "What is broken",
        [(C["broken_shot"], "08_maturity_profile"), (C["broken"] - 0.10, "10_row_ai")],
        [(C["broken_shot"], 1000, 420, 1240, 0, ""), (C["broken"] + 0.05, 1290, 600, 560, 0.95, "power2.inOut"),
         (C["steps_shot"] - 0.05, 1300, 610, 530, C["steps_shot"] - C["broken"] - 0.1, "none")],
        img="O4_results")
ui_shot(r, "U_steps", C["steps_shot"], C["s08"], "Precise steps to fix it",
        [(C["steps_shot"], "04_priority1")],
        [(C["steps_shot"], 560, 260, 600, 0, ""), (C["s08"] - 0.05, 540, 320, 520, C["s08"] - C["steps_shot"] - 0.05, "power1.inOut")],
        img="O5_plan")
r.sfx(C["precise"], "pop-message-alert.mp3", -28)

# ----------------------------------------------------------------------------- K: evidence-based foundation (stacking slabs)
t0, t1 = C["found"] - 0.12, C["s09"]
slabs = ["Maturity score", "Radar profile", "Action plan"]
sl = "".join(f'<div class="slab sl{i}"><span>{a}</span></div>' for i, a in enumerate(slabs))
inner = ground(r, "kf", t0, t1) + f"""
<div class="kfhead"><div class="kfa">Evidence-based</div><div class="kfb">foundation</div></div>
<div class="kfstage"><div class="kfstack">{sl}</div><div class="kftop"><svg viewBox="0 0 24 24" width="40" height="40"><path d="M12 19V5M5 12l7-7 7 7" fill="none" stroke="#010F23" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg><span>HR transformation</span></div></div>"""
r.clip("kf", t0, t1, inner)
r.tl(f'tl.fromTo("#kf .kfa",{{opacity:0,y:16,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(6):.3f},ease:"power2.out"}},{t0 + F(1):.3f});',
     f'tl.fromTo("#kf .kfb",{{scale:2.6,opacity:0,filter:"blur(20px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:{F(16):.3f},ease:"expo.out"}},{C["found"] - F(2):.3f});')
for i, t in enumerate([C["for_"] - 0.1, C["for_"] + 0.28, C["entire"] + 0.05]):
    r.tl(f'tl.fromTo("#kf .sl{i}",{{y:-260,opacity:0,rotationX:-30}},{{y:0,opacity:1,rotationX:0,duration:{F(16):.3f},ease:"back.out(1.4)"}},{t:.3f});')
    r.sfx(t + F(5), "click-modern-box-check.wav", -24)
r.tl(f'tl.fromTo("#kf .kftop",{{scale:0,opacity:0,y:30}},{{scale:1,opacity:1,y:0,duration:{F(18):.3f},ease:"back.out(1.6)"}},{C["hrt"]:.3f});',
     f'tl.fromTo("#kf .kfstage",{{rotationX:24,rotationY:-14}},{{rotationX:14,rotationY:8,duration:{t1 - t0:.3f},ease:"sine.inOut"}},{t0:.3f});',
     f'tl.fromTo("#kf .kfstage",{{scale:.94}},{{scale:1.04,duration:{t1 - t0:.3f},ease:"none"}},{t0:.3f});')
momentum_out(r, "#kf .kfstage", t1)
r.sfx(C["found"] - 0.5, "whoosh-quick-swoosh-accent.wav", -24)
r.sfx(C["hrt"], "chime-positive-notification.wav", -26)

# ----------------------------------------------------------------------------- UI: your maturity score (CTA)
ui_shot(r, "U_score", C["ui_score"], C["take"], "Your maturity score",
        [(C["ui_score"], "04_score_tiles")],
        [(C["ui_score"], 1088, 260, 1150, 0, ""), (C["score9"] + 0.35, 610, 256, 600, 0.85, "power2.inOut"),
         (C["take"] - 0.05, 600, 256, 580, C["take"] - C["score9"] - 0.45, "none")],
        img="O4_results")
r.sfx(C["score9"] + 0.3, "pop-explainer-light-whoosh.wav", -24)

# ----------------------------------------------------------------------------- end card
end_card(r, PRES_END - 0.12, LOGO_HIT, TOTAL, "Take the Gattai OMA now", cta="Book a demo", riser_db=-28)

# ----------------------------------------------------------------------------- captions (spoken words, script spelling; no number on screen)
CAPG = [  # (seg, src start, text); each group ends where the next one starts (or at a hard stop)
    ("s01", 0.27, "How mature is"), ("s01", 1.68, "your HR function really?"), ("STOP", C["k1"]),
    ("s02", 11.48, "A powerful,"), ("s02", 12.28, "often free tool"), ("s02", 13.46, "that provides Gattai"),
    ("s02", 14.72, "immense value"), ("s02", 15.80, "immediately."),
    ("s03", 15.40, "It evaluates"), ("s03", 16.34, "your organisation"), ("s03", 17.02, "across critical dimensions"),
    ("s03", 19.58, "of HR maturity,"), ("s03", 21.12, "whether it&rsquo;s your"), ("s03", 22.46, "initial assessment"),
    ("s03", 23.38, "or a quarterly"), ("s03", 24.48, "reassessment."),
    ("s04", 26.62, "The AI deeply"), ("s04", 27.58, "analyses your"), ("s04", 28.80, "current practices"),
    ("s04", 29.70, "against the"), ("s04", 30.68, "industry standards."),
    ("s05", 35.98, "It doesn&rsquo;t just"), ("s05", 36.70, "give you a score,"), ("s05", 37.90, "it generates"),
    ("s05", 38.66, "a visual radar chart"), ("s05", 40.24, "and, most importantly,"),
    ("s06", 42.70, "an action plan."),
    ("s07", 44.17, "It tells you exactly"), ("s07", 45.10, "what is broken"), ("s07", 46.38, "and the precise steps"),
    ("s07", 47.92, "required to fix it,"),
    ("s08", 50.27, "laying on the evidence-based"), ("s08", 51.48, "foundation for your entire"),
    ("s08", 53.24, "HR transformation."),
    ("s09", 54.42, "Discover your"), ("s09", 55.06, "maturity score today,"), ("s09", 56.74, "take the Gattai"),
    ("s09", 57.62, "OMA now!"), ("STOP", PRES_END),
]
captions(r, chained([(T(g[0], g[1]) if g[0] != "STOP" else g[1], g[2] if len(g) > 2 else None) for g in CAPG]))

# ----------------------------------------------------------------------------- bespoke CSS (after the kit CSS, so it overrides)
r.css("""
/* ---- OMA additions ---- */
.strike{position:relative}
.strk{position:absolute;left:-2%;right:-2%;top:54%;height:9px;border-radius:5px;background:#00CCAC;transform-origin:0 50%;transform:scaleX(0);box-shadow:0 0 14px rgba(0,204,172,.6)}
.k1block{top:760px}
#k2 .k2lock{top:600px;height:640px;left:150px;right:150px}
.k2pre{font:600 52px/1 Inter;letter-spacing:-.01em;color:rgba(248,250,252,.8);margin-top:64px;opacity:0}
#k2 .k2jd{font-size:250px;margin-top:10px}
#k2 .k2gen{font:600 50px/1.2 Inter;letter-spacing:-.01em;margin-top:22px}
.ow{display:inline-block;opacity:0}
.orb{position:absolute;left:90px;top:470px;width:900px;height:900px;border-radius:50%;border:2px solid rgba(0,204,172,.30);opacity:0;
  box-shadow:0 0 40px rgba(0,204,172,.15),inset 0 0 40px rgba(0,204,172,.10)}
.orb.o2{border-style:dashed;border-color:rgba(0,204,172,.22)}
.orb.o3{border-color:rgba(248,250,252,.10)}
.chips{top:1330px;left:110px;right:110px;gap:18px}
.chips .chip{font-size:34px;padding:0 28px}
.kfhead{position:absolute;left:120px;right:120px;top:360px;text-align:center}
.kfa{font:500 52px/1.1 Inter;color:rgba(248,250,252,.75);opacity:0}
.kfb{font:900 124px/1.05 Inter;letter-spacing:-.04em;background:linear-gradient(180deg,#F8FAFC,#00CCAC);-webkit-background-clip:text;color:transparent;opacity:0}
.kfstage{position:absolute;left:150px;right:150px;top:700px;height:560px;perspective:1400px;transform-style:preserve-3d;transform-origin:50% 60%}
.kfstack{position:absolute;left:0;right:0;bottom:0;display:flex;flex-direction:column-reverse;gap:22px;align-items:center}
.slab{width:680px;height:104px;border-radius:24px;display:flex;align-items:center;justify-content:center;font:650 44px/1 Inter;letter-spacing:-.01em;
  background:linear-gradient(180deg,rgba(15,23,42,.92),rgba(10,34,54,.92));border:2px solid rgba(0,204,172,.55);
  box-shadow:0 24px 50px -16px rgba(0,0,0,.7),0 0 40px rgba(0,183,159,.18);opacity:0}
.slab.sl0{width:760px} .slab.sl2{width:600px;background:linear-gradient(90deg,#04988E,#00CCAC);color:#010F23;border-color:transparent}
.kftop{position:absolute;left:50%;top:0;margin-left:-230px;width:460px;height:92px;border-radius:46px;display:flex;align-items:center;justify-content:center;gap:12px;
  background:#F8FAFC;color:#010F23;font:700 40px/1 Inter;box-shadow:0 0 50px rgba(0,204,172,.45);opacity:0}
""")

if __name__ == "__main__":
    r.write(SLUG)
