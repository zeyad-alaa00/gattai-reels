"""04 · The Future of HR - HyperFrames composition + SFX cues.

Run:  python -m reel compose 04_future_of_hr      (or: python projects/04_future_of_hr/compose.py)
In:   work/04_future_of_hr/build/presenter.mp4, edl.json, words.json; screens/{web,future,jd}_states; brand/
Out:  work/04_future_of_hr/hf/ and work/04_future_of_hr/build/sfx.json

Cue times are SOURCE seconds of the camera file (IMG_0637) mapped to the cut with T() = edl.src(), so
re-trimming the voice never desyncs graphics. Captions are generated from words.json (2-4 word groups).
UI: gattai.ai (public, read-only) + the isolated local demo (fictional Northwind Group).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hf_kit import (AGENTS, EDL, F, INK, NAVY, SLATE, TEAL_L, Reel, blurin, captions, chain, drift,  # noqa: E402
                    end_card, from_words, ground, icon, load_words, momentum_out, orbit, presenter, punch, settle,
                    slam, stat_ring, ui_shot)

SLUG = "04_future_of_hr"
edl = EDL.load(SLUG)
T, seg_end = edl.src, edl.end
PRES_END = edl.data["total"]
MUSIC_OFFSET_END = 6.125          # timeline = music_src - 6.125 after the 2nd music splice (see the mix notes)
LOGO_HIT = round(96.135 - MUSIC_OFFSET_END, 3)   # the track's own final hit
TOTAL = round(LOGO_HIT + 3.55, 3)

r = Reel(total=TOTAL, card_x=110)
r.screens("web_states", "future_states", "jd_states")
# website stat tiles carry figures that are not in the script ("add no new numbers"): soften them
r.soften = {"W6_recruiter__00_headline": [(1372, 588, 1828, 690)],
            "W4_strategy__00_headline": [(1372, 590, 1828, 700), (1385, 776, 1540, 800, 0.8)],   # chip text stays faint, as delivered
            "W10_payroll__00_headline": [(1372, 608, 1828, 706)]}

# ============================================================================ presenter
presenter(r, PRES_END)
for src in [13.10, 14.74, 23.25, 27.40, 35.58, 46.95, 104.62, 110.76, 120.44, 124.70, 132.30]:   # back from cutaways
    settle(r, T(src))
for a, b in [(48.30, 49.21), (121.66, 122.90), (126.40, 127.22)]:   # "people work", "competitive advantage", "Transform it"
    punch(r, T(a), T(b) + 0.02)

# ============================================================================ K1 hook: weeks of admin -> one press
t0, t1 = T(6.62), seg_end("s01")
inner = ground(r, "k1", t0, t1, "HR") + """
<div class="k1block">
  <div class="k1l"><span class="w w1">Weeks</span> <span class="w w2 dim">of HR admin,</span></div>
  <div class="k1l"><span class="w w3">paperwork</span></div>
  <div class="k1l"><span class="w w4">&amp; decisions</span></div>
