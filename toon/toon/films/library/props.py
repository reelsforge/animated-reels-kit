"""Props, all drawn from code.

Public API: the functions at the bottom return Sprites anchored on the surface
they stand on (origin at the contact point, the drawing extends upward), so a
prop dropped into a scene at a set's anchor line sits on that surface.

    spring(pose)          the hero object: a coil spring
    box(), open_box()     a plain carton
    stairs(n)             a flight of steps
    sign(text), tag(text) a price card on a stand, a paper tag
    year_card("1943")     a big number card
    newspaper(head)       a folded paper with a masthead
    order_form(), stamp() a form and a rubber stamp
    banknote(), coin()
    clipboard(), booklet()
    tick(), gold_star()
    ship_plate()          a riveted steel plate
    end_card(l1, l2)      the closing card
    label_plate(text)     a small engraved plate
"""
from __future__ import annotations

import math

from ...core import Sprite
from ...draw import svg
from . import style as S


# --------------------------------------------------------------------------
# the spring
# --------------------------------------------------------------------------

def _coil(doc: svg.Doc, cy: float, rx: float, ry: float, rot: float = 0.0,
          tube: float = 15.0, shade: bool = True) -> None:
    """One turn of the spring: a steel tube with an ink edge, seen almost edge on.

    An ink ellipse with a steel ellipse of the same size on top of it, so the
    visible band is the tube's thickness. That reads as wire at 1080p, where a
    single stroke reads as a scribble.
    """
    t = f"translate(0 {svg.num(cy)})"
    if rot:
        t += f" rotate({svg.num(rot)})"
    sub = [svg.ellipse(0, 0, rx, ry, "none", stroke=S.INK, sw=tube + 9)]
    sub.append(svg.ellipse(0, 0, rx, ry, "none", stroke=S.STEEL, sw=tube))
    if shade:
        sub.append(svg.path(f"M {-rx * 0.92} {ry * 0.30} Q {-rx * 0.4} {ry * 1.0} {rx * 0.35} {ry * 0.86}",
                            stroke=S.STEEL_LIGHT, sw=tube * 0.42, opacity=0.85))
    doc.add(svg.group(sub, transform=t))


def spring(pose: str = "coil") -> Sprite:
    """A coil spring. coil = standing compressed, walk = stretched down a step,
    stretch = held long between two hands."""
    if pose == "coil":
        def draw(doc: svg.Doc) -> None:
            S.shadow(doc, 0, 4, 120, 16)
            for i in range(11):
                _coil(doc, -8 - i * 22, 104, 34)
        return Sprite("spring:coil", draw, w=220, h=250)

    if pose == "walk":
        def draw(doc: svg.Doc) -> None:
            # the slinky mid-step: coils following a shallow arc, ends lower
            n = 14
            for i in range(n):
                u = i / (n - 1)
                x = -150 + 300 * u
                y = -150 + 120 * (u - 0.5) ** 2 * 4 - 40 * math.sin(math.pi * u)
                _coil(doc, y, 96, 30, rot=-16 * math.cos(math.pi * u))
        return Sprite("spring:walk", draw, w=340, h=260)

    def draw(doc: svg.Doc) -> None:          # stretch
        for i in range(12):
            _coil(doc, -12 - i * 26, 92, 28)
    return Sprite("spring:stretch", draw, w=200, h=330)


# --------------------------------------------------------------------------
# boxes, stairs, paper
# --------------------------------------------------------------------------

