"""Installation test: two shots, 48 frames, no library, no audio.

Its only job is to prove the frame layer end to end: a set built from layers at
depth, a prop standing on a surface with its shadow, a camera push-in, a soft
background behind the subject, and a caption from the timings file.
"""
from __future__ import annotations

from ...core import Camera, FilmDef, Scene, ShotDef, Sprite, push_in
from ...draw import svg

WALL = "#2F4858"
FLOOR = "#8A5A3B"
INK = "#141010"
BOX = "#C98B4B"
BOX_DARK = "#9A6531"


def wall_and_floor(doc: svg.Doc) -> None:
    """A room, drawn with its origin on the floor line at x=0."""
    doc.add(svg.rect(-1600, -1500, 3200, 1000, WALL))
    for i in range(9):                      # wall boards
        doc.add(svg.line(-1600 + i * 400, -1500, -1600 + i * 400, -500,
                         stroke="#263C4A", sw=6))
    doc.add(svg.rect(-1600, -520, 3200, 1300, FLOOR))
    for i in range(7):                      # floor boards, receding
        doc.add(svg.line(-1600, -500 + i * 150, 1600, -500 + i * 150,
                         stroke="#74492F", sw=5))
    doc.add(svg.rect(-1600, -540, 3200, 44, "#5E3A25"))   # skirting


def cardboard_box(doc: svg.Doc) -> None:
    """A closed carry box standing on its anchor, with a contact shadow."""
    doc.add(svg.ellipse(0, 6, 190, 34, "#00000033"))
    doc.add(svg.polygon([(-170, 0), (170, 0), (170, -250), (-170, -250)], BOX,
                        stroke=INK, sw=8))
    doc.add(svg.polygon([(-170, -250), (0, -310), (170, -250), (0, -196)], "#E0A96A",
                        stroke=INK, sw=8))
    doc.add(svg.rect(-170, -140, 340, 26, BOX_DARK))
    doc.add(svg.text(0, -60, "FRAGILE", 42, "sans-serif", fill=INK))


SET = Sprite("room", wall_and_floor, 3200, 2000)
BOX_SPRITE = Sprite("box", cardboard_box, 340, 320)


def shot_one(t: float, frame: int):
    scene = Scene(background=WALL)
    scene.add("set", 620.0, SET, x=0, y=0, scale=1.0)
    scene.add("subject", 0.0, BOX_SPRITE, x=0, y=0, scale=1.0)
    cam = Camera(zoom=push_in(1.0, 1.42, t), cx=0, cy=-120, aperture=1.7, focus_z=0.0)
    return scene, cam


def shot_two(t: float, frame: int):
    scene = Scene(background=WALL)
    scene.add("set", 620.0, SET, x=0, y=0, scale=1.0)
    scene.add("subject", 0.0, BOX_SPRITE, x=60, y=0, scale=1.15, rot=-2 + 4 * t)
    cam = Camera(zoom=push_in(1.5, 1.15, t), cx=40, cy=-160, aperture=0.0, focus_z=0.0)
    return scene, cam


def _shots():
    return [
        ShotDef("S1", 0, 24, shot_one, caption_y=1600, note="push in on the box"),
        ShotDef("S2", 24, 48, shot_two, caption_y=1600, note="pull out"),
    ]


FILM = FilmDef(slug="smoke-test", title="Installation test", shots_fn=_shots)
