"""Whole-scene recipes: presenter layer, title lockup, pill stack, glass stat card, stat ring, agent orbit,
trigger chain, end card. Each takes the Reel first and absolute times on the final cut."""
from __future__ import annotations

import math

from .brand import F, INK, NAVY, TEAL_L
from .icons import AGENTS, icon
from .motion import blurin, drift, ground, momentum_out


# --------------------------------------------------------------------------------------------- presenter
def presenter(r, end: float) -> None:
    """Presenter video layer (z 1) from 0 to `end`. The <video> is the timed element; its wrapper
    #presWrap is NOT timed (never nest a video in a timed wrapper) and carries the punch-ins."""
    r.uses_presenter = True
    r.raw(f'<div id="presWrap" style="position:absolute;inset:0;z-index:1">'
          f'<video id="pres" class="clip" data-start="0" data-duration="{end:.3f}" src="assets/presenter.mp4" '
          f'muted playsinline></video></div>')


def settle(r, t: float, dur: float = 0.7, frm: float = 1.06) -> None:
    """Back from a cutaway: presenter starts 6 % in and settles to 1.0 (momentum-matched hard cut)."""
    r.tl(f'tl.fromTo("#presWrap",{{scale:{frm}}},{{scale:1.0,duration:{dur:.3f},ease:"expo.out"}},{t:.3f});')


def punch(r, t_in: float, t_out: float | None = None, scale: float = 1.08) -> None:
    """Hard 108 % punch-in on an emphasis word (hides jump cuts); back to 1.0 at t_out if given."""
    r.tl(f'tl.set("#presWrap",{{scale:{scale}}},{t_in:.3f});')
    if t_out is not None:
        r.tl(f'tl.set("#presWrap",{{scale:1.0}},{t_out:.3f});')


def creep(r, t0: float, t1: float, to: float = 1.035) -> None:
    """Slow linear push on the presenter (e.g. under the hook)."""
    r.tl(f'tl.fromTo("#presWrap",{{scale:1.0}},{{scale:{to},duration:{t1 - t0:.3f},ease:"none"}},{t0:.3f});')


# --------------------------------------------------------------------------------------------- title lockup
def title_lockup(r, sid, t0, t1, big, small, t_slam, t_sub, ghost="", hit_db=-22):
    """Recipe 3 title: gradient `big` word slams in (3.2x -> 1, blur 24 -> 0) at t_slam, `small` line blurs in at
    t_sub, glow swells, corner brackets pop, slow push, momentum exit. Cinematic hit peaks on the slam."""
    inner = ground(r, sid, t0, t1, ghost) + f"""
<div class="k2glow"></div>
<div class="k2lock"><div class="k2jd">{big}</div><div class="k2gen">{small}</div>
 <i class="br tl"></i><i class="br tr"></i><i class="br bl"></i><i class="br brr"></i></div>"""
    r.clip(sid, t0, t1, inner)
    S = f"#{sid}"
    r.tl(f'tl.fromTo("{S} .k2jd",{{scale:3.2,opacity:0,filter:"blur(24px)"}},{{scale:1,opacity:1,duration:{F(18):.3f},ease:"expo.out"}},{t_slam:.3f});',
         f'tl.to("{S} .k2jd",{{filter:"blur(0px)",duration:{F(8):.3f},ease:"power2.out"}},{t_slam:.3f});',
         f'tl.fromTo("{S} .k2gen",{{opacity:0,y:18,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(7):.3f},ease:"power2.out"}},{t_sub:.3f});',
         f'tl.fromTo("{S} .k2glow",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:{F(20):.3f},ease:"power2.out"}},{t_slam:.3f});',
         f'tl.fromTo("{S} .br",{{scale:.7,opacity:0}},{{scale:1,opacity:1,duration:{F(10):.3f},ease:"power2.out"}},{t_slam + 0.14:.3f});',
         f'tl.to("{S} .k2lock",{{scale:1.05,duration:{t1 - F(5) - (t_slam + 0.29):.3f},ease:"none"}},{t_slam + 0.29:.3f});')
    momentum_out(r, f"{S} .k2lock", t1)
    r.sfx(t_slam - 0.58, "impact-cinematic-whoosh-deep.mp3", hit_db, 1.4)   # the file peaks 0.58 s in