</div>
<div class="btnwrap"><div class="pbtn"><i class="pring"></i>""" + icon("power", 120, 2.4, NAVY) + """</div>
<div class="ptxt"><span class="pw">One</span> <span class="pw">press.</span></div></div>"""
r.clip("k1", t0, t1, inner)
for cls, src in [("w1", 6.66), ("w2", 7.18), ("w3", 7.84), ("w4", 8.86)]:
    blurin(r, f"#k1 .{cls}", T(src) - F(2), 7, 22, 14)
    r.sfx(T(src) - F(2), "whoosh-fast-small-sweep.wav", -28)
r.tl(f'tl.fromTo("#k1 .k1block",{{scale:1}},{{scale:1.06,duration:{T(9.84) - t0 - 0.02:.3f},ease:"none"}},{t0:.3f});')
tc = T(9.86)   # condense: everything collapses to the centre and becomes the button
r.tl(f'tl.to("#k1 .k1block",{{scale:0.12,opacity:0,filter:"blur(14px)",duration:{F(10):.3f},ease:"power3.in"}},{tc:.3f});',
     f'tl.fromTo("#k1 .pbtn",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{F(20):.3f},ease:"back.out(1.6)"}},{tc + F(12):.3f});')
r.sfx(tc, "transition-technology-slide.wav", -26)
tp = T(11.50)   # "single press"
r.tl(f'tl.to("#k1 .pbtn",{{scale:0.86,duration:{F(3):.3f},ease:"power2.out"}},{tp - F(3):.3f});',
     f'tl.to("#k1 .pbtn",{{scale:1,duration:{F(10):.3f},ease:"back.out(2)"}},{tp:.3f});',
     f'tl.fromTo("#k1 .pring",{{scale:1,opacity:.9}},{{scale:2.4,opacity:0,duration:{F(24):.3f},ease:"power2.out"}},{tp:.3f});',
     f'tl.fromTo("#k1 .btnwrap",{{"--g":0}},{{"--g":1,duration:{F(8):.3f}}},{tp:.3f});')
blurin(r, "#k1 .pw", T(11.80), 7, 16, 10, 4)
r.tl(f'tl.to("#k1 .btnwrap",{{scale:1.08,duration:{t1 - tp:.3f},ease:"none"}},{tp:.3f});')
r.sfx(tp, "click-modern-box-check.wav", -16)
r.sfx(tp + 0.02, "impact-cinematic-whoosh-deep.mp3", -24, 1.2, 0.45)

# ============================================================================ logo sting "Welcome to Gattai"
t0, t1 = T(13.64), seg_end("s02")
inner = ground(r, "lg", t0, t1) + '<div class="lgbeam"></div><img class="lglogo" src="assets/logo.png">'
r.clip("lg", t0, t1, inner)
r.tl(f'tl.fromTo("#lg .lglogo",{{scale:1.5,opacity:0,filter:"blur(16px) brightness(.5)"}},{{scale:1,opacity:1,filter:"blur(0px) brightness(1)",duration:{F(10):.3f},ease:"expo.out"}},{t0:.3f});',
     f'tl.fromTo("#lg .lgbeam",{{opacity:0,scaleY:.4}},{{opacity:.6,scaleY:1,duration:{F(10):.3f},ease:"power2.out"}},{t0:.3f});',
     f'tl.to("#lg .lglogo",{{scale:1.04,duration:{t1 - t0 - F(10):.3f},ease:"none"}},{t0 + F(10):.3f});')
r.sfx(t0, "whoosh-quick-swoosh-accent.wav", -22)

# ============================================================================ MG disconnected tools
t0, t1 = T(16.98), T(23.25)
TILES = [("hire", "Hiring", "recruiter", 300, 560, -70, -40, 18.86), ("perf", "Performance", "performance", 700, 760, 40, 10, 20.72),
         ("pay", "Payroll", "payroll", 360, 1000, -60, 70, 22.46)]
FAINT = [(760, 470), (210, 800), (800, 1080)]
tiles = "".join(f'<div class="tile t_{k}" style="left:{x - 150}px;top:{y - 80}px">{icon(ic, 46, 2.2, SLATE)}<span>{lab}</span>'
                f'<i class="tglow"></i></div>' for k, lab, ic, x, y, *_ in TILES)
tiles += "".join(f'<div class="tile faint f{i}" style="left:{x - 110}px;top:{y - 60}px"></div>' for i, (x, y) in enumerate(FAINT))
links = "".join(f'<line class="lk lk{i}" x1="{a[3]}" y1="{a[4]}" x2="{b[3]}" y2="{b[4]}"/>'
                for i, (a, b) in enumerate([(TILES[0], TILES[1]), (TILES[1], TILES[2]), (TILES[2], TILES[0])]))
inner = ground(r, "dt", t0, t1, "") + f'<div class="dthead"><span class="dw">Disconnected</span> <span class="dw">HR tools</span></div>' \
    f'<svg class="dtsvg" width="1080" height="1920">{links}</svg><div class="dtstage">{tiles}</div>'
r.clip("dt", t0, t1, inner)
blurin(r, "#dt .dw", t0 + F(2), 7, 18, 12, 4)
r.tl(f'tl.fromTo("#dt .lk",{{opacity:.7}},{{opacity:0,duration:{F(30):.3f},stagger:{F(6):.3f}}},{t0 + 0.6:.3f});')
for i, (k, lab, ic, x, y, dx, dy, wsrc) in enumerate(TILES):
    r.tl(f'tl.fromTo("#dt .t_{k}",{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:{F(16):.3f},ease:"back.out(1.5)"}},{t0 + F(4 + 3 * i):.3f});',
         f'tl.to("#dt .t_{k}",{{x:{dx},y:{dy},rotation:{dx / 40:.1f},duration:{t1 - t0:.3f},ease:"sine.inOut"}},{t0:.3f});')
    tw = T(wsrc) - F(2)
    r.tl(f'tl.to("#dt .t_{k}",{{borderColor:"{TEAL_L}",color:"{INK}",duration:{F(4):.3f}}},{tw:.3f});',
         f'tl.fromTo("#dt .t_{k} .tglow",{{opacity:0}},{{opacity:1,duration:{F(6):.3f}}},{tw:.3f});',
         f'tl.fromTo("#dt .t_{k}",{{scale:1}},{{scale:1.12,duration:{F(4):.3f},ease:"power2.out"}},{tw:.3f});',
         f'tl.to("#dt .t_{k}",{{scale:1,duration:{F(10):.3f},ease:"power2.out"}},{tw + F(4):.3f});')
    if i:
        r.tl(f'tl.to("#dt .t_{TILES[i - 1][0]}",{{borderColor:"rgba(148,163,184,.35)",duration:{F(6):.3f}}},{tw:.3f});',
             f'tl.to("#dt .t_{TILES[i - 1][0]} .tglow",{{opacity:0,duration:{F(6):.3f}}},{tw:.3f});')
    r.sfx(tw, "pop-explainer-light-whoosh.wav", -25)
r.tl(f'tl.fromTo("#dt .faint",{{opacity:0}},{{opacity:1,duration:.4,stagger:.1}},{t0 + .2:.3f});',
     f'tl.to("#dt .faint",{{y:-40,x:30,duration:{t1 - t0:.3f},ease:"sine.inOut"}},{t0:.3f});')
drift(r, "#dt .dtstage", t0, t1, 1.06)
momentum_out(r, "#dt .dtstage", t1)

# ============================================================================ website hero on the music drop: "Gattai changes everything."
t0, t1 = T(25.90), T(27.40)
ui_shot(r, "w_hero", t0, t1, "gattai.ai", [(t0, "W1_hero__05_hero")],
        [(t0, 960, 380, 1500, 0, ""), (t1, 960, 345, 1120, t1 - t0, "gPush")])
# K "not just an HR platform / not an AI agency selling you prompts"
t0, t1 = T(29.50), seg_end("s05")
inner = ground(r, "kn", t0, t1, "") + """
<div class="knblock">
 <div class="knl l1"><span class="kw">Not</span> <span class="kw">just</span> <span class="kw">an</span> <span class="kw">HR</span> <span class="kw">platform.</span><i class="strike"></i></div>
 <div class="knl l2"><span class="kv">Not</span> <span class="kv">an</span> <span class="kv">AI</span> <span class="kv">agency</span><br><span class="kv">selling</span> <span class="kv">you</span> <span class="kv">prompts.</span><i class="strike s2"></i></div>
