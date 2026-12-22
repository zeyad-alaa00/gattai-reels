"""Base CSS of every Gattai reel, split by recipe.

`kit_css()` returns all chunks in a fixed order. A reel's own CSS (bespoke scenes) is appended after
it by `Reel.css()`, so a project can override any kit rule by redefining it.
"""
from __future__ import annotations

from .brand import (CARD_H, CARD_W, CARD_X, CARD_Y, FONT_FILE, H, INK, NAVY, NAVY_GLOW, TEAL, TEAL_D,
                    TEAL_L, TEAL_PALE, W)


def base() -> str:
    """Font, reset, root, clip box, presenter layer, the navy 'ground' (blobs, ghost word, vignette)."""
    return f"""
@font-face{{font-family:Inter;src:url(assets/{FONT_FILE}) format('woff2');font-weight:100 900}}
@property --a{{syntax:'<angle>';inherits:false;initial-value:0deg}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{NAVY}}}
#root{{position:relative;width:{W}px;height:{H}px;font-family:Inter,sans-serif;color:{INK};overflow:hidden}}
.clip{{position:absolute;inset:0}}
#presWrap{{transform-origin:50% 36%}}
#pres{{width:100%;height:100%;object-fit:cover}}
.scene{{overflow:hidden}}
.ground{{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 35%,{NAVY_GLOW} 0%,{NAVY} 62%)}}
.blob{{position:absolute;width:900px;height:900px;border-radius:50%;filter:blur(40px)}}
.blob.a{{left:-260px;top:180px;background:radial-gradient(circle,rgba(0,183,159,.24),rgba(0,183,159,0) 65%)}}
.blob.b{{right:-300px;top:980px;background:radial-gradient(circle,rgba(4,152,142,.20),rgba(4,152,142,0) 65%)}}
.ghost{{position:absolute;left:-40px;top:560px;font:900 560px/0.85 Inter;color:rgba(248,250,252,.045);filter:blur(5px);white-space:nowrap;letter-spacing:-.05em}}
.vignette{{position:absolute;inset:0;background:radial-gradient(130% 90% at 50% 45%,transparent 55%,rgba(0,0,0,.45))}}
"""


def kinetic() -> str:
    """Kinetic word block (hook cards): .k1block > .k1l > .w words, .hl/.hlbox keyword highlight."""
    return f"""/* kinetic words */
.k1block{{position:absolute;left:120px;right:120px;top:700px;text-align:center;transform-origin:50% 50%}}
.k1l{{font:800 104px/1.08 Inter;letter-spacing:-.03em;white-space:nowrap}}
.w{{display:inline-block;opacity:0}}
.hl{{position:relative;padding:0 .1em}}
.hlbox{{position:absolute;inset:6px -4px 2px -4px;background:{TEAL};border-radius:10px;transform-origin:50% 50%;transform:scaleX(0)}}
.hl b{{position:relative;font-weight:800}}
"""


def title() -> str:
    """Title lockup (big gradient word + sub line + corner brackets + glow)."""
    return f"""/* title lockup */
.k2glow{{position:absolute;left:90px;top:520px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(0,204,172,.28),rgba(0,204,172,0) 62%);opacity:0}}
.k2lock{{position:absolute;left:170px;right:170px;top:660px;height:520px;text-align:center}}
.k2jd{{font:900 260px/1 Inter;letter-spacing:-.05em;background:linear-gradient(180deg,{TEAL_D},{TEAL_L});-webkit-background-clip:text;color:transparent;margin-top:70px}}
.k2gen{{font:600 96px/1 Inter;letter-spacing:-.03em;margin-top:8px}}
.br{{position:absolute;width:54px;height:54px;border:0 solid {TEAL_L};opacity:0}}
.br.tl{{left:0;top:0;border-left-width:3px;border-top-width:3px}}
.br.tr{{right:0;top:0;border-right-width:3px;border-top-width:3px}}
.br.bl{{left:0;bottom:0;border-left-width:3px;border-bottom-width:3px}}
.br.brr{{right:0;bottom:0;border-right-width:3px;border-bottom-width:3px}}
"""


def pills() -> str:
    """Option pills stacking in (heading + alternating solid/outline pills with index badges)."""
    return f"""/* pills */
.mghead{{position:absolute;left:120px;right:120px;top:470px;text-align:center;font:600 64px/1.1 Inter;letter-spacing:-.02em}}
.pills{{position:absolute;left:150px;right:150px;top:640px;display:flex;flex-direction:column;gap:30px;align-items:center;transform-origin:50% 40%}}
.pill{{height:112px;border-radius:56px;padding:0 44px 0 22px;display:flex;align-items:center;gap:22px;font:600 42px/1 Inter;letter-spacing:-.01em;white-space:nowrap}}
.pill .idx{{width:68px;height:68px;border-radius:34px;display:grid;place-items:center;font:700 28px/1 Inter}}
.pill.solid{{background:linear-gradient(90deg,{TEAL_D},{TEAL_L});color:{NAVY}}}
.pill.solid .idx{{background:rgba(1,15,35,.18)}}
.pill.outline{{border:2px solid rgba(248,250,252,.55);background:rgba(15,23,42,.55)}}
.pill.outline .idx{{background:rgba(0,204,172,.18);color:{TEAL_L}}}
"""