# --------------------------------------------------------------------------------------------- pills
def pills_scene(r, sid, t0, t1, head, pills, times, t_head=None, t_focus=None, ghost="", pop_db=-26):
    """Recipe 7 pill stack: heading, then pills fly in from alternating sides (expo.out, 17 f) at `times`.
    At t_focus the first pill scales up and the others dim (use it on "the first one is ...")."""
    ph = "".join(f'<div class="pill p{i} {"solid" if i % 2 == 0 else "outline"}"><span class="idx">0{i + 1}</span>{p}</div>'
                 for i, p in enumerate(pills))
    inner = ground(r, sid, t0, t1, ghost) + f'<div class="mghead">{head}</div><div class="pills">{ph}</div>'
    r.clip(sid, t0, t1, inner)
    S = f"#{sid}"
    t_head = t0 + 0.05 if t_head is None else t_head
    r.tl(f'tl.fromTo("{S} .mghead",{{opacity:0,y:16,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(7):.3f},ease:"power2.out"}},{t_head:.3f});')
    for i, t in enumerate(times):
        fx = -560 if i % 2 == 0 else 560
        r.tl(f'tl.fromTo("{S} .p{i}",{{x:{fx},opacity:0,filter:"blur(10px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:{F(17):.3f},ease:"expo.out"}},{t:.3f});')
        r.sfx(t, "pop-explainer-light-whoosh.wav", pop_db)
    if t_focus is not None:
        others = ",".join(f"{S} .p{i}" for i in range(1, len(pills)))
        r.tl(f'tl.to("{others}",{{opacity:.4,duration:.2}},{t_focus:.3f});',
             f'tl.fromTo("{S} .p0",{{scale:1}},{{scale:1.05,duration:.25,ease:"power2.out"}},{t_focus:.3f});')
    momentum_out(r, f"{S} .pills", t1)


# --------------------------------------------------------------------------------------------- glass card
def glass_card(r, sid, t0, t1, word="O*NET", accent="*", title="Competency Based", sub="Academic competency database",
               ghost=""):
    """Glass stat card: tilt-flatten entry + float, rim lap, `word` built letter by letter (accent chars teal),
    title + sub line, check badge pops. Times are offsets from t0 (designed for ~2.7 s)."""
    letters = "".join(f'<span class="ol{" star" if c in accent else ""}">{c}</span>' for c in word)
    inner = ground(r, sid, t0, t1, ghost) + f"""
<div class="stage"><div class="glass"><i class="rim"></i>
  <div class="badge"><svg viewBox="0 0 24 24" width="44" height="44"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="#010F23" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
  <div class="onet">{letters}</div><div class="cb">{title}</div><div class="cbs">{sub}</div>
</div></div>"""
    r.clip(sid, t0, t1, inner)
    S = f"#{sid}"
    r.tl(f'tl.fromTo("{S} .glass",{{rotationY:-28,rotationX:10,scale:.9,y:60,opacity:0}},{{rotationY:-7,rotationX:3,scale:1,y:0,opacity:1,duration:{F(22):.3f},ease:"power2.out"}},{t0 + 0.02:.3f});',
         f'tl.to("{S} .glass",{{rotationY:-2,rotationX:1,y:-10,duration:1.85,ease:"sine.inOut"}},{t0 + 0.77:.3f});',
         f'tl.fromTo("{S} .rim",{{"--a":"0deg",opacity:1}},{{"--a":"360deg",opacity:.25,duration:1.3,ease:"power1.inOut"}},{t0 + 0.2:.3f});',
         f'tl.fromTo("{S} .ol",{{opacity:0,y:14,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(6):.3f},stagger:{F(2):.3f},ease:"power2.out"}},{t0 + 0.18:.3f});',
         f'tl.fromTo("{S} .cb",{{opacity:0,y:12,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(7):.3f},ease:"power2.out"}},{t0 + 0.5:.3f});',
         f'tl.fromTo("{S} .cbs",{{opacity:0}},{{opacity:1,duration:{F(9):.3f}}},{t0 + 0.75:.3f});',
         f'tl.fromTo("{S} .badge",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{F(20):.3f},ease:"back.out(1.6)"}},{t0 + 0.66:.3f});')
    momentum_out(r, f"{S} .stage", t1)
    r.sfx(t0 + 0.02, "whoosh-quick-swoosh-accent.wav", -24)
    r.sfx(t0 + 0.68, "pop-message-alert.mp3", -26)


