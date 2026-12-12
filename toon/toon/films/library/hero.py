"""The hero: a 1940s engineer, drawn as a bust and as a standing figure.

Public API:
    bust(expr)            -> Sprite anchored at the base of the neck (0,0)
    figure(pose, expr)    -> Sprite anchored between the feet (0,0)
    EXPRESSIONS, POSES

There is exactly one face. Every expression changes the eyes, the brows and the
mouth and nothing else, and the standing figure draws the same face at a
smaller size. That is what makes a swap read as one person acting rather than
six different people.

Face geometry, in face-local units with the face centred on (0,0):
    the skull is an egg 300 wide by 370 tall, the eyes sit on the horizontal
    centre line, the mouth sits at +110, and the hair covers everything above
    -110. Everything below is measured from that.
"""
from __future__ import annotations

from ...core import Sprite
from ...draw import svg
from . import style as S

EXPRESSIONS = ("tired", "idea", "grin", "blink", "worried", "proud", "flat")
POSES = ("stand", "hold", "look_down", "point")

RX, RY = 150.0, 186.0
EYE_Y, EYE_DX = -14.0, 62.0
MOUTH_Y = 112.0
NOSE_Y = 52.0


# --------------------------------------------------------------------------
# the face
# --------------------------------------------------------------------------

