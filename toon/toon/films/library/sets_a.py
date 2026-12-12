"""Sets for the workshop and the store.

A set is placed in a scene as several sprites at different depths, so the
camera's parallax moves them at different rates: a back wall, a mid layer of
furniture, and a floor. `workshop(scene)` does that in one call.

    workshop(scene)   a shipyard office at night: porthole, blueprint, cabinet, lamp
    store(scene)      a department store: shelves, a glass case, a till, a sign
"""
from __future__ import annotations

from ...core import Scene, Sprite
from ...draw import svg
from . import style as S

ANCHOR_Y = 0.0            # world y of the floor line where actors stand


def _floor(doc: svg.Doc, near: str, far: str, plank: str, horizon: float = -520.0) -> None:
    """A floor plane with boards running to a vanishing point above it."""
    doc.add(svg.rect(-2400, horizon, 4800, 2400, near))
    for i in range(-9, 10):
        doc.add(svg.line(i * 110.0, horizon, i * 340.0, horizon + 1700,
                         stroke=plank, sw=5, opacity=0.65))
    for i in range(7):
        y = horizon + 40 + i * i * 16
        doc.add(svg.line(-2400, y, 2400, y, stroke=plank, sw=4, opacity=0.28))
    doc.add(svg.rect(-2400, horizon, 4800, 26, far))


def _wall(doc: svg.Doc, colour: str, panel: str, horizon: float = -520.0) -> None:
    doc.add(svg.rect(-2400, -2200, 4800, 1700, colour))
    for i in range(-6, 7):
        doc.add(svg.rect(i * 300 - 140, -2160, 280, 1640, "none", stroke=panel, sw=6))
    doc.add(svg.rect(-2400, horizon - 60, 4800, 60, panel))


def _workshop_back() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        _wall(doc, "#2A3B47", "#20303A")
        doc.add(svg.circle(-560, -1180, 190, "#15222B", stroke=S.STEEL_DARK, sw=22))
        doc.add(svg.circle(-560, -1180, 190, "none", stroke=S.STEEL, sw=10))
        for dx, dy in ((-70, 40), (40, -50), (110, 90), (-20, -110)):
            doc.add(svg.circle(-560 + dx, -1180 + dy, 7, "#FFD98A", opacity=0.85))
        doc.add(svg.rect(360, -1520, 520, 380, "#1E4C6E", rx=6, stroke="#0F2B3E", sw=8))
        for i in range(4):
            doc.add(svg.line(390, -1470 + i * 80, 850 - i * 30, -1470 + i * 80,
                             stroke="#8FC3DE", sw=4, opacity=0.8))
        doc.add(svg.circle(470, -1360, 46, "none", stroke="#8FC3DE", sw=5, opacity=0.8))
        for x in (360, 880):
            doc.add(svg.circle(x, -1520, 12, S.STEEL, stroke=S.INK, sw=5))
    return Sprite("workshop_back", draw, w=3000, h=1800)


def _workshop_mid() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(560, -640, 420, 640, "#3D4A46", rx=8, stroke=S.INK, sw=S.OUTLINE))
        for i in range(3):
            doc.add(svg.rect(580, -600 + i * 200, 380, 180, "#46534E", rx=6,
                             stroke=S.INK, sw=6))
            doc.add(svg.rect(700, -520 + i * 200, 140, 16, S.STEEL_DARK, rx=8))
        doc.add(svg.rect(-620, -700, 760, 44, "#6B4A31", stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.rect(-600, -660, 40, 660, "#5A3D28", stroke=S.INK, sw=8))
        doc.add(svg.rect(-60, -660, 40, 660, "#5A3D28", stroke=S.INK, sw=8))
        doc.add(svg.rect(-560, -656, 460, 120, "#5A3D28", stroke=S.INK, sw=7))
        doc.add(svg.rect(-260, -700, 20, 180, S.STEEL_DARK, stroke=S.INK, sw=6))
        doc.add(svg.path("M -250 -880 L -120 -880 L -160 -760 L -290 -760 Z",
                         fill="#C9A227", stroke=S.INK, sw=8))
        doc.add(svg.ellipse(-205, -760, 70, 18, "#FFE6A8", opacity=0.9))
    return Sprite("workshop_mid", draw, w=1400, h=900)


def _workshop_floor() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        _floor(doc, "#5E4630", "#4A3624", "#3E2D1F")
    return Sprite("workshop_floor", draw, w=3000, h=1400)


def workshop(scene: Scene) -> Scene:
    scene.add("floor", 700.0, _workshop_floor(), x=0, y=0, scale=1.0)
    scene.add("wall", 900.0, _workshop_back(), x=0, y=0, scale=1.0)
    scene.add("furniture", 520.0, _workshop_mid(), x=0, y=0, scale=1.0)
    scene.background = "#1B262E"
    return scene


def _store_back() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        _wall(doc, "#6E4A3C", "#5A3A2E")
        for row in range(2):
            y = -1500 + row * 330
            doc.add(svg.rect(-1500, y, 1100, 22, S.WOOD_DARK, stroke=S.INK, sw=6))
            for i in range(5):
                w = 150 + (i % 3) * 40
                doc.add(svg.rect(-1460 + i * 210, y - 150, w, 150,
                                 ["#C9A227", "#B23A2E", "#3E7D5A", "#2E5F8A", "#C07A3A"][i],
                                 rx=6, stroke=S.INK, sw=6))
        doc.add(svg.rect(320, -1620, 760, 200, S.CARD, rx=10, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.text(700, -1490, "TOYS", 92, "sans-serif", fill=S.INK, spacing=10))
    return Sprite("store_back", draw, w=3000, h=1800)


def _store_mid() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        doc.add(svg.rect(-700, -560, 700, 500, "#9FB6BE", opacity=0.55,
                         stroke=S.STEEL_DARK, sw=10))
        doc.add(svg.rect(-700, -600, 700, 60, S.WOOD_DARK, stroke=S.INK, sw=8))
        doc.add(svg.line(-350, -560, -350, -60, stroke=S.STEEL_DARK, sw=6, opacity=0.6))
        doc.add(svg.rect(160, -300, 220, 300, "#4A5B57", rx=10, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.rect(190, -270, 160, 90, "#D9D2C0", rx=6, stroke=S.INK, sw=6))
        for i in range(3):
            doc.add(svg.rect(200 + i * 50, -160, 40, 30, S.CARD_DARK, rx=4,
                             stroke=S.INK, sw=4))
    return Sprite("store_mid", draw, w=1600, h=900)


def _store_floor() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        _floor(doc, "#8B7355", "#6E5942", "#5C4A37")
        doc.add(svg.ellipse(0, -260, 900, 220, "#FFFFFF", opacity=0.06))
    return Sprite("store_floor", draw, w=3000, h=1400)


def store(scene: Scene) -> Scene:
    scene.add("floor", 700.0, _store_floor(), x=0, y=0, scale=1.0)
    scene.add("wall", 900.0, _store_back(), x=0, y=0, scale=1.0)
    scene.add("furniture", 520.0, _store_mid(), x=0, y=0, scale=1.0)
    scene.background = "#4A3226"
    return scene


PROOF = [("workshop wall", _workshop_back()), ("workshop mid", _workshop_mid()),
         ("store wall", _store_back()), ("store mid", _store_mid())]