# --------------------------------------------------------------------------------------------- stat ring
RING_CSS = """/* stat ring */
.rgwrap{position:absolute;left:240px;top:400px;width:600px;height:600px}
.rgsvg{position:absolute;inset:0;filter:drop-shadow(0 0 18px rgba(45,212,191,.45))}
.rgbg{fill:none;stroke:rgba(248,250,252,.10);stroke-width:26}
.rgarc{fill:none;stroke:#00CCAC;stroke-width:26;stroke-linecap:round}
.rgnum{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:900 190px/1 Inter;letter-spacing:-.05em}
.rgp{color:#00CCAC;font-size:120px;margin-left:6px;margin-top:40px}
.rgcap{position:absolute;left:120px;right:120px;top:1050px;text-align:center}
.rgt{font:800 86px/1 Inter;letter-spacing:-.03em;opacity:0}
.rgs{font:500 44px/1.2 Inter;color:rgba(248,250,252,.7);margin-top:18px;opacity:0}
"""


def stat_ring(r, sid, t0, t1, value=80, suffix="%", title="Automation", sub="of enterprise HR processes", t_land=None,
              ghost=None):
    """Counter ring (o8e1 '14'): ring fills to value% while the number counts up (power3.out) and lands at
    t_land with a pulse; title + sub blur in. Only use numbers that are in the script."""
    r.css_once("ring", RING_CSS)
    R = 230
    C = 2 * 3.14159265 * R
    ghost = f"{value}{suffix}" if ghost is None else ghost
    inner = ground(r, sid, t0, t1, ghost) + f"""
<div class="rgwrap"><svg class="rgsvg" width="600" height="600" viewBox="0 0 600 600">
 <circle cx="300" cy="300" r="{R}" class="rgbg"/>
 <circle cx="300" cy="300" r="{R}" class="rgarc" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}"/></svg>
 <div class="rgnum"><span class="rgv">0</span><span class="rgp">{suffix}</span></div></div>
<div class="rgcap"><div class="rgt">{title}</div><div class="rgs">{sub}</div></div>"""
    r.clip(sid, t0, t1, inner)
    S = f"#{sid}"
    tl_ = t_land if t_land is not None else t0 + 1.25
    d = tl_ - t0 - F(4)
    r.tl(f'tl.fromTo("{S} .rgwrap",{{scale:.7,opacity:0,y:60,filter:"blur(10px)"}},{{scale:1,opacity:1,y:0,filter:"blur(0px)",duration:{F(14):.3f},ease:"power3.out"}},{t0:.3f});',
         f'tl.fromTo("{S} .rgarc",{{strokeDashoffset:{C:.1f}}},{{strokeDashoffset:{C * (1 - value / 100):.1f},duration:{d:.3f},ease:"power3.out"}},{t0 + F(4):.3f});',
         f'(function(){{const o={{v:0}};tl.to(o,{{v:{value},duration:{d:.3f},ease:"power3.out",onUpdate:()=>{{document.querySelector("{S} .rgv").textContent=Math.round(o.v)}}}},{t0 + F(4):.3f});}})();',
         f'tl.fromTo("{S} .rgnum",{{scale:1}},{{scale:1.1,duration:{F(3):.3f},ease:"power2.out"}},{tl_:.3f});',
         f'tl.to("{S} .rgnum",{{scale:1,duration:{F(10):.3f},ease:"power2.out"}},{tl_ + F(3):.3f});')
    blurin(r, f"{S} .rgt", tl_ + 0.05, 7, 18, 12)
    blurin(r, f"{S} .rgs", tl_ + 0.10, 8, 14, 10)
    r.tl(f'tl.fromTo("{S} .rgsvg",{{rotation:-90}},{{rotation:-60,duration:{t1 - t0:.3f},ease:"none"}},{t0:.3f});')
    r.sfx(t0, "riser-cinematic-trailer-2s.wav", -30, 1.2, 0.8)
    r.sfx(tl_, "impact-cinematic-whoosh-deep.mp3", -24, 1.0, 0.5)
    r.sfx(tl_, "chime-positive-notification.wav", -26)
    momentum_out(r, f"{S} .rgwrap", t1)


