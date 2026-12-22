"""Radar motion graphic (built for the OMA reel; works for any 1-5 maturity profile).

    from hf_kit.radar import RadarData, radar_scene
    data = RadarData(areas=[(["Leadership"], 3, False), ...], overall=2.4, stage="Stage 2 · Defined",
                     chips=[("Organizational", 2.8, "org"), ("AI", 1.3, "ai")])
    radar_scene(r, "rd1", t0, t1, "axes", {"head": .., "axes_start": .., "axes_end": ..}, data)
    radar_scene(r, "rd2", t0, t1, "full", {"poly": .., "score": ..}, data)

mode "axes": rings draw on, spokes + labels build one by one, heading (two lines, blur-to-sharp).
             3.5 / 4.5 / 6.0 s (min / ideal / max); keep axes_end - axes_start 0.9-2.0 s, >= 0.8 s after it.
mode "full": radar already built (momentum entry), polygon grows to the real scores, overall score
             counts up (pre-built spans toggled with tl.set - seek-safe), stage line, chips pop, the
             flagged (weakest) sector gets a wedge + its labels pop. 2.8 / 3.8 / 5.0 s; >= 1.2 s after score.
Each scene brings its own ground; both end with the momentum exit. CSS is scoped under #sid (rd-*).
Use one "full" scene per page (SVG gradient ids). Real data only; never print the number of areas.
Layout: centre (540, 862), R 214, labels Inter 600 26 px; all text inside x 138-933 / y 265-1190.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .brand import F, FPS, INK, NAVY, TEAL, TEAL_L

CY = 862            # radar centre y on the canvas (centre x = 540)
R = 214             # outer ring radius (level 5)
PS = 900            # plate box (plate coords: centre 450,450)
PC = PS / 2
LAB_FS = 26         # label font size (px)
LEVELS = 5


@dataclass
class RadarData:
    areas: list                      # [(label lines, score 1-5, flagged)] in display order, clockwise from 12 o'clock
    overall: float = 0.0
    stage: str = ""
    chips: list = field(default_factory=list)   # [(label, value, "org"|"ai")]; class "ai" = neutral (weak) style
    head: tuple = ("Critical", "dimensions", "of", "HR", "maturity")   # axes heading words (last 2 teal)
    avoid: tuple = ("0.6", "1.2")    # count-up values that must never show (would read like a count of areas)


def _ang(i, n):
    return math.radians(-90 + 360 * i / n)


def _pt(i, r, n):
    a = _ang(i, n)
    return PC + r * math.cos(a), PC + r * math.sin(a)


def _fmt(v):
    return f"{v:.3f}"


def _labels_html(d):
    n = len(d.areas)
    out = []
    for i, (lines, _s, ai) in enumerate(d.areas):
        a = _ang(i, n)
        c, s = math.cos(a), math.sin(a)
        gap = 24 + 12 * abs(s)
        x, y = _pt(i, R + gap, n)
        tx, ty = -50 + 50 * c, -50 + 50 * s
        align = "left" if c > 0.3 else ("right" if c < -0.3 else "center")
        ox = "0%" if align == "left" else ("100%" if align == "right" else "50%")
        oy = "100%" if s < -0.3 else ("0%" if s > 0.3 else "50%")
        txt = "<br>".join(lines).replace("& ", "&amp; ")
        out.append(f'<div class="rd-lab{" rd-ai" if ai else ""}" style="left:{x:.1f}px;top:{y:.1f}px;'
                   f'transform:translate({tx:.2f}%,{ty:.2f}%);text-align:{align}">'
                   f'<div class="rd-li rd-l{i}" style="transform-origin:{ox} {oy}">{txt}</div></div>')
    return "".join(out)


def _grid_svg(d):
    n = len(d.areas)
    rings = []
    for k in range(1, LEVELS + 1):
        r = R * k / LEVELS
        cls = "rd-ring rd-ring-o" if k == LEVELS else "rd-ring"
        rings.append(f'<circle class="{cls} rd-r{k}" cx="{PC}" cy="{PC}" r="{r:.2f}" pathLength="1" '
                     f'transform="rotate(-90 {PC} {PC})"/>')
    spokes, tips = [], []
    for i in range(n):
        x, y = _pt(i, R, n)
        spokes.append(f'<line class="rd-sp rd-s{i}" x1="{PC}" y1="{PC}" x2="{x:.2f}" y2="{y:.2f}" pathLength="1"/>')
        tips.append(f'<circle class="rd-tip rd-t{i}" cx="{x:.2f}" cy="{y:.2f}" r="5.5"/>')
    return (f'<svg class="rd-grid" viewBox="0 0 {PS} {PS}" width="{PS}" height="{PS}">'
            f'{"".join(rings)}{"".join(spokes)}{"".join(tips)}'
            f'<circle class="rd-hub" cx="{PC}" cy="{PC}" r="6"/></svg>')


def _flagged(d):
    return [i for i, a in enumerate(d.areas) if a[2]]


def _data_svg(d):
    n = len(d.areas)
    pts_l = [_pt(i, R * s / LEVELS, n) for i, (_l, s, _a) in enumerate(d.areas)]
    pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts_l)
    dots = "".join(f'<circle class="rd-v rd-v{i}" cx="{x:.2f}" cy="{y:.2f}" r="9"/>' for i, (x, y) in enumerate(pts_l))
    wedge = ""
    fl = _flagged(d)
    if fl:   # weakest sector: wedge spanning the flagged spokes +-15 deg
        a0, a1 = math.degrees(_ang(min(fl), n)) - 15, math.degrees(_ang(max(fl), n)) + 15
        rr = R + 6
        x0, y0 = PC + rr * math.cos(math.radians(a0)), PC + rr * math.sin(math.radians(a0))
        x1, y1 = PC + rr * math.cos(math.radians(a1)), PC + rr * math.sin(math.radians(a1))
        wedge = f'M{PC},{PC} L{x0:.2f},{y0:.2f} A{rr},{rr} 0 0 1 {x1:.2f},{y1:.2f} Z'
    rr = R + 6
    return (f'<svg class="rd-data" viewBox="0 0 {PS} {PS}" width="{PS}" height="{PS}">'
            f'<defs><radialGradient id="rdfill" cx="{PC}" cy="{PC}" r="{R}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{TEAL_L}" stop-opacity=".55"/>'
            f'<stop offset="1" stop-color="{TEAL}" stop-opacity=".22"/></radialGradient>'
            f'<radialGradient id="rdwedge" cx="{PC}" cy="{PC}" r="{rr}" gradientUnits="userSpaceOnUse">'
            f'<stop offset=".15" stop-color="{INK}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{INK}" stop-opacity=".10"/></radialGradient></defs>'
            f'<path class="rd-wedge" d="{wedge}"/>'
            f'<g class="rd-pg"><polygon class="rd-poly" points="{pts}"/></g>'
            f'<g class="rd-pg2"><polygon class="rd-poly2" points="{pts}"/></g>'
            f'{dots}</svg>')


def _ground_html():
    return ('<div class="rd-ground"><div class="rd-blob a"></div><div class="rd-blob b"></div>'
            '<div class="rd-blob c"></div><div class="rd-vig"></div></div>')


def _css(sid):
    S = f"#{sid}"
    disc = R + 34
    return f"""
