"""TEMPLATE - the smallest complete Gattai reel: presenter + hook card + one real-UI card + captions + end card.

Copy this folder (python -m reel new <slug> does it), then edit the TIMES and TEXT below.

Run:  python -m reel compose <slug>      (or: python projects/<slug>/compose.py)
In:   work/<slug>/build/presenter.mp4 + edl.json   (from `python -m reel presenter <slug>`)
      screens/<set>/<stem>.png                     (real UI captures, 3840x2160)
Out:  work/<slug>/hf/  (HyperFrames project)  +  work/<slug>/build/sfx.json  (SFX cues for the mixer)
Then: cd work/<slug>/hf && npx --yes hyperframes@0.10.59 check
      npx --yes hyperframes@0.10.59 snapshot --at 2,6,10   (LOOK at the PNGs before rendering)

How to find the times: open work/<slug>/build/words.json (word start/end on the final cut) and put each
graphic on the word it illustrates. Or author in camera-file seconds and map them with
edl.at("s03", 19.06) / edl.src(117.3) so re-trimming the voice never desyncs anything.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hf_kit import (EDL, Reel, blurin, captions, end_card, ground, highlight, momentum_out,  # noqa: E402
                    presenter, settle, ui_shot)

SLUG = Path(__file__).resolve().parent.name     # folder name = slug
edl = EDL.load(SLUG)
PRES_END = edl.total                            # presenter cut length (s)
LOGO_HIT = round(PRES_END + 0.40, 3)            # put the music's final hit here
TOTAL = round(LOGO_HIT + 3.10, 3)               # logo + CTA held >= 1.5 s after the pill

r = Reel(total=TOTAL)
r.screens("jd_states")                          # which screens/<set> folders the UI images come from
# r.redact = {"H_versions": [(326, 492, 812, 516)]}   # hide private text: file prefix -> CSS-px rects

# 1. presenter (z 1). Every cutaway below hides it; settle() eases back in after each one.
presenter(r, PRES_END)

# 2. hook card (0-5 s): words build blur-to-sharp, keyword gets the teal highlight box
t0, t1 = 1.0, 3.6
inner = ground(r, "k1", t0, t1, ghost="HR") + """
<div class="k1block">
  <div class="k1l"><span class="w w1">Hiring</span> <span class="w w2">is</span></div>
  <div class="k1l"><span class="w w3 hl"><i class="hlbox"></i><b>broken.</b></span></div>
</div>"""
r.clip("k1", t0, t1, inner)
for i, t in enumerate([1.10, 1.40, 2.10]):              # each word ~2 frames before it is spoken
    blurin(r, f"#k1 .w{i + 1}", t, dur=7, y=22, blur=14)
    r.sfx(t, "whoosh-fast-small-sweep.wav", -27)
highlight(r, "#k1", 2.40)
r.sfx(2.40, "click-modern-box-check.wav", -24)
momentum_out(r, "#k1 .k1block", t1)
settle(r, t1)

# 3. one real-UI card (camera in screen px: centre x, centre y, view width; ~560-760 wide = readable)
t0, t1 = 6.0, 8.5
ui_shot(r, "ui1", t0, t1, "Job descriptions",
        states=[(t0, "00_list"), (7.0, "01_hover_new")],
        cams=[(t0, 470, 300, 560, 0, ""),                      # opening view
              (7.0, 1690, 230, 480, 0.75, "power2.inOut")],    # push to the button
        cursor=[(t0, 700, 420, 0), (7.1, 1782, 168, 0.85)],
        clicks=[7.3], img="A_list")
settle(r, t1)

# 4. end card: logo resolves on the music hit, CTA line, "gattai.ai · <cta>" pill
end_card(r, PRES_END - 0.12, LOGO_HIT, TOTAL, line="Try Gattai today", cta="Book a demo")

# 5. captions: 2-4 words, static, script spelling, none while a card shows the same words
captions(r, [
    (0.00, 1.00, "Let me ask you"),
    (3.60, 4.80, "Gattai fixes that"),
    (4.80, 6.00, "in one click."),
])
# or automatically: from hf_kit import from_words, load_words
#                   captions(r, from_words(edl, load_words(SLUG), no_cap=[(1.0, 3.6)]))

# 6. bespoke CSS for this reel (overrides the kit)
r.css(".k1block{top:720px}")

if __name__ == "__main__":
    r.write(SLUG)