# --------------------------------------------------------------------------------------------- agent orbit
ORBIT_CSS = """/* agent orbit */
.ah,.ah2{display:inline-block;opacity:0}
.aghead{position:absolute;left:120px;right:120px;top:250px;text-align:center;font:800 76px/1 Inter;letter-spacing:-.03em}
.ah{color:#00CCAC;font-size:110px;vertical-align:-8px}
.agstage{position:absolute;inset:0;transform-origin:540px 760px}
.agsvg{position:absolute;left:0;top:0}
.agring{fill:none;stroke:rgba(0,204,172,.45);stroke-width:3;stroke-dasharray:1;stroke-dashoffset:1}
.al{stroke:#00CCAC;stroke-width:3;stroke-dasharray:1;stroke-dashoffset:1;filter:drop-shadow(0 0 6px #00CCAC)}
.pulse{fill:#CCFBF1;opacity:0;filter:drop-shadow(0 0 8px #00CCAC)}
.hub{position:absolute;left:440px;top:660px;width:200px;height:200px;border-radius:50%;display:grid;place-items:center;opacity:0;
  background:radial-gradient(circle at 50% 35%,#0A2236,#010F23);border:4px solid #00CCAC}
.hubg{font:900 120px/1 Inter;background:linear-gradient(180deg,#04988E,#00CCAC);-webkit-background-clip:text;color:transparent}
.ag{position:absolute;width:112px;height:112px;opacity:0}
.agc{width:112px;height:112px;border-radius:50%;display:grid;place-items:center;background:rgba(15,23,42,.92);border:3px solid rgba(0,204,172,.35)}
.agl{position:absolute;left:50%;top:122px;transform:translateX(-50%);white-space:nowrap;font:650 27px/1 Inter;letter-spacing:-.01em;
  padding:8px 14px;border-radius:16px;background:rgba(1,15,35,.7)}
.agsub{position:absolute;left:120px;right:120px;top:1200px;text-align:center;font:600 50px/1 Inter;color:#00CCAC;opacity:0}
"""


