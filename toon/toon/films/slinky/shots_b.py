"""Shots S14 to S25: the shelf, the board, the rush, and the lesson."""
from __future__ import annotations

from ...core import Camera, Scene, push_in, snap
from ..library import cast, hero, props, sets_a, sets_b
from .common import EV, on_ramp, ramp, shot

HERO = {e: hero.bust(e) for e in hero.EXPRESSIONS}
BUYER = {e: cast.buyer(e) for e in cast.BUYER_EXPR}
CHILD = {e: cast.child(e) for e in cast.CHILD_EXPR}
SPRING_COIL = props.spring("coil")
SPRING_WALK = props.spring("walk")
SIGN_TOYS = props.sign("TOYS", "gimbels")
SIGN_90 = props.sign("90", "minutes")
FORM = props.order_form()
STAMP = props.stamp()
TICK = props.tick()
NEWS = props.newspaper("Toy walks down stairs", "20,000 sold")
CROWD = cast.crowd()
RAMP = ramp()
END = props.end_card("Your product is the spring.", "Your brand is the walk.")


def s14(t, frame):
    """Gimbels takes a chance."""
    sc = Scene(); sets_a.store(sc)
    sc.add("sign", -40.0, SIGN_TOYS, x=0, y=-880, scale=1.0)
    sc.add("spring", 0.0, SPRING_COIL, x=-120, y=-70, scale=1.1)
    cam = Camera(zoom=push_in(1.04, 1.26, t), cx=0, cy=-620, aperture=1.5, focus_z=0)
    return sc, cam


def s15(t, frame):
    """Plain paper, next to the bright toys."""
    sc = Scene(); sets_a.store(sc)
    sc.add("spring", 0.0, SPRING_COIL, x=-60, y=-70, scale=1.0)
    cam = Camera(zoom=push_in(1.18, 1.40, t), cx=-60, cy=-200, aperture=1.7, focus_z=0)
    return sc, cam


def s16(t, frame):
    """Nothing sells. The empty board."""
    sc = Scene(); sets_a.store(sc)
    sc.add("ramp", 0.0, RAMP, x=0, y=-40, scale=1.0)
    cam = Camera(zoom=push_in(1.12, 1.30, t), cx=0, cy=-240, aperture=1.6, focus_z=0)
    return sc, cam


def s17(t, frame):
    """He builds a board."""
    sc = Scene(); sets_a.workshop(sc)
    sc.add("ramp", 0.0, RAMP, x=-40, y=-60, scale=1.05)
    sc.add("spring", -60.0, SPRING_COIL, x=on_ramp(0.06)[0], y=on_ramp(0.06)[1] - 130,
           scale=0.85)
    cam = Camera(zoom=push_in(1.10, 1.28, t), cx=-40, cy=-260, aperture=1.6, focus_z=0)
    return sc, cam


def s18(t, frame):
    """Tilts it. Lets it walk."""
    u = 0.10 + 0.72 * snap(t, 0.18, 0.62)
    x, y = on_ramp(u)
    sc = Scene(); sets_a.workshop(sc)
    sc.add("ramp", 0.0, RAMP, x=-40, y=-60, scale=1.05)
    sc.add("spring", -60.0, SPRING_WALK, x=x, y=y - 90, scale=0.85, rot=-16)
    cam = Camera(zoom=push_in(1.06, 1.30, t), cx=-40, cy=-300, aperture=1.5, focus_z=0)
    return sc, cam


def s19(t, frame):
    """Four hundred springs."""
    sc = Scene(); sets_b.stage(sc)
    sc.add("form", 0.0, FORM, x=-120, y=-120, scale=1.5)
    sc.add("stamp", -60.0, STAMP, x=200, y=-140, scale=1.0)
    cam = Camera(zoom=push_in(1.10, 1.30, t), cx=0, cy=-360, aperture=1.6, focus_z=0)
    return sc, cam


def s20(t, frame):
    """Ninety minutes."""
    sc = Scene(); sets_b.stage(sc)
    sc.add("sign", 0.0, SIGN_90, x=0, y=-260, scale=1.5)
    sc.add("tick", -40.0, TICK, x=330, y=-380, scale=1.1)
    cam = Camera(zoom=push_in(1.10, 1.34, t), cx=0, cy=-420, aperture=1.5, focus_z=0)
    return sc, cam


def s21(t, frame):
    """Twenty thousand walk out of the store."""
    sc = Scene(); sets_a.store(sc)
    sc.add("crowd", 60.0, CROWD, x=0, y=-40, scale=1.4)
    sc.add("news", -40.0, NEWS, x=0, y=-1180, scale=0.85)
    cam = Camera(zoom=push_in(1.20, 1.02, t), cx=0, cy=-560, aperture=1.4, focus_z=0)
    return sc, cam


def s22(t, frame):
    """He never changed the spring."""
    sc = Scene(); sets_a.workshop(sc)
    sc.add("hero", 0.0, HERO["flat"], x=0, y=-40, scale=1.9)
    cam = Camera(zoom=push_in(1.14, 1.02, t), cx=0, cy=-660, aperture=1.9, focus_z=0)
    return sc, cam


def s23(t, frame):
    """Same spring on the shelf, same spring on the board."""
    sc = Scene(); sets_b.stage(sc)
    sc.add("shelf_spring", 0.0, SPRING_COIL, x=-300, y=-120, scale=0.95)
    sc.add("board_spring", 0.0, SPRING_WALK, x=300, y=-120, scale=0.95, rot=-16)
    cam = Camera(zoom=push_in(1.02, 1.22, t), cx=0, cy=-320, aperture=1.5, focus_z=0)
    return sc, cam


def s24(t, frame):
    """The lesson, on his face."""
    sc = Scene(); sets_a.workshop(sc)
    sc.add("hero", 0.0, HERO["grin"], x=0, y=-40, scale=2.05)
    cam = Camera(zoom=push_in(1.02, 1.16, t), cx=0, cy=-700, aperture=2.0, focus_z=0)
    return sc, cam


def s25(t, frame):
    """End card: two short lines."""
    sc = Scene(); sets_b.stage(sc)
    sc.add("end", 0.0, END, x=0, y=-560, scale=1.0)
    cam = Camera(zoom=push_in(1.0, 1.06, t), cx=0, cy=-620, aperture=0.0, focus_z=0)
    return sc, cam


SHOTS = [
    shot("S14", s14, note="gimbels"),
    shot("S15", s15, note="plain paper"),
    shot("S16", s16, note="nothing sells"),
    shot("S17", s17, note="the board"),
    shot("S18", s18, note="it walks down"),
    shot("S19", s19, note="400 made"),
    shot("S20", s20, note="90 minutes"),
    shot("S21", s21, note="20,000 out the door"),
    shot("S22", s22, note="unchanged"),
    shot("S23", s23, note="shelf vs board"),
    shot("S24", s24, note="the lesson"),
    shot("S25", s25, caption_y=1700, note="end card"),
]
