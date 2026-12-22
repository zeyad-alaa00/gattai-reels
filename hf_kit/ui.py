"""Recipe 5: real Gattai UI as a floating 3D card with camera moves, cursor and click ripple.

Screens are 1920x1080 CSS px (saved @2x). The card shows a window of the screen; the camera is
described in SCREEN coordinates: view centre (cx, cy) and view width vw (CSS px). The card is
860x960, so vw ~ 560-760 gives the ~120 % 'macro zoom' that keeps UI text readable on a phone.

    ui_shot(r, "A_list", 8.737, 11.217, "Job descriptions",
            states=[(8.737, "A_list__00_list"), (9.517, "A_list__01_hover_new")],
            cams=[(8.737, 470, 300, 560, 0, ""),                       # first = starting view (set)
                  (9.517, 1690, 230, 480, .74, "power2.inOut")],      # (t_end, cx, cy, vw, dur, ease)
            cursor=[(8.737, 700, 420, 0), (9.617, 1782, 168, .85)],   # (t_end, x, y, dur) in screen px
            clicks=[9.987])
"""
from __future__ import annotations

from .brand import CARD_H, CARD_W, F, SCREEN_H, SCREEN_W
from .motion import ground

CURSOR_SVG = ('<div class="cursor"><svg viewBox="0 0 24 24" width="22" height="22"><path d="M3 2 L3 19 L8 14.5 L11.2 21.5 '
              'L14 20.2 L10.9 13.4 L17.5 13.4 Z" fill="#fff" stroke="#0b1222" stroke-width="1.6" stroke-linejoin="round"/></svg>'
              '<i class="ring"></i></div>')


def view(cx: float, cy: float, vw: float, cw: int = CARD_W, ch: int = CARD_H):
    """Screen-space view (centre cx,cy, width vw) -> (x, y, scale) for the .cam layer. Clamped to the screen."""
    vw = min(vw, SCREEN_H * cw / ch - 1)
    vh = vw * ch / cw
    cx = min(max(cx, vw / 2), SCREEN_W - vw / 2)
    cy = min(max(cy, vh / 2), SCREEN_H - vh / 2)
    s = cw / vw
    return cw / 2 - cx * s, ch / 2 - cy * s, s


def ui_shot(r, sid, t0, t1, label, states, cams, cursor=(), clicks=(), extra="", img=None, click_db=-18,
            whoosh_db=-27):
    """Floating UI card scene from t0 to t1.

    states: [(t, stem)] screen images shown from t (hard swaps, 1 f overlap). With img="A_list" the stem is
            'A_list__<stem>'; without img it is the full file stem in screens/<set>/.
    cams:   [(t_end, cx, cy, vw, dur, ease)] - the first entry is the opening view (dur/ease ignored).
            Use dur 0.01 / ease "none" for a hard re-frame when the screen changes.
    cursor: [(t_end, x, y, dur)] in screen px; the first entry is the start position.
    clicks: [t] - cursor press + teal ripple + click SFX.
    extra:  HTML added on top of the stage (e.g. chips()).
    Also: tilt-flatten entry (18 f), rim-light lap, label pill blur-in, push-in exit (last 5 f), slide SFX.
    """
    S = f"#{sid}"
    stem = (lambda f: f"{img}__{f}") if img else (lambda f: f)
    imgs = "".join(f'<img class="st s{i}" src="assets/ui/{stem(f)}.png">' for i, (_, f) in enumerate(states))
    cur = CURSOR_SVG if cursor else ""
    inner = ground(r, sid, t0, t1) + (f'<div class="label"><i></i>{label}</div>' if label else "") + \
        f'<div class="stage"><div class="uicard"><div class="cam">{imgs}{cur}</div><i class="rim"></i></div></div>{extra}'
    r.clip(sid, t0, t1, inner)
    for i, (t, _) in enumerate(states):
        r.tl(f'tl.set("{S} .s{i}",{{opacity:1}},{t:.3f});')
        if i:
            r.tl(f'tl.set("{S} .s{i - 1}",{{opacity:0}},{t + F(1):.3f});')
    x, y, s = view(*cams[0][1:4])
    r.tl(f'tl.set("{S} .cam",{{x:{x:.1f},y:{y:.1f},scale:{s:.4f}}},{t0:.3f});')
    for te, cx, cy, vw, dur, ease in cams[1:]:
        x, y, s = view(cx, cy, vw)
        r.tl(f'tl.to("{S} .cam",{{x:{x:.1f},y:{y:.1f},scale:{s:.4f},duration:{dur:.3f},ease:"{ease}"}},{te - dur:.3f});')
    if cursor:
        r.tl(f'tl.set("{S} .cursor",{{x:{cursor[0][1]},y:{cursor[0][2]}}},{t0:.3f});')
        for te, cx, cy, dur in cursor[1:]:
            r.tl(f'tl.to("{S} .cursor",{{x:{cx},y:{cy},duration:{dur:.3f},ease:"power3.inOut"}},{te - dur:.3f});')
    for tc in clicks:
        r.tl(f'tl.to("{S} .cursor svg",{{scale:.82,duration:.06,ease:"power2.out"}},{tc - .06:.3f});',
             f'tl.to("{S} .cursor svg",{{scale:1,duration:.12,ease:"power2.out"}},{tc:.3f});',
             f'tl.fromTo("{S} .ring",{{scale:.3,opacity:.85}},{{scale:1.7,opacity:0,duration:.38,ease:"power2.out"}},{tc:.3f});')
        r.sfx(tc, "click-clear-mouse.wav", click_db)
    # card entry: tilt-flatten + rim lap, settle flat, exit push-in
    r.tl(f'tl.fromTo("{S} .uicard",{{rotationY:-26,rotationX:10,scale:.9,y:60,opacity:0}},{{rotationY:-6,rotationX:3,scale:1,y:0,opacity:1,duration:{F(18):.3f},ease:"power2.out"}},{t0:.3f});',
         f'tl.to("{S} .uicard",{{rotationY:0,rotationX:0,duration:.5,ease:"power2.inOut"}},{t0 + F(18):.3f});',
         f'tl.fromTo("{S} .rim",{{"--a":"0deg",opacity:1}},{{"--a":"360deg",opacity:0,duration:1.1,ease:"power1.inOut"}},{t0 + F(4):.3f});')
    if label:
        r.tl(f'tl.fromTo("{S} .label",{{opacity:0,y:14,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{F(8):.3f},ease:"power2.out"}},{t0 + F(3):.3f});')
    r.tl(f'tl.to("{S} .stage",{{scale:1.07,duration:{F(5):.3f},ease:"power3.in"}},{t1 - F(5):.3f});')
    r.sfx(t0, "transition-technology-slide.wav", whoosh_db)


def chips(*labels: str) -> str:
    """Chip row HTML under the card (y 1318). Pop each with motion.pop(r, '#sid .c0', t)."""
    return '<div class="chips">' + "".join(f'<span class="chip c{i}">{t}</span>' for i, t in enumerate(labels)) + "</div>"