def orbit(r, sid, t0, t1, t_num, t_text, t_nodes, t_link, num="8", text="intelligent agents", sub="One unified system",
          agents=AGENTS, focus=None):
    """Hub + ring of agent nodes (ClickUp orbit): heading '<num> <text>', nodes pop one by one from t_nodes,
    spokes + ring draw and nodes glow at t_link ('unified system'), pulses travel node -> hub.
    focus=(index, t) enlarges one node (e.g. before cutting to that module)."""
    r.css_once("orbit", ORBIT_CSS)
    CXA, CYA, RA = 540, 760, 300
    n = len(agents)
    nodes, lines = [], []
    for i, (lab, ic) in enumerate(agents):
        ang = -math.pi / 2 + i * 2 * math.pi / n
        x, y = CXA + RA * math.cos(ang), CYA + RA * math.sin(ang)
        nodes.append(f'<div class="ag ag{i}" style="left:{x - 56:.0f}px;top:{y - 56:.0f}px"><div class="agc">{icon(ic, 46, 2.2)}</div>'
                     f'<div class="agl">{lab}</div></div>')
        lines.append(f'<line class="al al{i}" x1="{CXA}" y1="{CYA}" x2="{x:.0f}" y2="{y:.0f}" pathLength="1"/>'
                     f'<circle class="pulse pu{i}" r="7" cx="{x:.0f}" cy="{y:.0f}"/>')
    inner = ground(r, sid, t0, t1, num) + f"""
<div class="aghead"><span class="ah">{num}</span> <span class="ah2">{text}</span></div>
<div class="agstage"><svg class="agsvg" width="1080" height="1920">
 <circle class="agring" cx="{CXA}" cy="{CYA}" r="{RA}" pathLength="1"/>{''.join(lines)}</svg>
 <div class="hub"><div class="hubg">G</div></div>{''.join(nodes)}
 <div class="agsub">{sub}</div></div>"""
    r.clip(sid, t0, t1, inner)
    S = f"#{sid}"
    blurin(r, f"{S} .ah", t_num, 7, 18, 14)
    blurin(r, f"{S} .ah2", t_text, 7, 18, 12)
    r.tl(f'tl.fromTo("{S} .hub",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{F(18):.3f},ease:"back.out(1.6)"}},{t0 + F(2):.3f});')
    r.sfx(t0 + F(2), "whoosh-quick-swoosh-accent.wav", -26)
    for i in range(n):
        tt = t_nodes + i * F(5)
        r.tl(f'tl.fromTo("{S} .ag{i}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{F(18):.3f},ease:"back.out(1.6)"}},{tt:.3f});')
        if i % 2 == 0:
            r.sfx(tt, "pop-explainer-light-whoosh.wav", -28)
    tu = t_link
    r.tl(f'tl.fromTo("{S} .al",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{F(10):.3f},ease:"power2.out",stagger:{F(2):.3f}}},{tu - F(10):.3f});',
         f'tl.fromTo("{S} .agring",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{F(22):.3f},ease:"power2.inOut"}},{tu - F(8):.3f});',
         f'tl.fromTo("{S} .agc",{{borderColor:"rgba(0,204,172,.35)"}},{{borderColor:"{TEAL_L}",boxShadow:"0 0 34px rgba(0,204,172,.55)",duration:{F(8):.3f},stagger:{F(2):.3f}}},{tu:.3f});',
         f'tl.fromTo("{S} .hub",{{boxShadow:"0 0 0px rgba(0,204,172,0)"}},{{boxShadow:"0 0 120px rgba(0,204,172,.75)",duration:{F(12):.3f}}},{tu + F(6):.3f});')
    for i in range(n):   # pulses node -> hub, looping
        r.tl(f'tl.set("{S} .pu{i}",{{opacity:1}},{tu + F(6) + i * F(3):.3f});',
             f'tl.to("{S} .pu{i}",{{attr:{{cx:{CXA},cy:{CYA}}},duration:.55,ease:"power1.in",repeat:2,repeatDelay:.25}},{tu + F(6) + i * F(3):.3f});')
    blurin(r, f"{S} .agsub", tu + F(6), 8, 16, 12)
    r.sfx(tu - F(6), "riser-cinematic-trailer-2s.wav", -30, 0.9, 1.1)
    r.sfx(tu + F(4), "chime-confirmation-tone.wav", -24)
    r.tl(f'tl.fromTo("{S} .agstage",{{rotation:0,scale:1}},{{rotation:0,scale:1.07,duration:{t1 - t0 - F(5):.3f},ease:"none"}},{t0:.3f});')
    if focus:
        k, tf = focus
        r.tl(f'tl.to("{S} .ag{k} .agc",{{scale:1.25,background:"rgba(0,204,172,.35)",duration:{F(6):.3f},ease:"power2.out"}},{tf:.3f});')
    momentum_out(r, f"{S} .agstage", t1)


