"""Shared plumbing for this film: shot frames from the timings, and the ramp.

R maps a shot id to its frame range, EV an event id to its frame, and wf finds
the frame a word is spoken on. The picture is cut to these, so a change to the
script moves the shots without touching the staging code.

Do not edit: this file is the contract between the timing layer and the shots.
"""
from __future__ import annotations

import json
from pathlib import Path

from ...core import FPS, H, W, Camera, Caption, FilmDef, Scene, ShotDef, Sprite
from ...draw import svg
from ..library import style as S

_ROOT = Path(__file__).resolve().parents[4]
_T = json.loads((_ROOT / "films" / "slinky" / "timings.json").read_text())

R = {s["id"]: (s["start_frame"], s["end_frame"]) for s in _T["shots"]}
LINES = _T["lines"]
WORDS = _T["words"]
EV = _T["events"]
TOTAL = _T["total_frames"]


def wf(word: str, line: int | None = None) -> int:
    """The frame a word is spoken on. Matches the start of the word, not a substring."""
    for w in WORDS:
        if line is not None and w["line"] != line:
            continue
        if w["word"].strip().lower().startswith(word.lower()):
            return int(round(w["start"] * FPS))
    raise KeyError(f"no word {word!r} in line {line}")


def local(sid: str, i: int) -> int:
    """Frame i inside shot sid."""
    a, b = R[sid]
    return min(b - 1, a + i)


def shot(sid: str, build, caption_y: float | None = None, note: str = "") -> ShotDef:
    a, b = R[sid]
    return ShotDef(sid, a, b, build, caption_y=caption_y, note=note)


def ramp() -> Sprite:
    """The sloped board from the Gimbels demo: a plank on two legs."""
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.polygon([(-330, 0), (330, -150), (330, -110), (-330, 40)],
                            "#B08A5C", stroke=S.INK, sw=8))
        doc.add(svg.rect(-320, -10, 34, 130, S.WOOD_DARK, stroke=S.INK, sw=7))
        doc.add(svg.rect(286, -140, 34, 140, S.WOOD_DARK, stroke=S.INK, sw=7))
        for i in range(5):
            doc.add(svg.line(-280 + i * 130, 20 - i * 26, -280 + i * 130, 66 - i * 26,
                             stroke=S.WOOD_DARK, sw=5, opacity=0.5))
    return Sprite("ramp", draw, w=700, h=200)


def on_ramp(u: float) -> tuple[float, float]:
    """A point on the board: u=0 at the top, u=1 at the foot."""
    x = 330 - 660 * u
    y = -150 + 190 * u
    return x, y
