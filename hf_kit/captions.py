"""Static 2-4 word captions (no karaoke). Bottom edge at y 1630 (clear of the 250 px bottom safe zone),
centred, max 820 px wide, on a soft navy plate. Each caption is its own timed clip with an id (cap00, cap01...).

Three ways to get the groups:
    CAPS = [(0.00, 1.40, "Writing job descriptions is"), ...]           # hand-authored (a, b, text)
    CAPS = chained([(0.27, "How mature is"), (1.68, "your HR function really?"), (2.84, None)])
                                                                          # each ends where the next starts
    CAPS = from_words(edl, words, no_cap=[(t0, t1)])                    # automatic from words.json + edl text
    captions(r, CAPS)

Rules: 2-4 words, <= 28 characters per group, script spelling (fix Whisper), drop captions where a card
already shows the same words (no_cap), never over the face (the plate sits low; check snapshots).
"""
from __future__ import annotations

import difflib
import itertools
import re

from .brand import F


def captions(r, caps, z: int = 30) -> None:
    for i, (a, b, txt) in enumerate(caps):
        r.raw(f'<div id="cap{i:02d}" class="clip cap" data-start="{a:.3f}" data-duration="{b - a:.3f}" '
              f'style="z-index:{z}"><span>{txt}</span></div>')


def chained(points):
    """[(t, text_or_None)] -> [(a, b, text)]: each group runs until the next point; a None point is a hard stop."""
    out = []
    for (a, txt), (b, _) in zip(points, points[1:]):
        if txt:
            out.append((max(a, 0.0), b, txt))
    return out


def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", t.lower().replace("&amp;", "and"))


def _seg_tokens(s, words):
    """Script-spelled tokens of one EDL segment with times aligned to the transcribed words (gaps interpolated)."""
    toks = s["text"].replace("&", "&amp;").split()
    ws = [w for w in words if w.get("seg") == s["id"] and _norm(w["w"])]
    wn = [_norm(w["w"]) for w in ws]
    tn = [_norm(t) for t in toks]
    times = [None] * len(toks)
    for blk in difflib.SequenceMatcher(None, tn, wn, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (ws[blk.b + k]["s"], ws[blk.b + k]["e"])
    a0, a1 = s["start"], s["start"] + s["dur"]
    known = [(i, t) for i, t in enumerate(times) if t]
    for i in range(len(toks)):
        if times[i] is None:
            prv = max([k for k in known if k[0] < i], default=(-1, (a0, a0)), key=lambda k: k[0])
            nxt = min([k for k in known if k[0] > i], default=(len(toks), (a1, a1)), key=lambda k: k[0])
            span0, span1 = prv[1][1], nxt[1][0]
            n = nxt[0] - prv[0]
            f0, f1 = (i - prv[0]) / n, (i - prv[0] + 1) / n
            times[i] = (span0 + (span1 - span0) * f0 - 0.0, span0 + (span1 - span0) * f1)
    return list(zip(toks, times))


def from_words(edl, words, no_cap=(), fix=None, break_before=None, max_words=4, max_chars=28, lead=F(2), tail=0.6):
    """Automatic caption groups from the EDL's script text + words.json (needs "seg" on each word).

    Splits at punctuation, segment ends and break_before[seg] words; merges 1-word clauses into a neighbour;
    then cuts each clause into the fewest groups of <= max_words / <= max_chars, as even as possible.
    Each group starts `lead` before its first word and holds `tail` after its last (never past the next).
    no_cap: [(t0, t1)] spans where a card already shows the words (captions starting there are dropped).
    fix: {"OnePress": "One Press", "%": None} text replacements (None = leave as is).
    """
    fix = fix or {}
    break_before = break_before or {}
    total = edl.data["total"] if hasattr(edl, "data") else edl["total"]
    segments = edl.segments if hasattr(edl, "segments") else edl["segments"]
    clauses = []
    for s in segments:
        cur = []
        for tok, tm in _seg_tokens(s, words):
            if cur and tok in break_before.get(s["id"], []):
                clauses.append(cur)
                cur = []
            cur.append((tok, tm))
            if tok[-1] in ".,?!;":
                clauses.append(cur)
                cur = []
        if cur:
            clauses.append(cur)
    merged = []
    i = 0
    while i < len(clauses):
        c = clauses[i]
        if len(c) == 1 and c[0][0][-1] not in ".?!" and i + 1 < len(clauses):
            clauses[i + 1] = c + clauses[i + 1]
        elif len(c) == 1 and merged:
            merged[-1] = merged[-1] + c
        else:
            merged.append(c)
        i += 1
    out = []
    for c in merged:
        best = None
        for g in range(max(1, -(-len(c) // max_words)), len(c) + 1):
            for cuts in itertools.combinations(range(1, len(c)), g - 1):
                bnd = (0,) + cuts + (len(c),)
                parts = [c[bnd[k]:bnd[k + 1]] for k in range(g)]
                lens = [len(" ".join(t for t, _ in p)) for p in parts]
                if max(len(p) for p in parts) > max_words or max(lens) > max_chars:
                    continue
                score = max(lens) - min(lens) + 6 * sum(len(p) == 1 for p in parts)
                if best is None or score < best[0]:
                    best = (score, parts)
            if best:
                break
        for p in best[1]:
            out.append([p[0][1][0], p[-1][1][1], " ".join(t for t, _ in p)])
    for i, g in enumerate(out):
        g[0] = max(0.0, g[0] - lead)
        nxt = out[i + 1][0] - lead if i + 1 < len(out) else total
        g[1] = min(nxt, g[1] + tail)
    caps = []
    for a, b, txt in out:
        if any(x0 - 0.1 <= a + lead < x1 for x0, x1 in no_cap):
            continue
        for k, v in fix.items():
            txt = txt.replace(k, v) if v else txt
        caps.append((a, b, txt))
    return caps