def uicard(card_x: int = CARD_X, card_y: int = CARD_Y, card_w: int = CARD_W, card_h: int = CARD_H) -> str:
    """Floating real-UI card: stage (perspective), label pill, card, camera layer, rim light, cursor, chips."""
    return f"""/* UI card */
.stage{{position:absolute;inset:0;perspective:1800px;transform-origin:50% 42%}}
.label{{position:absolute;left:{card_x}px;top:244px;height:60px;padding:0 26px 0 20px;border-radius:30px;display:flex;align-items:center;gap:14px;
  background:rgba(15,23,42,.8);border:1px solid rgba(0,204,172,.45);font:600 32px/1 Inter;letter-spacing:-.01em;opacity:0}}
.label i{{width:12px;height:12px;border-radius:6px;background:{TEAL_L};box-shadow:0 0 12px {TEAL_L}}}
.uicard{{position:absolute;left:{card_x}px;top:{card_y}px;width:{card_w}px;height:{card_h}px;border-radius:30px;overflow:hidden;background:#f4f4f4;
  box-shadow:0 0 0 1px rgba(248,250,252,.10),0 50px 100px -24px rgba(0,0,0,.7),0 0 90px 8px rgba(0,183,159,.18);transform-style:preserve-3d}}
.cam{{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0}}
.st{{position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0}}
.rim{{position:absolute;inset:0;border-radius:30px;padding:2px;pointer-events:none;opacity:0;
  background:conic-gradient(from var(--a),transparent 0 70%,{TEAL_L} 80%,{TEAL_PALE} 83%,transparent 90%);
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}}
.cursor{{position:absolute;left:0;top:0;width:22px;height:22px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.35))}}
.cursor svg{{display:block;transform-origin:3px 2px}}
.ring{{position:absolute;left:-14px;top:-15px;width:34px;height:34px;border-radius:50%;border:3px solid {TEAL};opacity:0}}
.chips{{position:absolute;left:120px;right:120px;top:1318px;display:flex;justify-content:center;gap:22px}}
.chip{{height:76px;padding:0 34px;border-radius:38px;display:inline-flex;align-items:center;font:600 36px/1 Inter;
  background:rgba(0,183,159,.16);border:2px solid {TEAL_L};opacity:0}}
"""


def glass() -> str:
    """Glass stat card (big word built letter by letter, sub lines, check badge)."""
    return f"""/* glass card */
.glass{{position:absolute;left:150px;top:600px;width:780px;height:470px;border-radius:34px;background:rgba(15,23,42,.72);
  border:1px solid rgba(248,250,252,.10);box-shadow:0 50px 100px -24px rgba(0,0,0,.7),0 0 90px 10px rgba(0,183,159,.18);padding:70px 60px}}
.onet{{font:900 150px/1 Inter;letter-spacing:-.04em}}
.ol{{display:inline-block;opacity:0}}
.ol.star{{color:{TEAL_L}}}
.cb{{font:600 58px/1.1 Inter;letter-spacing:-.02em;margin-top:26px;opacity:0}}
.cbs{{font:500 34px/1.2 Inter;color:rgba(248,250,252,.62);margin-top:18px;opacity:0}}
.badge{{position:absolute;right:46px;top:46px;width:84px;height:84px;border-radius:42px;background:linear-gradient(180deg,{TEAL_D},{TEAL_L});display:grid;place-items:center;opacity:0}}
"""


def captions() -> str:
    """Static 2-4 word captions: bottom edge at 1920-290 = 1630 (clear of the 250 px bottom safe zone)."""
    return f"""/* captions */
.cap{{display:flex;justify-content:center;align-items:flex-end;padding:0 130px 290px 130px;pointer-events:none}}
.cap span{{font:650 58px/1.18 Inter;letter-spacing:-.01em;text-align:center;color:{INK};padding:14px 30px 16px;border-radius:20px;
  background:rgba(1,15,35,.58);text-shadow:0 2px 10px rgba(0,0,0,.45);max-width:820px}}
"""


def endcard() -> str:
    """End card: ground, light beam, horizon arc, logo, CTA line, url pill."""
    return f"""/* end card */
.ecground{{position:absolute;inset:0;background:radial-gradient(110% 70% at 50% 42%,{NAVY_GLOW} 0%,{NAVY} 60%)}}
.beam{{position:absolute;left:410px;top:220px;width:260px;height:1280px;transform-origin:50% 100%;
  background:linear-gradient(180deg,rgba(0,204,172,0),rgba(0,204,172,.35) 55%,rgba(0,204,172,0));filter:blur(30px);opacity:0}}
.horizon{{position:absolute;left:-300px;top:1230px;width:1680px;height:900px;border-radius:50%;
  border-top:3px solid rgba(0,204,172,.55);box-shadow:0 -30px 80px -10px rgba(0,204,172,.35);opacity:0}}
.eclock{{position:absolute;left:120px;right:120px;top:660px;text-align:center;transform-origin:50% 30%}}
.eclogo{{width:640px;display:block;margin:0 auto}}
.ecline{{font:600 54px/1.15 Inter;letter-spacing:-.02em;margin-top:70px}}
.ew{{display:inline-block;opacity:0}}
.ecpill{{display:inline-flex;gap:16px;align-items:center;margin-top:44px;height:92px;padding:0 40px;border-radius:46px;
  border:2px solid {TEAL_L};box-shadow:0 0 30px rgba(0,204,172,.35);font:600 40px/1 Inter;opacity:0}}
.ecpill .url{{font-weight:800;color:{TEAL_L}}}
.ecpill .dot{{opacity:.6}}
"""


def kit_css(card_x: int = CARD_X) -> str:
    return "".join([base(), kinetic(), title(), pills(), uicard(card_x=card_x), glass(), captions(), endcard()])