def box(label: str = "") -> Sprite:
    def draw(doc: svg.Doc) -> None:
        S.shadow(doc, 0, 4, 150, 24)
        doc.add(svg.polygon([(-136, 0), (136, 0), (136, -196), (-136, -196)],
                            S.CARD_DARK, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.polygon([(-136, -196), (0, -248), (136, -196), (0, -150)],
                            "#E8CFA4", stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.rect(-136, -112, 272, 18, "#B99A6C"))
        if label:
            doc.add(svg.text(0, -50, label.upper(), 34, "sans-serif", fill=S.INK))
    return Sprite("box", draw, w=300, h=270)


def stairs(n: int = 3, width: float = 300.0, rise: float = 100.0, run: float = 190.0) -> Sprite:
    """A flight of steps climbing to the right, anchored at the bottom-left corner.

    Riser faces face the camera and the treads are a parallelogram going back
    and right, which is what makes it read as stairs rather than a stack.
    """
    depth_x, depth_y = 78.0, -46.0

    def draw(doc: svg.Doc) -> None:
        for i in range(n):
            x = i * run
            y = -i * rise
            doc.add(svg.polygon([(x, y - rise), (x + run, y - rise),
                                 (x + run + depth_x, y - rise + depth_y),
                                 (x + depth_x, y - rise + depth_y)],
                                "#D6C6A8", stroke=S.INK, sw=8))
            doc.add(svg.polygon([(x, y), (x + run, y), (x + run, y - rise), (x, y - rise)],
                                "#BFAE8E", stroke=S.INK, sw=8))
        doc.add(svg.polygon([(0, 0), (n * run, -(n - 1) * rise),
                             (n * run, -(n - 1) * rise + 34), (0, 34)],
                            "#A89473", stroke=S.INK, sw=8))
    return Sprite("stairs", draw, w=n * run + depth_x + 40, h=(n - 1) * rise + 120)


def year_card(text: str) -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(-250, -150, 500, 150, S.CARD, rx=14, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.text(0, -44, text, 108, "sans-serif", fill=S.INK, spacing=6))
    return Sprite(f"year:{text}", draw, w=520, h=180)


def sign(text: str, sub: str = "", w: float = 360.0) -> Sprite:
    """A card on a stick, standing on the floor."""
    h = 200.0

    def draw(doc: svg.Doc) -> None:
        S.shadow(doc, 0, 4, w * 0.4, 14)
        doc.add(svg.rect(-12, -120, 24, 120, S.WOOD_DARK, stroke=S.INK, sw=7))
        doc.add(svg.rect(-w / 2, -120 - h, w, h, S.CARD, rx=12, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.rect(-w / 2 + 14, -120 - h + 14, w - 28, h - 28, "none",
                         rx=8, stroke=S.CARD_DARK, sw=5))
        doc.add(svg.text(0, -120 - h + (78 if sub else 96), text, 62, "sans-serif",
                         fill=S.INK))
        if sub:
            doc.add(svg.text(0, -120 - h + 138, sub, 34, "sans-serif", fill=S.INK_SOFT))
    return Sprite(f"sign:{text}", draw, w=w + 40, h=h + 140)


def tag(text: str) -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.path("M -70 -30 L 60 -30 L 84 0 L 60 30 L -70 30 Z",
                         fill=S.PAPER, stroke=S.INK, sw=8))
        doc.add(svg.circle(-58, 0, 7, S.PAPER, stroke=S.INK, sw=5))
        doc.add(svg.text(6, 12, text, 38, "sans-serif", fill=S.INK))
    return Sprite(f"tag:{text}", draw, w=170, h=80)


def newspaper(head: str, sub: str = "") -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(-260, -340, 520, 340, S.NEWSPRINT, rx=6, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.line(-240, -286, 240, -286, stroke=S.INK, sw=5))
        doc.add(svg.text(0, -300, "THE DAILY HERALD", 34, "serif", fill=S.INK, spacing=2))
        doc.add(svg.line(-240, -276, 240, -276, stroke=S.INK, sw=3))
        words = head.upper().split()
        lines, cur = [], ""
        for w in words:
            if len(cur) + len(w) + 1 > 15:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        widest = max(len(l) for l in lines[:3])
        size = min(56.0, 400.0 / max(widest, 1) / 0.66)
        for i, line in enumerate(lines[:3]):
            doc.add(svg.text(0, -220 + i * 62, line, size, "serif", fill=S.INK))
        if sub:
            doc.add(svg.text(0, -220 + len(lines[:3]) * 62, sub, 30, "serif", fill=S.INK_SOFT))
        # body columns
        for cx in (-170, 20):
            for i in range(6):
                doc.add(svg.rect(cx, -60 + i * 16, 150 - (i % 3) * 22, 7, "#B9B2A0"))
    return Sprite(f"news:{head}", draw, w=540, h=380)


def order_form(lines=4) -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(-170, -240, 340, 240, S.PAPER, rx=4, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.text(0, -196, "ORDER FORM", 30, "monospace", fill=S.INK, spacing=3))
        doc.add(svg.line(-140, -178, 140, -178, stroke=S.INK, sw=3))
        for i in range(lines):
            y = -150 + i * 42
            doc.add(svg.text(-150, y, f"{i+1}.", 24, "monospace", fill=S.INK_SOFT, anchor="start"))
            doc.add(svg.line(-120, y + 4, 140, y + 4, stroke="#9A9384", sw=3))
    return Sprite("order_form", draw, w=360, h=260)


def stamp() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(-70, -60, 140, 60, S.WOOD_DARK, rx=6, stroke=S.INK, sw=8))
        doc.add(svg.rect(-18, -180, 36, 130, "#6E6A63", stroke=S.INK, sw=7))
        doc.add(svg.rect(-62, -250, 124, 80, "#8A3A31", rx=10, stroke=S.INK, sw=8))
    return Sprite("stamp", draw, w=160, h=270)


def banknote() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(-110, -56, 220, 56, "#8FA97E", rx=4, stroke=S.INK, sw=6))
        doc.add(svg.circle(0, -28, 18, "#C9D8BE", stroke=S.INK, sw=3))
        doc.add(svg.rect(-92, -44, 40, 10, "#C9D8BE"))
        doc.add(svg.rect(52, -44, 40, 10, "#C9D8BE"))
    return Sprite("banknote", draw, w=240, h=80)


