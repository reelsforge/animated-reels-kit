"""House palette and the few drawing habits everything shares.

Flat fills, one ink colour, one light direction (from the upper left), a contact
shadow under anything standing on a surface. No gradients on characters: a
gradient is what makes a cartoon look like it was rendered rather than drawn.
"""
from __future__ import annotations

from ...draw import svg

INK = "#17130F"
INK_SOFT = "#2B231C"

SKIN = "#E7B489"
SKIN_SHADE = "#CE9463"
SKIN_LIGHT = "#F3C9A4"

HAIR = "#3A2A22"
HAIR_LIGHT = "#4E382C"

SHIRT = "#EDE7D8"
SHIRT_SHADE = "#D3CBB8"
JACKET = "#4C5F59"
JACKET_DARK = "#394844"
TIE = "#8C3B2E"

STEEL = "#C6CBD1"
STEEL_DARK = "#8B939C"
STEEL_LIGHT = "#E4E8EC"

CARD = "#F1E4C8"
CARD_DARK = "#D8C49C"
PAPER = "#F5F1E6"
NEWSPRINT = "#E8E2D2"

WOOD = "#8A5A3B"
WOOD_DARK = "#6B4229"
WALL = "#2F4858"
WALL_LIGHT = "#3C5A6B"

ACCENT = "#FFD400"
RED = "#B23A2E"
GREEN = "#3E7D5A"
BLUE = "#2E5F8A"

OUTLINE = 9.0


def shadow(doc: svg.Doc, cx=0.0, cy=0.0, rx=120.0, ry=22.0, alpha=0.22) -> None:
    """Contact shadow under a standing object."""
    doc.add(svg.ellipse(cx, cy, rx, ry, f"#000000{int(alpha*255):02x}"))


def card(doc: svg.Doc, x, y, w, h, fill=CARD, sw=OUTLINE, rx=10) -> None:
    doc.add(svg.rect(x, y, w, h, fill, rx=rx, stroke=INK, sw=sw))


def rivet(doc: svg.Doc, x, y, r=7) -> None:
    doc.add(svg.circle(x, y, r, STEEL_DARK, stroke=INK, sw=3))


def stipple(doc: svg.Doc, x, y, w, h, n=40, colour=INK, alpha=0.10, seed=1) -> None:
    """A few dots for texture: cheaper than a pattern and it reads at 1080p."""
    import random
    rnd = random.Random(seed)
    for _ in range(n):
        px = x + rnd.random() * w
        py = y + rnd.random() * h
        doc.add(svg.circle(px, py, rnd.uniform(1.5, 3.5), colour, opacity=alpha))
