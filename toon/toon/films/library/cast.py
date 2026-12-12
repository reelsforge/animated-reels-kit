"""Supporting figures, each built from the hero's face at a different size.

    buyer(expr)     a department store buyer: sceptical, then impressed
    child(expr)     a child hugging a box, for the store
    crowd()         three shoppers as one group sprite, for a wide shot

They are deliberately plainer than the hero: one silhouette each, so a shot
reads at a glance who matters.
"""
from __future__ import annotations

from ...core import Sprite
from ...draw import svg
from . import hero
from . import style as S

BUYER_EXPR = {"sceptical": "flat", "impressed": "grin", "talking": "idea"}
CHILD_EXPR = {"wide": "idea", "happy": "grin", "shy": "worried"}


def buyer(expr: str = "sceptical") -> Sprite:
    e = BUYER_EXPR.get(expr, "flat")

    def draw(doc: svg.Doc) -> None:
        # a taller, narrower suit with a waistcoat
        doc.add(svg.path("M -210 60 L -222 -40 Q -214 -140 -140 -168 L -56 -186 "
                         "L 56 -186 L 140 -168 Q 214 -140 222 -40 L 210 60 Z",
                         fill="#2F3A44", stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.path("M -56 -186 Q 0 -150 56 -186 L 30 -160 Q 0 -136 -30 -160 Z",
                         fill=S.SHIRT, stroke=S.INK, sw=6))
        doc.add(svg.polygon([(-14, -170), (14, -170), (18, -84), (0, -64), (-18, -84)],
                            "#4A4A4A", stroke=S.INK, sw=5))
        doc.add(svg.path("M -56 -150 L -52 -238 Q 0 -262 52 -238 L 56 -150 Z",
                         fill=S.SKIN, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.circle(-4, -212, 6, S.CARD_DARK, stroke=S.INK, sw=3))   # a tie pin
        hero.face(doc, e, 1.0, cy=-420.0)
        # spectacles, so the buyer is not the hero
        for sx in (-1, 1):
            doc.add(svg.circle(sx * 62, -434, 44, "none", stroke=S.INK, sw=7))
        doc.add(svg.line(-18, -434, 18, -434, stroke=S.INK, sw=7))

    return Sprite(f"buyer:{expr}", draw, w=520, h=660)


def child(expr: str = "wide") -> Sprite:
    e = CHILD_EXPR.get(expr, "idea")

    def draw(doc: svg.Doc) -> None:
        S.shadow(doc, 0, 2, 110, 18)
        # legs and shoes
        for sx in (-1, 1):
            doc.add(svg.rect(sx * 40 - 26, -180, 52, 180, "#3E5A73",
                             stroke=S.INK, sw=S.OUTLINE))
            doc.add(svg.path(f"M {sx * 40 - 40} -10 Q {sx * 40 - 44} -30 {sx * 40 - 16} -32 "
                             f"L {sx * 40 + 28} -32 Q {sx * 40 + 46} -30 {sx * 40 + 44} -10 Z",
                             fill=S.INK))
        # jumper
        doc.add(svg.path("M -96 -180 L -104 -330 Q -108 -380 -70 -396 L 70 -396 "
                         "Q 108 -380 104 -330 L 96 -180 Z",
                         fill="#C9803A", stroke=S.INK, sw=S.OUTLINE))
        # arms hugging a box
        for sx in (-1, 1):
            doc.add(svg.path(svg.catmull([(sx * 96, -386), (sx * 128, -300), (sx * 70, -262)]),
                             stroke=S.INK, sw=44))
            doc.add(svg.path(svg.catmull([(sx * 96, -386), (sx * 128, -300), (sx * 70, -262)]),
                             stroke="#C9803A", sw=34))
            doc.add(svg.circle(sx * 58, -258, 20, S.SKIN, stroke=S.INK, sw=6))
        doc.add(svg.rect(-66, -320, 132, 110, S.CARD_DARK, rx=6, stroke=S.INK, sw=8))
        doc.add(svg.rect(-66, -320, 132, 18, "#B99A6C"))
        doc.add(svg.rect(-30, -450, 60, 54, S.SKIN, stroke=S.INK, sw=S.OUTLINE))
        hero.face(doc, e, 0.62, cy=-510.0)

    return Sprite(f"child:{expr}", draw, w=300, h=600)


def crowd() -> Sprite:
    """Three shoppers as one silhouette, for a wide shot only."""
    def draw(doc: svg.Doc) -> None:
        for i, (x, col, sc) in enumerate([(-260, "#4A5B57", 0.9), (0, "#6B4A6E", 1.0),
                                          (250, "#7A5A3A", 0.95)]):
            doc.add(svg.ellipse(x, -540 * sc, 62, 70, S.SKIN, stroke=S.INK, sw=7))
            doc.add(svg.path(f"M {x - 78} 0 L {x - 78} {-420 * sc} Q {x - 70} {-470 * sc} "
                             f"{x} {-470 * sc} Q {x + 70} {-470 * sc} {x + 78} {-420 * sc} "
                             f"L {x + 78} 0 Z", fill=col, stroke=S.INK, sw=8))
    return Sprite("crowd", draw, w=700, h=620)


PROOF = [("sceptical", buyer("sceptical")), ("impressed", buyer("impressed")),
         ("child wide", child("wide")), ("child happy", child("happy")),
         ("crowd", crowd())]
