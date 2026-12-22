"""Map source-video times to the final cut through the presenter EDL (work/<slug>/build/edl.json).

Author cue times as the second the presenter SAYS the word in the camera file; when the voice is
re-trimmed the graphics follow automatically.

    edl = EDL.load("02_oma")
    edl.at("s03", 19.06)   # source second 19.06 inside segment s03 -> final-cut second
    edl.src(117.30)        # source second -> final cut (finds the kept segment; clamps into trimmed gaps)
    edl.start("s05"), edl.end("s05"), edl.total
"""
from __future__ import annotations

import json
from pathlib import Path


class EDL:
    def __init__(self, data: dict):
        self.data = data
        self.segments = data["segments"]
        self.seg = {s["id"]: s for s in self.segments}
        self.total = round(data["total"], 3)

    @classmethod
    def load(cls, slug_or_path) -> "EDL":
        p = Path(slug_or_path)
        if not p.suffix:
            from reel import paths
            p = paths.work_dir(str(slug_or_path), "build") / "edl.json"
        return cls(json.loads(p.read_text(encoding="utf-8")))

    def at(self, sid: str, src: float) -> float:
        s = self.seg[sid]
        return round(s["start"] + src - s["src_in"], 3)

    def src(self, src: float) -> float:
        for s in self.segments:
            if s["src_in"] - 1e-6 <= src <= s["src_out"] + 1e-6:
                return round(s["start"] + src - s["src_in"], 3)
        best = min(self.segments, key=lambda s: min(abs(src - s["src_in"]), abs(src - s["src_out"])))
        return round(best["start"] + (0 if src < best["src_in"] else best["dur"]), 3)

    def start(self, sid: str) -> float:
        return self.seg[sid]["start"]

    def end(self, sid: str) -> float:
        s = self.seg[sid]
        return round(s["start"] + s["dur"], 3)


def load_words(slug: str) -> list[dict]:
    """work/<slug>/build/words.json: [{"w", "s", "e", "seg"?}] on the final cut."""
    from reel import paths
    return json.loads((paths.work_dir(slug, "build") / "words.json").read_text(encoding="utf-8"))