@property --rda{{syntax:'<angle>';inherits:false;initial-value:0deg}}
{S}{{overflow:hidden;font-family:Inter,sans-serif;color:{INK}}}
{S} .rd-ground{{position:absolute;inset:-60px;background:radial-gradient(120% 70% at 50% 44%,#0A2236 0%,{NAVY} 62%);transform-origin:50% 45%}}
{S} .rd-blob{{position:absolute;width:900px;height:900px;border-radius:50%;filter:blur(40px);will-change:transform}}
{S} .rd-blob.a{{left:-240px;top:260px;background:radial-gradient(circle,rgba(0,183,159,.24),rgba(0,183,159,0) 65%)}}
{S} .rd-blob.b{{right:-300px;top:900px;background:radial-gradient(circle,rgba(4,152,142,.20),rgba(4,152,142,0) 65%)}}
{S} .rd-blob.c{{left:150px;top:{CY - 450 + 60}px;width:840px;height:840px;background:radial-gradient(circle,rgba(0,204,172,.10),rgba(0,204,172,0) 62%)}}
{S} .rd-vig{{position:absolute;inset:0;background:radial-gradient(130% 90% at 50% 45%,transparent 55%,rgba(0,0,0,.45))}}
{S} .rd-exit,{S} .rd-cam{{position:absolute;inset:0;transform-origin:540px {CY}px;will-change:transform,filter}}
{S} .rd-stage{{position:absolute;inset:0;perspective:1800px;perspective-origin:540px {CY}px}}
{S} .rd-plate{{position:absolute;left:{540 - PC:.0f}px;top:{CY - PC:.0f}px;width:{PS}px;height:{PS}px;transform-style:preserve-3d;will-change:transform}}
{S} .rd-disc{{position:absolute;left:{PC - disc}px;top:{PC - disc}px;width:{2 * disc}px;height:{2 * disc}px;border-radius:50%;
  background:radial-gradient(circle at 50% 40%,rgba(14,44,66,.92),rgba(3,20,40,.88) 70%);
  box-shadow:0 0 0 1px rgba(248,250,252,.09),0 50px 100px -24px rgba(0,0,0,.75),0 0 110px 14px rgba(0,183,159,.17);
  transform:translateZ(-46px)}}
{S} .rd-rim{{position:absolute;inset:-1px;border-radius:50%;padding:2px;opacity:0;
  background:conic-gradient(from var(--rda),transparent 0 66%,{TEAL_L} 80%,#CCFBF1 83%,transparent 92%);
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}}
{S} .rd-sweep{{position:absolute;left:{PC - R}px;top:{PC - R}px;width:{2 * R}px;height:{2 * R}px;border-radius:50%;opacity:0;
  background:conic-gradient(from 0deg,rgba(0,204,172,0) 0deg,rgba(0,204,172,0) 290deg,rgba(0,204,172,.20) 358deg,rgba(204,251,241,.35) 360deg);
  transform:translateZ(-20px)}}
{S} .rd-grid,{S} .rd-data{{position:absolute;left:0;top:0;overflow:visible}}
{S} .rd-grid{{transform:translateZ(-20px)}}
{S} .rd-data{{transform:translateZ(18px);filter:drop-shadow(0 0 16px rgba(0,204,172,.45))}}
{S} .rd-ring{{fill:none;stroke:rgba(248,250,252,.15);stroke-width:2;stroke-dasharray:1 1}}
{S} .rd-ring-o{{stroke:rgba(248,250,252,.34);stroke-width:2.5}}
{S} .rd-sp{{stroke:rgba(248,250,252,.20);stroke-width:2;stroke-dasharray:1 1}}
{S} .rd-tip{{fill:{TEAL_L}}}
{S} .rd-hub{{fill:{TEAL_L}}}
{S} .rd-wedge{{fill:url(#rdwedge);stroke:rgba(248,250,252,.0);opacity:0}}
{S} .rd-poly{{fill:url(#rdfill);stroke:{TEAL_L};stroke-width:4;stroke-linejoin:round}}
{S} .rd-pg2{{opacity:0}}
{S} .rd-poly2{{fill:none;stroke:#CCFBF1;stroke-width:3;stroke-linejoin:round}}
{S} .rd-v{{fill:{INK};stroke:{TEAL_L};stroke-width:4}}
{S} .rd-labs{{position:absolute;left:0;top:0;width:{PS}px;height:{PS}px;transform:translateZ(0px)}}
{S} .rd-lab{{position:absolute;white-space:nowrap}}
{S} .rd-li{{font:600 {LAB_FS}px/1.14 Inter;letter-spacing:-.01em;color:rgba(248,250,252,.90)}}
{S} .rd-li b{{font-weight:800;color:{TEAL_L}}}
{S} .rd-head{{position:absolute;left:120px;right:120px;top:298px;text-align:center;will-change:transform}}
{S} .rd-h1{{font:500 46px/1.1 Inter;letter-spacing:-.01em;color:rgba(248,250,252,.72)}}
{S} .rd-h2{{font:800 92px/1.04 Inter;letter-spacing:-.035em;margin-top:6px}}
{S} .rd-h2 .rd-k{{color:{TEAL_L}}}
{S} .rd-w{{display:inline-block;opacity:0}}
{S} .rd-score{{position:absolute;left:150px;top:302px;will-change:transform}}
{S} .rd-sl{{font:500 32px/1 Inter;color:rgba(248,250,252,.72);letter-spacing:-.01em;opacity:0}}
{S} .rd-num{{font:800 148px/1 Inter;letter-spacing:-.045em;font-variant-numeric:tabular-nums;margin-top:10px;
  text-shadow:0 0 44px rgba(0,204,172,.35);opacity:0}}
{S} .rd-num{{position:relative}}
{S} .rd-nsz{{visibility:hidden}}
{S} .rd-nv{{position:absolute;left:0;top:0;opacity:0}}
{S} .rd-stg{{font:650 38px/1 Inter;color:{TEAL_L};letter-spacing:-.01em;margin-top:14px;opacity:0}}
{S} .rd-chips{{position:absolute;right:140px;top:352px;display:flex;flex-direction:column;align-items:flex-end;gap:22px}}
{S} .rd-chip{{position:relative;height:78px;padding:0 30px;border-radius:39px;display:inline-flex;align-items:center;gap:16px;
  background:rgba(0,183,159,.12);border:2px solid rgba(0,204,172,.55);font:500 32px/1 Inter;opacity:0}}
{S} .rd-chip b{{font:800 36px/1 Inter;color:{TEAL_L};font-variant-numeric:tabular-nums}}
{S} .rd-chip.ai{{background:rgba(248,250,252,.06);border-color:rgba(248,250,252,.38)}}
{S} .rd-chip.ai b{{color:{INK}}}
{S} .rd-chip .rd-crim{{position:absolute;inset:-2px;border-radius:40px;padding:2px;opacity:0;
  background:conic-gradient(from var(--rda),transparent 0 62%,{TEAL_L} 80%,#CCFBF1 84%,transparent 94%);
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}}
"""


def _count_steps(t, dur, target, avoid):
    """power3.out count-up as (time, text) steps, one decimal, one check per frame; `avoid` values nudged +0.1."""
    out, nf = [], int(round(dur * FPS))
    for k in range(nf + 1):
        v = target * (1 - (1 - k / nf) ** 3)
        st = f"{round(v * 10) / 10:.1f}"
        if st in avoid:
            st = f"{round(v * 10) / 10 + 0.1:.1f}"
        if not out or out[-1][1] != st:
            out.append((t + k / FPS, st))
    return out


def radar_build(sid: str, t0: float, t1: float, mode: str, marks: dict, d: RadarData) -> dict:
    """Pure builder -> {"html", "js": [..], "css", "sfx": [{t, file, gain, dur}]}. radar_scene() wires it into a Reel."""
    assert mode in ("axes", "full"), mode
    n = len(d.areas)
    D = t1 - t0
    S = f"#{sid}"
    js, sfx = [], []

    def add_sfx(t, f, g, dur=None):
        sfx.append({"t": round(t, 3), "file": f, "gain": g, "dur": dur})

    plate = (f'<div class="rd-plate"><div class="rd-disc"><div class="rd-rim"></div></div>'
             f'<div class="rd-sweep"></div>{_grid_svg(d)}{_data_svg(d) if mode == "full" else ""}'
             f'<div class="rd-labs">{_labels_html(d)}</div></div>')
    if mode == "axes":
        h = d.head
        top = (f'<div class="rd-head"><div class="rd-h1"><span class="rd-w rd-w0">{h[0]}</span> '
               f'<span class="rd-w rd-w1">{h[1]}</span></div>'
               f'<div class="rd-h2"><span class="rd-w rd-w2">{h[2]}</span> <span class="rd-w rd-w3 rd-k">{h[3]}</span> '
               f'<span class="rd-w rd-w4 rd-k">{h[4]}</span></div></div>')
    else:
        tp = marks.get("poly", t0 + 0.25)
        ts = marks.get("score", tp + 0.6)
        steps = _count_steps(ts, F(30), d.overall, d.avoid)
        nums = "".join(f'<span class="rd-nv rd-nv{j}">{v}</span>' for j, (_t, v) in enumerate(steps))
        chips = "".join(f'<div class="rd-chip {cls}"><i class="rd-crim"></i>{lab} <b>{val:.1f}</b></div>'
                        for lab, val, cls in d.chips)
        top = (f'<div class="rd-score"><div class="rd-sl">Overall maturity</div>'
               f'<div class="rd-num"><span class="rd-nsz">{d.overall:.1f}</span>{nums}</div>'
               f'<div class="rd-stg">{d.stage}</div></div>'
               f'<div class="rd-chips">{chips}</div>')
    html = (_ground_html() + f'<div class="rd-exit"><div class="rd-cam">{top}'
            f'<div class="rd-stage">{plate}</div></div></div>')

    # ground: drifting blobs + slow push (parallax layer 1, moves most)
    js.append(f'tl.fromTo("{S} .rd-blob.a",{{x:-50,y:40}},{{x:110,y:-80,duration:{_fmt(D)},ease:"sine.inOut"}},{_fmt(t0)});')
    js.append(f'tl.fromTo("{S} .rd-blob.b",{{x:60,y:-30}},{{x:-90,y:70,duration:{_fmt(D)},ease:"sine.inOut"}},{_fmt(t0)});')
    js.append(f'tl.fromTo("{S} .rd-blob.c",{{scale:.92,opacity:.7}},{{scale:1.06,opacity:1,duration:{_fmt(D)},ease:"sine.inOut"}},{_fmt(t0)});')

    if mode == "axes":
        a0 = marks.get("axes_start", t0 + 0.9)
        a1 = marks.get("axes_end", a0 + 1.5)
        hd = marks.get("head", t0 + 0.12)
        js.append(f'tl.fromTo("{S} .rd-ground",{{scale:1.0}},{{scale:1.08,duration:{_fmt(D)},ease:"none"}},{_fmt(t0)});')
        js.append(f'tl.fromTo("{S} .rd-cam",{{scale:0.985}},{{scale:1.03,duration:{_fmt(D)},ease:"power1.out"}},{_fmt(t0)});')
        js.append(f'tl.fromTo("{S} .rd-plate",{{rotationX:34,rotationY:-22,scale:.86,opacity:0}},'
                  f'{{rotationX:9,rotationY:-6,scale:1,opacity:1,duration:{_fmt(F(26))},ease:"power2.inOut"}},{_fmt(t0)});')
        js.append(f'tl.to("{S} .rd-plate",{{rotationX:5,rotationY:5,duration:{_fmt(D - F(26))},ease:"sine.inOut"}},{_fmt(t0 + F(26))});')
        js.append(f'tl.fromTo("{S} .rd-rim",{{opacity:0}},{{opacity:1,duration:{_fmt(F(8))}}},{_fmt(t0 + F(6))});')
        js.append(f'tl.fromTo("{S} .rd-rim",{{"--rda":"0deg"}},{{"--rda":"360deg",duration:{_fmt(F(40))},ease:"power1.inOut"}},{_fmt(t0 + F(6))});')
        js.append(f'tl.to("{S} .rd-rim",{{opacity:0.35,duration:{_fmt(F(12))}}},{_fmt(t0 + F(46))});')
        for k in range(1, LEVELS + 1):
            t = t0 + F(4) + F(3) * (k - 1)
            js.append(f'tl.fromTo("{S} .rd-r{k}",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{_fmt(F(18))},ease:"power2.inOut"}},{_fmt(t)});')
        js.append(f'tl.fromTo("{S} .rd-hub",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:{_fmt(F(14))},ease:"back.out(2)"}},{_fmt(t0 + F(4))});')
        st = (a1 - a0) / (n - 1)
        for i in range(n):
            t = a0 + st * i
            js.append(f'tl.fromTo("{S} .rd-s{i}",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{_fmt(F(8))},ease:"expo.out"}},{_fmt(t)});')
            js.append(f'tl.fromTo("{S} .rd-t{i}",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:{_fmt(F(12))},ease:"back.out(2.2)"}},{_fmt(t + F(3))});')
            js.append(f'tl.fromTo("{S} .rd-l{i}",{{opacity:0,scale:.9,filter:"blur(10px)"}},'
                      f'{{opacity:1,scale:1,filter:"blur(0px)",duration:{_fmt(F(9))},ease:"power2.out"}},{_fmt(t + F(2))});')
        js.append(f'tl.set("{S} .rd-li",{{clearProps:"filter"}},{_fmt(a1 + F(12))});')
        add_sfx(t0, "transition-technology-slide.wav", -27)
        add_sfx(t0 + F(5), "pop-explainer-light-whoosh.wav", -26)
        add_sfx(a0, "typing-short-electronic.wav", -29, round(a1 - a0 + 0.35, 2))
        add_sfx(a1 + F(3), "click-modern-box-check.wav", -26)
        for w, t in enumerate([hd, hd + F(4), hd + F(10), hd + F(14), hd + F(18)]):
            js.append(f'tl.fromTo("{S} .rd-w{w}",{{opacity:0,y:22,filter:"blur(14px)"}},'
                      f'{{opacity:1,y:0,filter:"blur(0px)",duration:{_fmt(F(7))},ease:"power2.out"}},{_fmt(t)});')
        add_sfx(hd + F(10), "whoosh-fast-small-sweep.wav", -28)
        js.append(f'tl.fromTo("{S} .rd-head",{{y:10}},{{y:-14,duration:{_fmt(D)},ease:"none"}},{_fmt(t0)});')
        js.append(f'tl.fromTo("{S} .rd-sweep",{{opacity:0}},{{opacity:1,duration:{_fmt(F(12))}}},{_fmt(a1 + F(6))});')
        js.append(f'tl.fromTo("{S} .rd-sweep",{{rotation:-60}},{{rotation:{-60 + 360 * max(0.6, (t1 - a1)) / 2.4:.1f},'
                  f'duration:{_fmt(max(0.6, t1 - a1))},ease:"none"}},{_fmt(a1)});')
        js.append(f'tl.fromTo("{S} .rd-hub",{{scale:1}},{{scale:1.7,duration:{_fmt(F(12))},ease:"sine.inOut",immediateRender:false,yoyo:true,repeat:{max(1, int((t1 - a1) / F(12)) - 1)}}},{_fmt(a1 + F(10))});')
    else:
        js.append(f'tl.fromTo("{S} .rd-ground",{{scale:1.10}},{{scale:1.0,duration:{_fmt(D)},ease:"power2.out"}},{_fmt(t0)});')
        js.append(f'tl.fromTo("{S} .rd-cam",{{scale:1.16,filter:"blur(6px)"}},{{scale:1,filter:"blur(0px)",duration:{_fmt(F(30))},ease:"expo.out"}},{_fmt(t0)});')
        js.append(f'tl.set("{S} .rd-cam",{{clearProps:"filter"}},{_fmt(t0 + F(31))});')
        js.append(f'tl.fromTo("{S} .rd-cam",{{scale:1}},{{scale:1.035,duration:{_fmt(D - F(30))},ease:"none",immediateRender:false}},{_fmt(t0 + F(30))});')
        js.append(f'tl.fromTo("{S} .rd-plate",{{rotationX:16,rotationY:-14}},{{rotationX:8,rotationY:-4,duration:{_fmt(F(30))},ease:"expo.out"}},{_fmt(t0)});')
        js.append(f'tl.to("{S} .rd-plate",{{rotationX:5,rotationY:5,duration:{_fmt(D - F(30))},ease:"sine.inOut"}},{_fmt(t0 + F(30))});')
        js.append(f'tl.set("{S} .rd-rim",{{opacity:.35}},{_fmt(t0)});')
        js.append(f'tl.fromTo("{S} .rd-pg",{{scale:0,rotation:-14,svgOrigin:"{PC} {PC}"}},'
                  f'{{scale:1,rotation:0,duration:{_fmt(F(26))},ease:"back.out(1.7)"}},{_fmt(tp)});')
        js.append(f'tl.fromTo("{S} .rd-poly",{{opacity:0}},{{opacity:1,duration:{_fmt(F(6))}}},{_fmt(tp)});')
        js.append(f'tl.fromTo("{S} .rd-data",{{filter:"drop-shadow(0 0 0px rgba(0,204,172,0))"}},'
                  f'{{filter:"drop-shadow(0 0 22px rgba(0,204,172,.65))",duration:{_fmt(F(16))},ease:"power2.out"}},{_fmt(tp + F(8))});')
        js.append(f'tl.to("{S} .rd-data",{{filter:"drop-shadow(0 0 14px rgba(0,204,172,.45))",duration:{_fmt(F(24))},ease:"sine.inOut"}},{_fmt(tp + F(24))});')
        js.append(f'tl.fromTo("{S} .rd-pg2",{{scale:1,opacity:.9,svgOrigin:"{PC} {PC}"}},{{scale:1.22,opacity:0,duration:{_fmt(F(18))},ease:"power2.out",immediateRender:false}},{_fmt(tp + F(12))});')
        for i in range(n):
            js.append(f'tl.fromTo("{S} .rd-v{i}",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:{_fmt(F(14))},ease:"back.out(1.5)"}},{_fmt(tp + F(9) + F(1.5) * i)});')
        add_sfx(tp - F(3), "whoosh-quick-swoosh-accent.wav", -24)
        add_sfx(tp + F(10), "pop-explainer-light-whoosh.wav", -25)
        tw = tp + F(30)
        fl = _flagged(d)
        js.append(f'tl.fromTo("{S} .rd-wedge",{{opacity:0}},{{opacity:1,duration:{_fmt(F(10))},ease:"power2.out"}},{_fmt(tw)});')
        for i in range(n):
            if i not in fl:
                js.append(f'tl.to("{S} .rd-l{i}",{{opacity:.62,duration:{_fmt(F(8))}}},{_fmt(tw)});')
        for k, i in enumerate(fl):
            js.append(f'tl.fromTo("{S} .rd-l{i}",{{scale:1}},{{scale:1.08,duration:{_fmt(F(12))},ease:"back.out(2)"}},{_fmt(tw + F(2) * k)});')
        js.append(f'tl.fromTo("{S} .rd-sl",{{opacity:0,y:14,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{_fmt(F(7))},ease:"power2.out"}},{_fmt(ts - F(4))});')
        js.append(f'tl.fromTo("{S} .rd-num",{{opacity:0,scale:.7,transformOrigin:"0% 60%",filter:"blur(12px)"}},'
                  f'{{opacity:1,scale:1,filter:"blur(0px)",duration:{_fmt(F(16))},ease:"back.out(1.5)"}},{_fmt(ts)});')
        for j, (tj, _v) in enumerate(steps):
            js.append(f'tl.set("{S} .rd-nv{j}",{{opacity:1}},{_fmt(tj)});')
            if j:
                js.append(f'tl.set("{S} .rd-nv{j - 1}",{{opacity:0}},{_fmt(tj)});')
        js.append(f'tl.fromTo("{S} .rd-stg",{{opacity:0,y:16,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{_fmt(F(8))},ease:"power2.out"}},{_fmt(ts + F(20))});')
        for k, (_lab, _val, cls) in enumerate(d.chips):
            tc = ts + F(10) + F(6) * k
            js.append(f'tl.fromTo("{S} .rd-chip.{cls}",{{opacity:0,scale:0,transformOrigin:"100% 50%"}},'
                      f'{{opacity:1,scale:1,duration:{_fmt(F(18))},ease:"back.out(1.5)"}},{_fmt(tc)});')
            add_sfx(tc, "click-modern-box-check.wav", -27)
        js.append(f'tl.fromTo("{S} .rd-chip.ai .rd-crim",{{opacity:0,"--rda":"0deg"}},{{opacity:1,"--rda":"360deg",duration:{_fmt(F(30))},ease:"power1.inOut"}},{_fmt(ts + F(24))});')
        js.append(f'tl.fromTo("{S} .rd-score,{S} .rd-chips",{{y:6}},{{y:-10,duration:{_fmt(t1 - ts)},ease:"none"}},{_fmt(ts)});')
        add_sfx(ts, "typing-short-electronic.wav", -30, 0.9)
        add_sfx(ts + F(30), "chime-confirmation-tone.wav", -24)

    # momentum exit: last 5 frames (recipe 1)
    js.append(f'tl.fromTo("{S} .rd-exit",{{scale:1,filter:"blur(0px)"}},{{scale:0.86,filter:"blur(6px)",duration:{_fmt(F(5))},ease:"power3.in",immediateRender:false}},{_fmt(t1 - F(5))});')
    return {"html": html, "js": js, "css": _css(sid), "sfx": sfx}


def radar_scene(r, sid, t0, t1, mode, marks, data: RadarData) -> None:
    """Add a radar scene (clip + tweens + scoped CSS + SFX) to the reel."""
    b = radar_build(sid, t0, t1, mode, marks, data)
    r.raw(f'<div id="{sid}" class="clip scene" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" style="z-index:10">{b["html"]}</div>')
    r.tl(*b["js"])
    r.css(b["css"])
    for e in b["sfx"]:
        r.sfx(e["t"], e["file"], e["gain"], e.get("dur"))
