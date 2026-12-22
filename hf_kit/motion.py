"""Motion primitives (docs/MOTION_RECIPES.md). Each appends GSAP tweens to the reel at absolute times.

All of them are seek-safe (no callbacks, no randomness). `sel` is a CSS selector inside a scene,
e.g. "#k1 .w1".
"""
from __future__ import annotations

from .brand import F


def ground(r, sid: str, t0: float, t1: float, ghost: str = "") -> str:
    """Recipe 9 depth ground: navy radial + 2 drifting teal blobs (+ optional ghost word sliding left) + vignette.
    Returns the HTML to put first inside the scene."""
    d = t1 - t0
    r.tl(f'tl.fromTo("#{sid} .blob.a",{{x:-60,y:40}},{{x:90,y:-70,duration:{d:.3f},ease:"sine.inOut"}},{t0:.3f});',
         f'tl.fromTo("#{sid} .blob.b",{{x:50,y:-30}},{{x:-80,y:60,duration:{d:.3f},ease:"sine.inOut"}},{t0:.3f});')
    g = f'<div class="ghost" data-layout-ignore>{ghost}</div>' if ghost else ""   # decorative: exempt from layout audit
    if ghost:
        r.tl(f'tl.fromTo("#{sid} .ghost",{{x:40}},{{x:-160,duration:{d:.3f},ease:"none"}},{t0:.3f});')
    return f'<div class="ground"><div class="blob a"></div><div class="blob b"></div>{g}<div class="vignette"></div></div>'


def momentum_out(r, sel: str, t1: float) -> None:
    """Recipe 1 exit: last 5 frames before the cut shrink x0.86 + 6 px blur (power3.in)."""
    r.tl(f'tl.to("{sel}",{{scale:"*=0.86",filter:"blur(6px)",duration:{F(5):.3f},ease:"power3.in"}},{t1 - F(5):.3f});')


def drift(r, sel: str, t0: float, t1: float, to: float = 1.05) -> None:
    """Continuous slow push 1 -> `to` across the shot (stops 5 f before the cut, where momentum_out takes over)."""
    r.tl(f'tl.fromTo("{sel}",{{scale:1}},{{scale:{to},duration:{t1 - t0 - F(5):.3f},ease:"none"}},{t0:.3f});')


def blurin(r, sel: str, t: float, dur: float = 7, y: float = 18, blur: float = 12, stagger: float = 0) -> None:
    """Recipe 2 blur-to-sharp: opacity 0->1, rise y px, blur -> 0 over `dur` frames (stagger in frames)."""
    st = f",stagger:{F(stagger):.3f}" if stagger else ""
    r.tl(f'tl.fromTo("{sel}",{{opacity:0,y:{y},filter:"blur({blur}px)"}},{{opacity:1,y:0,filter:"blur(0px)",'
         f'duration:{F(dur):.3f},ease:"power2.out"{st}}},{t:.3f});')


def slam(r, sel: str, t: float, frm: float = 3.2, dur: float = 18) -> None:
    """Recipe 3 title slam: scale `frm` -> 1 (expo.out, `dur` f) with 24 px blur clearing in 8 f. Lands ~t."""
    r.tl(f'tl.fromTo("{sel}",{{scale:{frm},opacity:0,filter:"blur(24px)"}},{{scale:1,opacity:1,duration:{F(dur):.3f},ease:"expo.out"}},{t - F(2):.3f});',
         f'tl.to("{sel}",{{filter:"blur(0px)",duration:{F(8):.3f},ease:"power2.out"}},{t - F(2):.3f});')


def highlight(r, scene_sel: str, t: float, ink: str = "#010F23", box_dur: float = 6, ink_delay: float = 2) -> None:
    """Recipe 6 keyword highlight: '.hlbox' draws (scaleX 0->1) and the word inside '.hl b' turns navy.
    HTML: <span class="hl"><i class="hlbox"></i><b>word</b></span>"""
    r.tl(f'tl.fromTo("{scene_sel} .hlbox",{{scaleX:0}},{{scaleX:1,duration:{F(box_dur):.3f},ease:"power3.out"}},{t:.3f});',
         f'tl.to("{scene_sel} .hl b",{{color:"{ink}",duration:{F(3):.3f}}},{t + F(ink_delay):.3f});')


def pop(r, sel: str, t: float, dur: float = 0.6, ease: str = "back.out(1.6)") -> None:
    """Recipe 8 back-out pop (icons, badges, chips): scale 0 -> 1 + fade in. dur in seconds."""
    r.tl(f'tl.fromTo("{sel}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:{dur:.3f},ease:"{ease}"}},{t:.3f});')


def words(text: str, cls: str = "w") -> str:
    """'Try the Gattai' -> '<span class="w">Try</span> <span class="w">the</span> ...' (for staggered builds)."""
    return " ".join(f'<span class="{cls}">{w}</span>' for w in text.split())