# --------------------------------------------------------------------------------------------- trigger chain
CHAIN_CSS = """/* trigger chain */
.chead{position:absolute;left:120px;right:120px;top:250px;text-align:center;font:600 48px/1 Inter;color:#00CCAC;opacity:0}
.cstage{position:absolute;inset:0;transform-origin:50% 45%}
.cc{position:absolute;left:150px;width:780px;height:170px;border-radius:34px;display:flex;align-items:center;gap:30px;padding:0 40px;
  background:rgba(15,23,42,.82);border:2px solid rgba(248,250,252,.12);box-shadow:0 40px 90px -30px rgba(0,0,0,.7);opacity:0}
.cci{width:96px;height:96px;border-radius:26px;display:grid;place-items:center;background:rgba(0,204,172,.14)}
.cct{font:750 60px/1 Inter;letter-spacing:-.02em;flex:1;white-space:nowrap}
.ccok{width:62px;height:62px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(180deg,#04988E,#00CCAC);opacity:0}
.cl{position:absolute;left:537px;width:6px;border-radius:3px;background:linear-gradient(180deg,#00CCAC,rgba(0,204,172,.35));transform-origin:50% 0;transform:scaleY(0);
  box-shadow:0 0 16px rgba(0,204,172,.6)}
.cld{position:absolute;left:-9px;width:24px;height:24px;margin-top:-12px;border-radius:50%;background:#CCFBF1;box-shadow:0 0 24px 6px rgba(0,204,172,.8);opacity:0}
"""


def chain(r, cid, t0, t1, head, steps):
    """Vertical chain of glass cards (2 or 3) joined by drawn connectors with a travelling pulse.
    steps: [(label, icon_name, t)] - each card flies in ~3 f before its spoken word t and gets a check."""
    r.css_once("chain", CHAIN_CSS)
    n = len(steps)
    top0 = 420 if n == 2 else 330
    gap = 360 if n == 2 else 300
    cards = ""
    for i, (lab, ic, _) in enumerate(steps):
        cards += (f'<div class="cc cc{i}" style="top:{top0 + i * gap}px"><div class="cci">{icon(ic, 52, 2.3)}</div>'
                  f'<div class="cct">{lab}</div><div class="ccok">{icon("check", 30, 3, NAVY)}</div></div>')
        if i < n - 1:
            cards += (f'<div class="cl cl{i}" style="top:{top0 + i * gap + 170}px;height:{gap - 170}px"><i class="cld"></i></div>')
    inner = ground(r, cid, t0, t1, "") + f'<div class="chead">{head}</div><div class="cstage">{cards}</div>'
    r.clip(cid, t0, t1, inner)
    blurin(r, f"#{cid} .chead", t0 + F(1), 7, 14, 10)
    for i, (lab, ic, tw) in enumerate(steps):
        tt = max(tw - F(3), t0 + F(2))
        r.tl(f'tl.fromTo("#{cid} .cc{i}",{{x:{-420 if i % 2 == 0 else 420},opacity:0,filter:"blur(10px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:{F(17):.3f},ease:"expo.out"}},{tt:.3f});',
             f'tl.fromTo("#{cid} .cc{i} .ccok",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{F(16):.3f},ease:"back.out(1.8)"}},{tt + F(10):.3f});',
             f'tl.to("#{cid} .cc{i}",{{borderColor:"{TEAL_L}",boxShadow:"0 0 50px rgba(0,204,172,.35),0 40px 90px -30px rgba(0,0,0,.7)",duration:{F(6):.3f}}},{tt + F(8):.3f});')
        r.sfx(tt, "whoosh-quick-swoosh-accent.wav", -27)
        r.sfx(tt + F(10), "pop-message-alert.mp3" if i else "click-modern-box-check.wav", -25)
        if i < n - 1:
            tn = max(steps[i + 1][2] - F(3), t0 + F(2))
            ts = tt + F(12)
            r.tl(f'tl.fromTo("#{cid} .cl{i}",{{scaleY:0}},{{scaleY:1,duration:{max(tn - ts, F(6)):.3f},ease:"power2.inOut"}},{ts:.3f});',
                 f'tl.fromTo("#{cid} .cl{i} .cld",{{y:0,opacity:1}},{{y:{gap - 170},opacity:1,duration:{max(tn - ts, F(6)):.3f},ease:"power2.in"}},{ts:.3f});')
    drift(r, f"#{cid} .cstage", t0, t1, 1.05)
    momentum_out(r, f"#{cid} .cstage", t1)