</div>"""
r.clip("kn", t0, t1, inner)
r.tl(f'tl.fromTo("#kn .kw",{{opacity:0}},{{opacity:.55,duration:{F(4):.3f}}},{t0:.3f});',
     f'tl.fromTo("#kn .l1 .strike",{{scaleX:0}},{{scaleX:1,duration:{F(8):.3f},ease:"power3.out"}},{t0 + F(3):.3f});')
for i, src in enumerate([29.94, 30.14, 30.34, 30.66, 31.18, 31.66, 31.84]):
    blurin(r, f"#kn .kv:nth-of-type({i + 1})", T(src) - F(2), 6, 16, 12)
r.tl(f'tl.fromTo("#kn .l2 .strike",{{scaleX:0}},{{scaleX:1,duration:{F(8):.3f},ease:"power3.out"}},{T(31.92) - F(4):.3f});')
drift(r, "#kn .knblock", t0, t1, 1.05)
r.sfx(T(29.54), "whoosh-fast-small-sweep.wav", -26)
r.sfx(T(31.90), "toggle-quick-switch-click.wav", -24)
momentum_out(r, "#kn .knblock", t1)
# Product dashboard: "Gattai is the infrastructure workplace"
t0, t1 = seg_end("s05"), seg_end("s06")
ui_shot(r, "p_home", t0, t1, "Gattai platform", [(t0, "D_home__00_full"), (t0 + 1.55, "D_home__01_metric_job0")],
        [(t0, 1000, 420, 1580, 0, ""), (t0 + 1.5, 760, 260, 1000, 1.5, "power2.inOut"), (t1, 560, 230, 760, 1.6, "gPush")],
        cursor=[(t0, 900, 700, 0), (t0 + 1.5, 520, 290, 1.1)])

# ============================================================================ K AI x Human expertise
t0, t1 = T(38.50), T(41.40)
inner = ground(r, "kx", t0, t1, "") + """
<div class="kxwrap"><div class="kxp a">Artificial intelligence</div><div class="kxplus">+</div><div class="kxp b">Human expertise</div></div>"""
r.clip("kx", t0, t1, inner)
r.tl(f'tl.fromTo("#kx .kxp.a",{{x:-560,opacity:0,filter:"blur(10px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:{F(17):.3f},ease:"expo.out"}},{T(38.62):.3f});',
     f'tl.fromTo("#kx .kxp.b",{{x:560,opacity:0,filter:"blur(10px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:{F(17):.3f},ease:"expo.out"}},{T(40.10) - F(2):.3f});',
     f'tl.fromTo("#kx .kxplus",{{scale:0,opacity:0,rotation:-90}},{{scale:1,opacity:1,rotation:0,duration:{F(14):.3f},ease:"back.out(1.8)"}},{T(39.70):.3f});',
     f'tl.to("#kx .kxwrap",{{gap:4,duration:{F(10):.3f},ease:"power3.inOut"}},{T(40.85):.3f});',
     f'tl.to("#kx .kxp",{{boxShadow:"0 0 60px rgba(0,204,172,.55)",duration:{F(10):.3f}}},{T(40.85):.3f});')
drift(r, "#kx .kxwrap", t0, t1, 1.05)
r.sfx(T(38.62), "whoosh-quick-swoosh-accent.wav", -26)
r.sfx(T(40.08), "whoosh-quick-swoosh-accent.wav", -26)
r.sfx(T(40.85), "pop-message-alert.mp3", -27)
momentum_out(r, "#kx .kxwrap", t1)

# ============================================================================ MG 80 % ring
stat_ring(r, "rg", T(41.40), T(46.95), 80, "%", "Automation", "of enterprise HR processes", t_land=T(42.40) + 0.25)

# ============================================================================ MG 8 agents orbit -> unified system
orbit(r, "ag", T(56.40), T(63.20), t_num=T(57.92) - F(3), t_text=T(58.44), t_nodes=T(58.00), t_link=T(61.56),
      focus=(3, T(62.95)))   # highlight the recruiter node on "avatar recruiter" just before the cut

# ============================================================================ website module sections
t0, t1 = T(63.20), T(66.40)
ui_shot(r, "w_rec", t0, t1, "Avatar Recruiter", [(t0, "W6_recruiter__00_headline")],
        [(t0, 1600, 560, 780, 0, ""), (t1, 1600, 520, 560, t1 - t0, "gPush")])
t0, t1 = T(66.40), seg_end("s14")
ui_shot(r, "w_strat", t0, t1, "HR Strategy Generator", [(t0, "W4_strategy__00_headline")],
        [(t0, 1600, 520, 760, 0, ""), (t0 + 0.9, 1600, 520, 700, 0.9, "none"), (t1, 1490, 790, 430, t1 - t0 - 0.9, "power2.inOut")],
        extra='<div class="chips"><span class="chip c0">Balanced Scorecard</span></div>')
r.tl(f'tl.fromTo("#w_strat .c0",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:.5,ease:"back.out(1.6)"}},{t0 + 0.9:.3f});')
r.sfx(t0 + 0.9, "pop-explainer-light-whoosh.wav", -24)
t0, t1 = seg_end("s14"), seg_end("s15")
ui_shot(r, "p_jd", t0, t1, "Job description generation", [(t0, "G_draft__03_doc_top")],
        [(t0, 700, 300, 900, 0, ""), (t1, 640, 300, 640, t1 - t0, "gPush")])
t0, t1 = seg_end("s15"), seg_end("s16")
ui_shot(r, "w_pay", t0, t1, "Payroll Automation", [(t0, "W10_payroll__00_headline")],
        [(t0, 1600, 470, 760, 0, ""), (t0 + 1.6, 1600, 470, 660, 1.6, "power1.inOut"), (t1, 1560, 760, 480, t1 - t0 - 1.6, "power2.inOut")])

# ============================================================================ K Modular by Design
t0, t1 = seg_end("s16"), seg_end("s17")
grid = "".join(f'<div class="mt mt{i}">{icon(ic, 40, 2.2)}</div>' for i, (_, ic) in enumerate(AGENTS))
inner = ground(r, "md", t0, t1, "") + f"""<div class="mdglow"></div>
<div class="mdlock"><div class="mdm">Modular</div><div class="mdb">by Design</div></div><div class="mdgrid">{grid}</div>"""
r.clip("md", t0, t1, inner)
tm = T(80.30)
slam(r, "#md .mdm", tm)
blurin(r, "#md .mdb", T(80.64), 7, 18, 12)
r.tl(f'tl.fromTo("#md .mdglow",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:{F(20):.3f},ease:"power2.out"}},{tm:.3f});')
for i in range(8):
    sx, sy = (-1) ** i * (300 + 40 * i), (-1) ** (i // 2) * 260
    r.tl(f'tl.fromTo("#md .mt{i}",{{x:{sx},y:{sy},rotation:{(-1) ** i * 25},opacity:0}},{{x:0,y:0,rotation:0,opacity:1,duration:{F(16):.3f},ease:"expo.out"}},{t0 + F(2) + i * F(3):.3f});')
r.tl(f'tl.fromTo("#md .mt",{{borderColor:"rgba(0,204,172,.3)"}},{{borderColor:"{TEAL_L}",duration:{F(6):.3f},stagger:{F(2):.3f}}},{T(81.02):.3f});')
r.sfx(t0, "transition-technology-slide.wav", -27)
r.sfx(tm - F(2), "impact-cinematic-whoosh-deep.mp3", -22, 1.2, 0.5)
r.sfx(T(81.02), "click-modern-box-check.wav", -26)
r.tl(f'tl.to("#md .mdlock,#md .mdgrid",{{scale:1.05,duration:{t1 - tm - F(23):.3f},ease:"none"}},{tm + F(18):.3f});')
momentum_out(r, "#md .mdlock,#md .mdgrid", t1)
# website hub: "These agents trigger each other seamlessly."
t0, t1 = seg_end("s17"), seg_end("s18")
ui_shot(r, "w_core", t0, t1, "One connected system",
        [(t0, "W2_modules__02_core0"), (t0 + 0.9, "W2_modules__03_core1"), (t0 + 1.7, "W2_modules__04_core2")],
        [(t0, 960, 420, 1500, 0, ""), (t1, 960, 470, 920, t1 - t0, "gPush")])

# ============================================================================ trigger chains
# real notification first ("Job description approved"), then the chain
t0 = seg_end("s18")
t_n = t0 + 1.25
ui_shot(r, "p_notif", t0, t_n, "Notifications", [(t0, "D_home__12_notif_item3")],
        [(t0, 1560, 560, 700, 0, ""), (t_n, 1600, 660, 520, t_n - t0, "gPush")])
chain(r, "ch1", t_n, T(104.62), "Agents trigger each other",
      [("JD approved", "jd", T(100.92)), ("Recruiter alerted", "bell", T(103.30))])
chain(r, "ch2", T(105.85), seg_end("s21"), "Automatic",
      [("Resignation", "door", T(104.90)), ("Final settlement", "coins", T(107.56)), ("New vacancy", "vacancy", T(109.04))])

# ============================================================================ MG ecosystem: tools fuse into Gattai
t0, t1 = T(112.62), seg_end("s22")
pieces = "".join(f'<div class="eco e{i}">{icon(ic, 40, 2.2)}</div>' for i, (_, ic) in enumerate(AGENTS))
inner = ground(r, "eco", t0, t1, "") + f"""<div class="ecoglow"></div><div class="ecostage">{pieces}
<img class="ecologo" src="assets/logo.png"></div><div class="ecocap"><span class="ec1">One</span> <span class="ec1">intelligent</span> <span class="ec1">ecosystem</span></div>"""
r.clip("eco", t0, t1, inner)
tf = T(114.26)  # "into one"
for i in range(8):
    ang = i * math.pi / 4 + 0.3
    sx, sy = 360 * math.cos(ang), 420 * math.sin(ang)
    r.tl(f'tl.fromTo("#eco .e{i}",{{x:{sx:.0f},y:{sy:.0f},rotation:{(-1) ** i * 30},opacity:0}},{{opacity:1,duration:{F(8):.3f}}},{t0 + i * F(2):.3f});',
         f'tl.to("#eco .e{i}",{{x:{sx * 0.8:.0f},y:{sy * 0.8:.0f},rotation:{(-1) ** i * 12},duration:{tf - t0:.3f},ease:"sine.inOut"}},{t0:.3f});',
         f'tl.to("#eco .e{i}",{{x:0,y:0,rotation:0,scale:.4,opacity:0,duration:{F(14):.3f},ease:"power3.in"}},{tf + i * F(1):.3f});')
r.tl(f'tl.fromTo("#eco .ecologo",{{scale:.4,opacity:0,filter:"blur(12px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:{F(16):.3f},ease:"expo.out"}},{tf + F(14):.3f});',
     f'tl.fromTo("#eco .ecoglow",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:{F(18):.3f},ease:"power2.out"}},{tf + F(12):.3f});')
blurin(r, "#eco .ec1", T(114.88), 7, 16, 10, 4)
r.sfx(tf, "transition-technology-slide.wav", -25)
r.sfx(tf + F(14), "impact-cinematic-whoosh-deep.mp3", -23, 1.2, 0.5)
r.tl(f'tl.to("#eco .ecostage",{{scale:1.05,duration:{t1 - tf - F(5):.3f},ease:"none"}},{tf:.3f});')
momentum_out(r, "#eco .ecostage", t1)

# ============================================================================ K By 2027 / The Future of Work
t0, t1 = seg_end("s22"), seg_end("s23")
inner = ground(r, "fy", t0, t1, "2027") + """<div class="fyglow"></div><div class="fylock"><div class="fyby">By</div>
<div class="fyn">2027</div><div class="fyf"><span class="fw">The</span> <span class="fw">Future</span> <span class="fw">of</span> <span class="fw hl"><i class="hlbox"></i><b>Work</b></span></div></div>"""
r.clip("fy", t0, t1, inner)
blurin(r, "#fy .fyby", T(117.0), 6, 14, 10)
slam(r, "#fy .fyn", T(117.30))
r.tl(f'tl.fromTo("#fy .fyglow",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:{F(20):.3f},ease:"power2.out"}},{T(117.30):.3f});')
blurin(r, "#fy .fw", T(118.30), 7, 18, 12, 4)
tw = T(118.30) + F(14)
r.tl(f'tl.fromTo("#fy .hlbox",{{scaleX:0}},{{scaleX:1,duration:{F(6):.3f},ease:"power3.out"}},{tw:.3f});',
     f'tl.to("#fy .hl b",{{color:"{NAVY}",duration:{F(3):.3f}}},{tw + F(2):.3f});',
     f'tl.to("#fy .fylock",{{scale:1.06,duration:{t1 - T(117.3) - F(23):.3f},ease:"none"}},{T(117.3) + F(18):.3f});')
r.sfx(T(117.30) - F(2), "impact-cinematic-whoosh-deep.mp3", -22, 1.2, 0.5)
r.sfx(tw, "click-modern-box-check.wav", -25)
momentum_out(r, "#fy .fylock", t1)

# ============================================================================ CTA: website footer + One Press slam
t0, t1 = T(127.22), T(129.40)
ui_shot(r, "w_cta", t0, t1, "gattai.ai", [(t0, "W_cta__05_footer_tagline")],
        [(t0, 960, 420, 1150, 0, ""), (t1, 960, 320, 760, t1 - t0, "gPush")])
t0, t1 = T(129.40), seg_end("s25")
inner = ground(r, "op", t0, t1, "") + f"""<div class="opglow"></div><div class="oplock">
<div class="opbtn"><i class="pring"></i>{icon("power", 92, 2.4, NAVY)}</div>
<div class="op1">One Press.</div><div class="op2"><span class="hl"><i class="hlbox"></i><b>Complete HR.</b></span></div></div>"""
r.clip("op", t0, t1, inner)
r.tl(f'tl.fromTo("#op .opbtn",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{F(16):.3f},ease:"back.out(1.7)"}},{t0:.3f});')
slam(r, "#op .op1", T(130.10))
r.tl(f'tl.fromTo("#op .pring",{{scale:1,opacity:.9}},{{scale:2.4,opacity:0,duration:{F(24):.3f},ease:"power2.out"}},{T(130.10):.3f});')
slam(r, "#op .op2", T(130.62), 2.4, 16)
r.tl(f'tl.fromTo("#op .hlbox",{{scaleX:0}},{{scaleX:1,duration:{F(6):.3f},ease:"power3.out"}},{T(130.62) + F(8):.3f});',
     f'tl.to("#op .hl b",{{color:"{NAVY}",duration:{F(3):.3f}}},{T(130.62) + F(10):.3f});',
     f'tl.fromTo("#op .opglow",{{opacity:0}},{{opacity:1,duration:{F(14):.3f}}},{T(130.10):.3f});',
     f'tl.to("#op .oplock",{{scale:1.05,duration:{t1 - T(130.1) - F(21):.3f},ease:"none"}},{T(130.1) + F(16):.3f});')
r.sfx(T(130.10), "click-modern-box-check.wav", -18)
r.sfx(T(130.10) - F(2), "impact-cinematic-whoosh-deep.mp3", -23, 1.0, 0.5)
r.sfx(T(130.62) - F(2), "whoosh-quick-swoosh-accent.wav", -24)
momentum_out(r, "#op .oplock", t1)

# ============================================================================ end card
end_card(r, PRES_END - 0.02, LOGO_HIT, TOTAL, "Discover Gattai today", cta="Book a demo", riser_db=-27, thump_db=-14)

# ============================================================================ captions (spoken words, 2-4 word groups, auto from words.json)
NO_CAP = [(T(6.62), T(9.80)), (T(29.5), seg_end("s05")), (T(129.40), seg_end("s25"))]   # cards show the same words
CAPS = from_words(edl, load_words(SLUG), no_cap=NO_CAP, fix={"%": None, "OnePress": "One Press"},
                  break_before={"s01": ["condensing"], "s25": ["and", "One"]})
captions(r, CAPS)

# ============================================================================ bespoke CSS (after the kit CSS)
r.css("""
.w,.pw,.kv,.dw,.ah,.ah2,.ec1,.fw,.ew{display:inline-block;opacity:0}
.hl{position:relative;padding:0 .1em;display:inline-block}
/* K1 hook */
.k1block{position:absolute;left:120px;right:120px;top:640px;text-align:center;transform-origin:50% 40%}
.k1l{font:800 104px/1.1 Inter;letter-spacing:-.03em;white-space:nowrap}
.k1l .dim{font-weight:600;color:rgba(248,250,252,.72)}
.btnwrap{position:absolute;left:0;right:0;top:600px;display:flex;flex-direction:column;align-items:center;transform-origin:50% 30%}
.pbtn{position:relative;width:260px;height:260px;border-radius:50%;display:grid;place-items:center;opacity:0;
  background:radial-gradient(circle at 50% 35%,#00CCAC,#04988E 70%);
  box-shadow:0 0 0 10px rgba(0,204,172,.16),0 0 120px rgba(0,204,172,.55),inset 0 -12px 30px rgba(1,15,35,.35)}
.pring{position:absolute;inset:-6px;border-radius:50%;border:4px solid #00CCAC;opacity:0}
.ptxt{margin-top:70px;font:800 92px/1 Inter;letter-spacing:-.03em}
.ptxt .pw:last-child{color:#00CCAC}
/* logo sting */
.lglogo{position:absolute;left:190px;top:820px;width:700px}
.lgbeam{position:absolute;left:410px;top:300px;width:260px;height:1200px;transform-origin:50% 100%;
  background:linear-gradient(180deg,rgba(0,204,172,0),rgba(0,204,172,.35) 55%,rgba(0,204,172,0));filter:blur(30px);opacity:0}
/* disconnected tools */
.dthead{position:absolute;left:120px;right:120px;top:300px;text-align:center;font:700 64px/1.1 Inter;letter-spacing:-.02em}
.dthead .dw:last-child{color:#94A3B8}
.dtsvg{position:absolute;left:0;top:0}
.lk{stroke:#94A3B8;stroke-width:3;stroke-dasharray:10 14;opacity:0}
.dtstage{position:absolute;inset:0;transform-origin:50% 42%}
.tile{position:absolute;width:300px;height:160px;border-radius:28px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:14px;
  background:rgba(15,23,42,.78);border:2px solid rgba(148,163,184,.35);color:#94A3B8;font:650 40px/1 Inter;letter-spacing:-.01em;opacity:0;
  box-shadow:0 40px 80px -30px rgba(0,0,0,.7)}
.tile .tglow{position:absolute;inset:-2px;border-radius:28px;box-shadow:0 0 60px rgba(0,204,172,.5);opacity:0}
.tile.faint{width:220px;height:120px;background:rgba(15,23,42,.45);border:2px dashed rgba(148,163,184,.25)}
/* K not */
.knblock{position:absolute;left:120px;right:120px;top:600px;text-align:center;transform-origin:50% 45%}
.knl{position:relative;display:inline-block;letter-spacing:-.03em;text-align:center}
.knl.l1{font:600 64px/1.15 Inter;color:rgba(248,250,252,.8);margin-bottom:60px}
.knl.l2{font:800 92px/1.08 Inter}
.kw{display:inline-block;opacity:0}
.strike{position:absolute;left:-10px;right:-10px;top:52%;height:8px;border-radius:4px;background:#00CCAC;transform:scaleX(0);transform-origin:0 50%;box-shadow:0 0 18px rgba(0,204,172,.6)}
.strike.s2{top:76%}
/* K AI + human */
.kxwrap{position:absolute;left:120px;right:120px;top:560px;display:flex;flex-direction:column;align-items:center;gap:40px;transform-origin:50% 45%}
.kxp{height:150px;padding:0 54px;border-radius:75px;display:flex;align-items:center;font:750 62px/1 Inter;letter-spacing:-.02em;white-space:nowrap;opacity:0}
.kxp.a{background:linear-gradient(90deg,#04988E,#00CCAC);color:#010F23}
.kxp.b{border:3px solid rgba(248,250,252,.7);background:rgba(15,23,42,.6)}
.kxplus{width:96px;height:96px;border-radius:50%;display:grid;place-items:center;font:800 70px/1 Inter;color:#00CCAC;border:3px solid #00CCAC;opacity:0;
  box-shadow:0 0 40px rgba(0,204,172,.5)}
/* modular */
.mdglow{position:absolute;left:90px;top:400px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(0,204,172,.26),rgba(0,204,172,0) 62%);opacity:0}
.mdlock{position:absolute;left:120px;right:120px;top:470px;text-align:center;transform-origin:50% 50%}
.mdm{font:900 168px/1 Inter;letter-spacing:-.05em;background:linear-gradient(180deg,#04988E,#00CCAC);-webkit-background-clip:text;color:transparent;opacity:0}
.mdb{font:600 92px/1 Inter;letter-spacing:-.03em;margin-top:14px;opacity:0}
.mdgrid{position:absolute;left:192px;top:900px;width:696px;display:grid;grid-template-columns:repeat(4,150px);gap:32px;transform-origin:50% 0}
.mt{width:150px;height:150px;border-radius:30px;display:grid;place-items:center;background:rgba(15,23,42,.85);border:3px solid rgba(0,204,172,.3);opacity:0}
/* ecosystem */
.ecoglow{position:absolute;left:90px;top:330px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(0,204,172,.28),rgba(0,204,172,0) 62%);opacity:0}
.ecostage{position:absolute;inset:0;transform-origin:540px 780px}
.eco{position:absolute;left:470px;top:710px;width:140px;height:140px;border-radius:30px;display:grid;place-items:center;
  background:rgba(15,23,42,.88);border:3px solid rgba(0,204,172,.6);opacity:0}
.ecologo{position:absolute;left:215px;top:730px;width:650px;opacity:0}
.ecocap{position:absolute;left:120px;right:120px;top:1060px;text-align:center;font:700 60px/1.1 Inter;letter-spacing:-.02em}
.ecocap .ec1:last-child{color:#00CCAC}
/* 2027 */
.fyglow{position:absolute;left:90px;top:380px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(0,204,172,.26),rgba(0,204,172,0) 62%);opacity:0}
.fylock{position:absolute;left:120px;right:120px;top:470px;text-align:center;transform-origin:50% 50%}
.fyby{font:600 80px/1 Inter;color:rgba(248,250,252,.8);opacity:0}
.fyn{font:900 250px/1 Inter;letter-spacing:-.05em;background:linear-gradient(180deg,#04988E,#00CCAC);-webkit-background-clip:text;color:transparent;opacity:0;margin-top:10px}
.fyf{font:800 84px/1.1 Inter;letter-spacing:-.03em;margin-top:40px;white-space:nowrap}
/* one press */
.opglow{position:absolute;left:90px;top:330px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(0,204,172,.26),rgba(0,204,172,0) 62%);opacity:0}
.oplock{position:absolute;left:120px;right:120px;top:430px;display:flex;flex-direction:column;align-items:center;transform-origin:50% 40%}
.opbtn{position:relative;width:200px;height:200px;border-radius:50%;display:grid;place-items:center;opacity:0;
  background:radial-gradient(circle at 50% 35%,#00CCAC,#04988E 70%);box-shadow:0 0 0 10px rgba(0,204,172,.16),0 0 100px rgba(0,204,172,.5)}
.op1{font:900 130px/1 Inter;letter-spacing:-.04em;margin-top:70px;opacity:0}
.op2{font:800 104px/1 Inter;letter-spacing:-.03em;margin-top:26px;opacity:0;white-space:nowrap}
""")

if __name__ == "__main__":
    r.write(SLUG)
