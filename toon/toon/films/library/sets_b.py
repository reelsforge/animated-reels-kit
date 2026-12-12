"""Sets for the home and the closing stage.

    home(scene)    a 1940s living room with a staircase: the stairs are the point
    stage(scene)   a plain dark stage for a year card or the end card
"""
from __future__ import annotations

from ...core import Scene, Sprite
from ...draw import svg
from . import style as S
from .sets_a import _floor, _wall


def _home_back() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        _wall(doc, "#6B5B4A", "#574839")
        doc.add(svg.rect(-980, -1500, 560, 620, "#1B2A38", rx=8,
                         stroke=S.WOOD_DARK, sw=18))
        doc.add(svg.line(-700, -1500, -700, -880, stroke=S.WOOD_DARK, sw=14))
        doc.add(svg.line(-980, -1190, -420, -1190, stroke=S.WOOD_DARK, sw=14))
        doc.add(svg.circle(-560, -1330, 54, "#E8E2C8", opacity=0.85))
        for i in range(-4, 5):
            doc.add(svg.rect(i * 240 - 12, -2100, 24, 1600, "#7A6852", opacity=0.5))
    return Sprite("home_back", draw, w=3000, h=1800)


def _home_mid() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        n = 6
        run, rise = 118.0, 92.0
        for i in range(n):
            x = -60 + i * run
            y = -i * rise
            doc.add(svg.polygon([(x, y), (x + run, y), (x + run, y - rise), (x, y - rise)],
                                "#8A7357", stroke=S.INK, sw=8))
            doc.add(svg.polygon([(x, y - rise), (x + run, y - rise),
                                 (x + run + 56, y - rise - 34), (x + 56, y - rise - 34)],
                                "#A68B69", stroke=S.INK, sw=8))
        doc.add(svg.line(-60, -560, -60 + n * run, -560 - (n - 1) * rise,
                         stroke=S.WOOD_DARK, sw=18))
        for i in range(n):
            doc.add(svg.line(i * run, -60 - i * rise, i * run,
                             -520 - i * rise, stroke=S.WOOD_DARK, sw=10))
        doc.add(svg.rect(-900, -420, 360, 300, "#7A3B33", rx=26, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.rect(-920, -700, 400, 300, "#8A443A", rx=30, stroke=S.INK, sw=S.OUTLINE))
        doc.add(svg.rect(-880, -400, 320, 60, "#6A332C", rx=18, stroke=S.INK, sw=8))
    return Sprite("home_mid", draw, w=1800, h=1100)


def _home_floor() -> Sprite:
    def draw(doc: svg.Doc) -> None:
        _floor(doc, "#6B4F38", "#553E2B", "#463224")
        doc.add(svg.ellipse(0, -180, 820, 200, "#8C3B2E", opacity=0.55))
        doc.add(svg.ellipse(0, -180, 660, 150, "none", stroke="#C9A227", sw=8, opacity=0.5))
    return Sprite("home_floor", draw, w=3000, h=1400)


def home(scene: Scene) -> Scene:
    scene.add("floor", 700.0, _home_floor(), x=0, y=0, scale=1.0)
    scene.add("wall", 900.0, _home_back(), x=0, y=0, scale=1.0)
    scene.add("furniture", 520.0, _home_mid(), x=0, y=0, scale=1.0)
    scene.background = "#3A2E24"
    return scene


def stage(scene: Scene, colour: str = "#1A1512") -> Scene:
    def backdrop(doc: svg.Doc) -> None:
        doc.add(svg.rect(-2400, -2200, 4800, 3400, colour))
        doc.add(svg.ellipse(0, -900, 1500, 900, "#241C17"))
        doc.add(svg.ellipse(0, -900, 900, 520, "#2C221B"))
    scene.add("back", 900.0, Sprite("stage_back", backdrop, 3000, 2000), x=0, y=0)
    scene.background = colour
    return scene


PROOF = [("home wall", _home_back()), ("home mid", _home_mid())]