# --------------------------------------------------------------------------------------------- end card
def end_card(r, t0, logo_hit, total, line="Try the Gattai JD Generator", cta="Book a demo", url="gattai.ai",
             riser_db=-26, thump_db=-15):
    """Recipe 10 end card (z 40): ground fades in from t0, the logo resolves on `logo_hit` (the music's final hit;
    blur/brightness up, 1.12 -> 1 scale, beam + horizon), the CTA `line` builds word by word, then the
    '<url> · <cta>' pill. Hold >= 1.5 s after the pill. SFX: riser into the hit, sub thump, deep whoosh, swoosh."""
    ws = " ".join(f'<span class="ew">{w}</span>' for w in line.split())
    inner = f"""<div class="ecground"></div><div class="beam"></div><div class="horizon"></div>
<div class="eclock"><img class="eclogo" src="assets/logo.png"><div class="ecline">{ws}</div>
<div class="ecpill"><span class="url">{url}</span><span class="dot">·</span><span>{cta}</span></div></div>"""
    r.clip("ec", t0, total, inner, z=40)
    L = logo_hit
    r.tl(f'tl.fromTo("#ec .ecground",{{opacity:0}},{{opacity:1,duration:{F(7):.3f},ease:"none"}},{t0:.3f});',
         f'tl.set("#ec .eclock",{{opacity:0}},{t0:.3f});tl.set("#ec .eclock",{{opacity:1}},{L:.3f});',
         f'tl.fromTo("#ec .eclogo",{{opacity:.35,y:60,filter:"blur(10px) brightness(.45)"}},{{opacity:1,y:0,filter:"blur(0px) brightness(1)",duration:{F(16):.3f},ease:"power2.out"}},{L:.3f});',
         f'tl.fromTo("#ec .eclogo",{{scale:1.12}},{{scale:1,duration:{F(30):.3f},ease:"expo.out"}},{L:.3f});',
         f'tl.fromTo("#ec .beam",{{opacity:0,scaleY:.4}},{{opacity:.55,scaleY:1,duration:{F(20):.3f},ease:"power2.out"}},{L + F(1):.3f});',
         f'tl.fromTo("#ec .horizon",{{y:240,opacity:0}},{{y:0,opacity:1,duration:{F(20):.3f},ease:"power3.out"}},{L + F(1):.3f});',
         f'tl.fromTo("#ec .ew",{{opacity:0,y:14,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(7):.3f},stagger:{F(3):.3f},ease:"power2.out"}},{L + F(13):.3f});',
         f'tl.fromTo("#ec .ecpill",{{opacity:0,y:40,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(9):.3f},ease:"power2.out"}},{L + F(24):.3f});',
         f'tl.to("#ec .eclock",{{scale:1.012,duration:{total - L - 1.2:.3f},ease:"none"}},{L + 1.2:.3f});')
    r.sfx(L - 2.6, "riser-cinematic-trailer-2s.wav", riser_db)
    r.sfx(L - 0.04, "impact-deep-heartbeat.wav", thump_db, 2.2)        # sharp sub thump, attack at 0.04 s
    r.sfx(L - 0.58, "impact-cinematic-whoosh-deep.mp3", -26, 1.4)      # peaks 0.58 s in
    r.sfx(L + F(13), "whoosh-quick-swoosh-accent.wav", -28)