def coin() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.ellipse(0, -8, 46, 16, S.STEEL_DARK, opacity=0.3))
        doc.add(svg.circle(0, -40, 42, "#D9B44A", stroke=S.INK, sw=7))
        doc.add(svg.circle(0, -40, 28, "none", stroke="#B08F32", sw=4))
        doc.add(svg.text(0, -30, "1", 34, "serif", fill="#8A6B22"))
    return Sprite("coin", draw, w=100, h=90)


def clipboard(text: str = "") -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(-150, -260, 300, 260, "#B08A5C", rx=8, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.rect(-126, -238, 252, 220, S.PAPER, rx=4, stroke=S.INK, sw=6))
        doc.add(svg.rect(-52, -276, 104, 34, S.STEEL_DARK, rx=8, stroke=S.INK, sw=7))
        for i in range(5):
            doc.add(svg.rect(-100, -206 + i * 38, 190 - (i % 3) * 30, 8, "#B9B2A0"))
        if text:
            doc.add(svg.text(0, -216, text.upper(), 26, "monospace", fill=S.INK))
    return Sprite("clipboard", draw, w=320, h=300)


def booklet(title: str = "MANUAL") -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(-100, -190, 200, 190, S.CARD, rx=4, stroke=S.INK, sw=8))
        doc.add(svg.rect(-100, -190, 26, 190, S.CARD_DARK, stroke=S.INK, sw=6))
        doc.add(svg.text(6, -100, title.upper(), 28, "monospace", fill=S.INK))
        doc.add(svg.line(-64, -60, 80, -60, stroke="#9A9384", sw=4))
        doc.add(svg.line(-64, -34, 80, -34, stroke="#9A9384", sw=4))
    return Sprite("booklet", draw, w=220, h=210)


def tick() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.path("M -46 0 L -10 38 L 52 -44", stroke=S.GREEN, sw=26, cap="round"))
    return Sprite("tick", draw, w=110, h=110)


def gold_star() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = 84 if i % 2 == 0 else 36
            pts.append((r * math.cos(a), r * math.sin(a)))
        doc.add(svg.polygon(pts, "#E8B21E", stroke=S.INK, sw=8))
    return Sprite("star", draw, w=190, h=190)


def ship_plate(text: str = "") -> Sprite:
    """A riveted steel plate: the thing the spring was invented for."""
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(-230, -300, 460, 300, S.STEEL, rx=10, stroke=S.INK, sw=S.OUTLINE))
        for i in range(3):
            for j in range(2):
                S.rivet(doc, -170 + i * 170, -60 - j * 190, 9)
        doc.add(svg.rect(-230, -170, 460, 26, S.STEEL_DARK, opacity=0.55))
        doc.add(svg.rect(-230, -20, 460, 20, S.STEEL_DARK, opacity=0.35))
        if text:
            doc.add(svg.text(0, -108, text, 30, "monospace", fill=S.INK_SOFT))
    return Sprite("ship_plate", draw, w=480, h=320)


def end_card(line1: str, line2: str) -> Sprite:
    """Two short lines, fitted to the frame width.

    Text with a fill and a stroke on the same element paints the stroke over the
    fill and eats the letterforms, so each line is drawn as a stroke pass and
    then a fill pass, and both are sized to fit inside 940 units.
    """
    def fit(text: str, size: float, factor: float = 0.60) -> float:
        widest = len(text) * size * factor
        return size * min(1.0, 900.0 / max(widest, 1))

    def draw(doc: svg.Doc) -> None:
        s1 = fit(line1.upper(), 84)
        s2 = fit(line2.upper(), 62)
        doc.add(svg.outlined_text(0, -120, line1.upper(), s1, "sans-serif",
                                  fill=S.ACCENT, outline=S.INK, width=9))
        doc.add(svg.outlined_text(0, -20, line2.upper(), s2, "sans-serif",
                                  fill=S.PAPER, outline=S.INK, width=7))
    return Sprite("end_card", draw, w=980, h=220)


PROOF = [("spring coil", spring("coil")), ("spring walk", spring("walk")),
         ("box", box("SLINKY")), ("stairs", stairs(3)),
         ("sign", sign("$1", "each")), ("year", year_card("1943")),
         ("news", newspaper("Toy walks down stairs", "sales soar")),
         ("form", order_form()), ("stamp", stamp()), ("note", banknote()),
         ("coin", coin()), ("clipboard", clipboard("GIMBELS")),
         ("booklet", booklet()), ("tick", tick()), ("star", gold_star()),
         ("plate", ship_plate("USS HULL")), ("end card", end_card("Your product is the spring.", "Your brand is the story."))]