def _skull(doc: svg.Doc) -> None:
    doc.add(svg.path(svg.catmull([
        (0, -RY),
        (RX * 0.72, -RY * 0.94),
        (RX * 1.0, -RY * 0.35),
        (RX * 0.93, RY * 0.22),
        (RX * 0.60, RY * 0.72),
        (0, RY * 0.96),
        (-RX * 0.60, RY * 0.72),
        (-RX * 0.93, RY * 0.22),
        (-RX * 1.0, -RY * 0.35),
        (-RX * 0.72, -RY * 0.94),
    ], closed=True), fill=S.SKIN, stroke=S.INK, sw=S.OUTLINE))
    # flat shadow down the right side: one light, from the upper left
    doc.add(svg.path(svg.catmull([
        (RX * 0.30, -RY * 0.92),
        (RX * 0.92, -RY * 0.30),
        (RX * 0.86, RY * 0.26),
        (RX * 0.56, RY * 0.70),
        (RX * 0.40, RY * 0.10),
        (RX * 0.34, -RY * 0.40),
    ], closed=True), fill=S.SKIN_SHADE, opacity=0.45))
    # ears
    for sx in (-1, 1):
        doc.add(svg.path(svg.catmull([(sx * (RX - 18), -30), (sx * (RX + 12), -22),
                                      (sx * (RX + 16), 18), (sx * (RX - 12), 40),
                                      (sx * (RX - 22), 4)], closed=True),
                         fill=S.SKIN, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.path(f"M {sx * (RX - 2)} -12 Q {sx * (RX + 8)} 8 {sx * (RX - 4)} 26",
                         stroke=S.SKIN_SHADE, sw=5))


def _hair(doc: svg.Doc) -> None:
    doc.add(svg.path(svg.catmull([
        (-RX * 1.03, -RY * 0.10),
        (-RX * 1.04, -RY * 0.72),
        (-RX * 0.40, -RY * 1.06),
        (RX * 0.36, -RY * 1.05),
        (RX * 1.02, -RY * 0.66),
        (RX * 1.0, -RY * 0.12),
        (RX * 0.74, -RY * 0.40),
        (RX * 0.30, -RY * 0.56),
        (-RX * 0.30, -RY * 0.52),
        (-RX * 0.74, -RY * 0.36),
    ], closed=True), fill=S.HAIR, stroke=S.INK, sw=S.OUTLINE))
    doc.add(svg.path(svg.catmull([(-RX * 0.20, -RY * 0.96), (-RX * 0.02, -RY * 0.66),
                                  (-RX * 0.12, -RY * 0.40)]), stroke=S.HAIR_LIGHT, sw=7))
    doc.add(svg.path(svg.catmull([(RX * 0.34, -RY * 0.94), (RX * 0.52, -RY * 0.62),
                                  (RX * 0.42, -RY * 0.40)]), stroke=S.HAIR_LIGHT, sw=6,
                     opacity=0.65))


def _brow(doc: svg.Doc, sx: int, lift: float, tilt: float) -> None:
    y = EYE_Y - 62 - lift
    doc.add(svg.path(svg.catmull([(sx * 26, y + tilt), (sx * 66, y - 7),
                                  (sx * 104, y - tilt * 0.6)]),
                     stroke=S.HAIR, sw=15))


def _eye(doc: svg.Doc, sx: int, expr: str) -> None:
    cx = sx * EYE_DX
    if expr == "blink":
        doc.add(svg.path(f"M {cx - 34} {EYE_Y} Q {cx} {EYE_Y + 18} {cx + 34} {EYE_Y}",
                         stroke=S.INK, sw=11))
        return
    h = {"tired": 20.0, "idea": 34.0, "grin": 26.0, "worried": 33.0,
         "proud": 24.0, "flat": 26.0}[expr]
    doc.add(svg.ellipse(cx, EYE_Y, 34, h, "#FCF8F1", stroke=S.INK, sw=6))
    pr = 12.0 if expr != "idea" else 9.0
    px = cx + (-5 if expr == "worried" else 5)
    doc.add(svg.circle(px, EYE_Y + 3, pr, S.INK))
    if expr in ("idea", "proud", "grin"):
        doc.add(svg.circle(px + 4, EYE_Y - 4, 3.5, "#FFFFFF", opacity=0.95))
    if expr == "tired":
        doc.add(svg.path(f"M {cx - 35} {EYE_Y - 6} Q {cx} {EYE_Y + 26} {cx + 35} {EYE_Y - 10} "
                         f"Q {cx} {EYE_Y - 6} {cx - 35} {EYE_Y - 6} Z",
                         fill=S.SKIN, stroke=S.INK, sw=6))
        doc.add(svg.path(f"M {cx - 30} {EYE_Y - 12} Q {cx} {EYE_Y - 26} {cx + 30} {EYE_Y - 14}",
                         stroke=S.INK, sw=5, opacity=0.45))


def _nose(doc: svg.Doc) -> None:
    doc.add(svg.path(svg.catmull([(-4, EYE_Y + 26), (-26, NOSE_Y + 8), (2, NOSE_Y + 18),
                                  (26, NOSE_Y + 2)]), stroke=S.INK, sw=8))
    doc.add(svg.ellipse(0, NOSE_Y + 22, 10, 6, S.SKIN_SHADE, opacity=0.75))


def _mouth(doc: svg.Doc, expr: str) -> None:
    y = MOUTH_Y
    if expr == "grin":
        doc.add(svg.path(f"M -72 {y - 12} Q 0 {y + 74} 72 {y - 12} Q 0 {y + 6} -72 {y - 12} Z",
                         fill=S.INK, stroke=S.INK, sw=5))
        doc.add(svg.path(f"M -60 {y - 4} Q 0 {y + 46} 60 {y - 4} Q 0 {y + 12} -60 {y - 4} Z",
                         fill="#FBF6EC"))
        doc.add(svg.path(f"M -72 {y - 12} Q 0 {y + 6} 72 {y - 12}", stroke=S.INK, sw=9))
        return
    if expr == "idea":
        doc.add(svg.ellipse(0, y + 14, 26, 20, S.INK))
        doc.add(svg.ellipse(0, y + 22, 16, 8, "#8C3B3B", opacity=0.85))
        return
    if expr == "worried":
        doc.add(svg.path(f"M -48 {y + 18} Q 0 {y - 16} 48 {y + 18}", stroke=S.INK, sw=11))
        return
    if expr == "proud":
        doc.add(svg.path(f"M -56 {y - 4} Q 0 {y + 32} 56 {y - 4}", stroke=S.INK, sw=11))
        return
    if expr == "tired":
        doc.add(svg.path(f"M -46 {y + 10} Q 0 {y + 2} 46 {y + 10}", stroke=S.INK, sw=11))
        return
    if expr == "flat":
        doc.add(svg.path(f"M -44 {y + 4} L 44 {y + 4}", stroke=S.INK, sw=10))
        return
    doc.add(svg.path(f"M -48 {y} Q 0 {y + 26} 48 {y}", stroke=S.INK, sw=10))


def face(doc: svg.Doc, expr: str, s: float = 1.0, cy: float = -430.0,
         turn: float = 0.0) -> None:
    """Draw the face at scale s centred at (0, cy). `turn` tilts the head."""
    if expr not in EXPRESSIONS:
        raise ValueError(f"unknown expression {expr!r}; known: {EXPRESSIONS}")
    sub = svg.Doc(1080, 1920)
    _skull(sub)
    _hair(sub)
    lifts = {"tired": -2.0, "idea": 16.0, "grin": 8.0, "blink": 3.0,
             "worried": 13.0, "proud": 5.0, "flat": 0.0}
    tilts = {"tired": 9.0, "idea": -5.0, "grin": -3.0, "blink": 5.0,
             "worried": -13.0, "proud": -2.0, "flat": 2.0}
    for sx in (-1, 1):
        _brow(sub, sx, lifts[expr], tilts[expr] * (1 if sx > 0 else -1))
        _eye(sub, sx, expr)
    _nose(sub)
    _mouth(sub, expr)
    t = f"translate(0 {svg.num(cy)})"
    if turn:
        t += f" rotate({svg.num(turn)})"
    t += f" scale({svg.num(s)})"
    doc.add(svg.group(sub._body, transform=t))


# --------------------------------------------------------------------------
# bust
# --------------------------------------------------------------------------

def _shoulders(doc: svg.Doc) -> None:
    # jacket: a rounded trapezoid, not a pillow
    # The body runs well past the bottom of frame: a bust must never show a
    # cut edge, and the camera is allowed to push in on it.
    doc.add(svg.path(
        "M -268 620 L -268 -60 Q -258 -132 -170 -156 L -60 -176 "
        "Q 0 -186 60 -176 L 170 -156 Q 258 -132 268 -60 L 268 620 Z",
        fill=S.JACKET, stroke=S.INK, sw=0))
    # shirt opening
    doc.add(svg.path("M -74 -172 Q 0 -140 74 -172 L 44 -150 Q 0 -120 -44 -150 Z",
                     fill=S.SHIRT, stroke=S.INK, sw=6))
    # collar wings
    for sx in (-1, 1):
        doc.add(svg.polygon([(sx * 12, -186), (sx * 78, -172), (sx * 40, -126),
                             (sx * 6, -150)], S.SHIRT, stroke=S.INK, sw=6))
    # tie
    doc.add(svg.polygon([(-19, -158), (19, -158), (26, -56), (0, -26), (-26, -56)],
                        S.TIE, stroke=S.INK, sw=6))
    doc.add(svg.polygon([(-19, -166), (19, -166), (14, -146), (-14, -146)],
                        S.TIE, stroke=S.INK, sw=5))
    # lapels
    for sx in (-1, 1):
        doc.add(svg.path(svg.catmull([(sx * 74, -176), (sx * 140, -128),
                                      (sx * 104, -26), (sx * 58, -104)]),
                         fill=S.JACKET_DARK, stroke=S.INK, sw=7))
    doc.add(svg.circle(-2, -74, 7, S.CARD_DARK, stroke=S.INK, sw=3))


def bust(expr: str = "tired") -> Sprite:
    """Head and shoulders, anchored at the base of the neck."""
    if expr not in EXPRESSIONS:
        raise ValueError(f"unknown expression {expr!r}; known: {EXPRESSIONS}")

    def draw(doc: svg.Doc) -> None:
        # A short neck: only the sliver between the collar and the jaw shows,
        # and it is drawn first so the shirt sits in front of it.
        doc.add(svg.path("M -56 -150 L -52 -238 Q 0 -262 52 -238 L 56 -150 Z",
                         fill=S.SKIN, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.path("M 8 -244 Q 44 -232 52 -206 L 52 -150 L 8 -150 Z",
                         fill=S.SKIN_SHADE, opacity=0.6))
        _shoulders(doc)
        face(doc, expr, 1.0, cy=-420.0)

    return Sprite(f"hero:{expr}", draw, w=560, h=660)


# --------------------------------------------------------------------------
# standing figure
# --------------------------------------------------------------------------

def _sleeve(doc: svg.Doc, pts, width=46.0) -> None:
    doc.add(svg.path(svg.catmull(pts), stroke=S.JACKET_DARK, sw=width))
    doc.add(svg.path(svg.catmull(pts), stroke=S.INK, sw=width + 12, opacity=0.0))


def figure(pose: str = "stand", expr: str = "tired") -> Sprite:
    """Full figure, anchored between the feet. About 760 units tall."""
    if pose not in POSES:
        raise ValueError(f"unknown pose {pose!r}; known: {POSES}")

    def draw(doc: svg.Doc) -> None:
        S.shadow(doc, 0, 2, 132, 22)
        # legs
        for sx in (-1, 1):
            doc.add(svg.path(f"M {sx * 62 - 40} -330 L {sx * 62 - 40} -34 "
                             f"Q {sx * 62 - 40} -10 {sx * 62 - 16} -10 "
                             f"L {sx * 62 + 40} -10 Q {sx * 62 + 44} -10 {sx * 62 + 44} -34 "
                             f"L {sx * 62 + 44} -330 Z",
                             fill=S.JACKET_DARK, stroke=S.INK, sw=S.OUTLINE))
        # shoes
        for sx in (-1, 1):
            doc.add(svg.path(f"M {sx * 62 - 46} -12 Q {sx * 62 - 54} -34 {sx * 62 - 20} -36 "
                             f"L {sx * 62 + 34} -36 Q {sx * 62 + 58} -34 {sx * 62 + 56} -12 Z",
                             fill=S.INK))
        # torso
        doc.add(svg.path("M -104 -330 L -122 -470 Q -128 -520 -92 -546 L -46 -566 "
                         "L 46 -566 L 92 -546 Q 128 -520 122 -470 L 104 -330 Z",
                         fill=S.JACKET, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.path("M -44 -566 Q 0 -536 44 -566 L 30 -540 Q 0 -520 -30 -540 Z",
                         fill=S.SHIRT, stroke=S.INK, sw=5))
        doc.add(svg.polygon([(-11, -548), (11, -548), (16, -452), (0, -432), (-16, -452)],
                            S.TIE, stroke=S.INK, sw=5))
        # arms
        if pose == "hold":
            for sx in (-1, 1):
                doc.add(svg.path(svg.catmull([(sx * 112, -534), (sx * 168, -470),
                                              (sx * 150, -392), (sx * 74, -386)]),
                                 stroke=S.INK, sw=58))
                doc.add(svg.path(svg.catmull([(sx * 112, -534), (sx * 168, -470),
                                              (sx * 150, -392), (sx * 74, -386)]),
                                 stroke=S.JACKET_DARK, sw=46))
                doc.add(svg.circle(sx * 62, -384, 24, S.SKIN, stroke=S.INK, sw=7))
        elif pose == "point":
            doc.add(svg.path(svg.catmull([(-112, -534), (-166, -452), (-148, -364)]),
                             stroke=S.INK, sw=58))
            doc.add(svg.path(svg.catmull([(-112, -534), (-166, -452), (-148, -364)]),
                             stroke=S.JACKET_DARK, sw=46))
            doc.add(svg.path(svg.catmull([(112, -534), (196, -528), (286, -546)]),
                             stroke=S.INK, sw=58))
            doc.add(svg.path(svg.catmull([(112, -534), (196, -528), (286, -546)]),
                             stroke=S.JACKET_DARK, sw=46))
            doc.add(svg.circle(292, -548, 23, S.SKIN, stroke=S.INK, sw=7))
        elif pose == "look_down":
            for sx in (-1, 1):
                doc.add(svg.path(svg.catmull([(sx * 112, -534), (sx * 152, -450),
                                              (sx * 124, -364)]), stroke=S.INK, sw=58))
                doc.add(svg.path(svg.catmull([(sx * 112, -534), (sx * 152, -450),
                                              (sx * 124, -364)]), stroke=S.JACKET_DARK, sw=46))
                doc.add(svg.circle(sx * 122, -360, 22, S.SKIN, stroke=S.INK, sw=7))
        else:
            for sx in (-1, 1):
                doc.add(svg.path(svg.catmull([(sx * 112, -534), (sx * 152, -450),
                                              (sx * 130, -362)]), stroke=S.INK, sw=58))
                doc.add(svg.path(svg.catmull([(sx * 112, -534), (sx * 152, -450),
                                              (sx * 130, -362)]), stroke=S.JACKET_DARK, sw=46))
                doc.add(svg.circle(sx * 128, -358, 22, S.SKIN, stroke=S.INK, sw=7))
        # neck and head
        doc.add(svg.rect(-34, -612, 68, 60, S.SKIN_SHADE, stroke=S.INK, sw=S.OUTLINE))
        face(doc, expr, s=0.60, cy=-700.0, turn=9.0 if pose == "look_down" else 0.0)

    return Sprite(f"hero:{pose}:{expr}", draw, w=520, h=800)


PROOF = [(e, bust(e)) for e in EXPRESSIONS] + \
        [(f"{p}/{e}", figure(p, e)) for p in POSES for e in ("tired", "grin")]
