"""Shots S1 to S13: the hook, the accident, and the two years.

Every shot pushes in or pulls out, opens sharp on its subject, and moves one
thing on one word. Sprites are built once at import, never per frame.
"""
from __future__ import annotations

from ...core import Camera, Scene, push_in, snap
from ..library import hero, props, sets_a, sets_b, cast
from .common import EV, R, ramp, shot

# -- drawings, built once ---------------------------------------------------
HERO = {e: hero.bust(e) for e in hero.EXPRESSIONS}
FIG = {p: hero.figure(p, "tired") for p in hero.POSES}
BUYER = {e: cast.buyer(e) for e in cast.BUYER_EXPR}
SPRING_COIL = props.spring("coil")
SPRING_WALK = props.spring("walk")
SPRING_STRETCH = props.spring("stretch")
SIGN_ONE = props.sign("$1", "each")
SIGN_TOYS = props.sign("TOYS", "department store")
SIGN_SLINKY = props.sign("SLINKY", "it means sleek")
SIGN_90 = props.sign("90", "minutes")
YEAR_1945 = props.year_card("1945")
PLATE = props.ship_plate("USS INSTRUMENTS")
BOX = props.box("PARTS")
NEWS = props.newspaper("A spring that walks", "")
NOTE = props.banknote()
CLIP = props.clipboard("400")
FORM = props.order_form()
COIL_LABEL = props.tag("98 COILS")
CROWD = cast.crowd()


def s1(t, frame):
    """Hook: the store, the year, the crowd, a spring on a shelf."""
    sc = Scene(); sets_a.store(sc)
    sc.add("year", -40.0, YEAR_1945, x=-150, y=-900, scale=0.85)
    sc.add("crowd", 60.0, CROWD, x=120, y=-40, scale=1.15)
    sc.add("spring", 0.0, SPRING_COIL, x=-40, y=-620, scale=1.0)
    cam = Camera(zoom=push_in(1.05, 1.30, t), cx=-40, cy=-640, aperture=1.5, focus_z=0)
    return sc, cam


def s2(t, frame):
    """The price: a dollar each."""
    sc = Scene(); sets_a.store(sc)
    sc.add("spring", 0.0, SPRING_COIL, x=-150, y=-60, scale=1.25)
    sc.add("sign", -60.0, SIGN_ONE, x=170, y=-60, scale=1.0)
    cam = Camera(zoom=push_in(1.1, 1.42, t), cx=0, cy=-260, aperture=1.6, focus_z=0)
    return sc, cam


def s3(t, frame):
    """Jump back: Richard at the desk, tired."""
    sc = Scene(); sets_a.workshop(sc)
    sc.add("hero", 0.0, HERO["tired"], x=-40, y=-60, scale=1.5)
    cam = Camera(zoom=push_in(1.06, 1.26, t), cx=-40, cy=-560, aperture=1.5, focus_z=0)
    return sc, cam


def s4(t, frame):
    """The job: instruments that must not shake."""
    sc = Scene(); sets_a.workshop(sc)
    sc.add("plate", 0.0, PLATE, x=-40, y=-300, scale=1.0)
    sc.add("hero", -80.0, FIG["point"], x=330, y=-20, scale=0.95)
    cam = Camera(zoom=push_in(1.15, 1.38, t), cx=-40, cy=-380, aperture=1.8, focus_z=0)
    return sc, cam


def s5(t, frame):
    """The accident: the box comes off the shelf."""
    drop = snap(t, 0.10, 0.28)
    sc = Scene(); sets_a.workshop(sc)
    sc.add("box", -60.0, BOX, x=-120, y=-300 - 340 * drop, scale=1.0,
           rot=-14 * drop)
    sc.add("spring", 0.0, SPRING_COIL, x=-120, y=-40 * drop, scale=1.0)
    cam = Camera(zoom=push_in(1.0, 1.22, t), cx=-120, cy=-300, aperture=1.7, focus_z=0)
    return sc, cam


def s6(t, frame):
    """It does not roll. It walks."""
    sc = Scene(); sets_a.workshop(sc)
    walk = snap(t, 0.12, 0.34)
    sc.add("spring", 0.0, SPRING_WALK if walk > 0.5 else SPRING_COIL,
           x=-60 + 150 * walk, y=-60, scale=1.15)
    cam = Camera(zoom=push_in(1.1, 1.34, t), cx=-40, cy=-180, aperture=1.6, focus_z=0)
    return sc, cam


def s7(t, frame):
    """His face: the idea."""
    sc = Scene(); sets_a.workshop(sc)
    sc.add("hero", 0.0, HERO["idea"], x=0, y=-40, scale=2.0)
    cam = Camera(zoom=push_in(1.05, 1.18, t), cx=0, cy=-700, aperture=1.9, focus_z=0)
    return sc, cam


def s8(t, frame):
    """Two years: eighty feet, ninety-eight coils."""
    sc = Scene(); sets_b.stage(sc)
    sc.add("spring", 0.0, SPRING_STRETCH, x=-40, y=-140, scale=1.3)
    sc.add("tag", -40.0, COIL_LABEL, x=230, y=-620, scale=1.0)
    cam = Camera(zoom=push_in(1.08, 1.30, t), cx=-20, cy=-420, aperture=1.4, focus_z=0)
    return sc, cam


def s9(t, frame):
    """Betty finds the word."""
    sc = Scene(); sets_a.workshop(sc)
    sc.add("hero", 0.0, HERO["proud"], x=-180, y=-60, scale=1.35)
    sc.add("sign", -60.0, SIGN_SLINKY, x=260, y=-40, scale=0.95)
    cam = Camera(zoom=push_in(1.12, 1.32, t), cx=0, cy=-520, aperture=1.6, focus_z=0)
    return sc, cam


def s10(t, frame):
    """Five hundred borrowed, four hundred made."""
    sc = Scene(); sets_b.stage(sc)
    sc.add("note", 0.0, NOTE, x=-200, y=-160, scale=1.4)
    sc.add("clip", 0.0, CLIP, x=160, y=-80, scale=1.15)
    sc.add("spring", -60.0, SPRING_COIL, x=-30, y=-60, scale=0.9)
    cam = Camera(zoom=push_in(1.12, 1.36, t), cx=0, cy=-300, aperture=1.6, focus_z=0)
    return sc, cam


def s11(t, frame):
    """Nobody wants one."""
    sc = Scene(); sets_a.store(sc)
    sc.add("hero", 0.0, HERO["tired"], x=-90, y=-40, scale=1.4)
    sc.add("spring", -60.0, SPRING_COIL, x=250, y=-60, scale=0.8)
    cam = Camera(zoom=push_in(1.14, 1.30, t), cx=-20, cy=-560, aperture=1.6, focus_z=0)
    return sc, cam


def s12(t, frame):
    """The buyer laughs him out of the shop."""
    sc = Scene(); sets_a.store(sc)
    sc.add("buyer", 0.0, BUYER["sceptical"], x=0, y=-40, scale=1.7)
    cam = Camera(zoom=push_in(1.06, 1.22, t), cx=0, cy=-600, aperture=1.9, focus_z=0)
    return sc, cam


def s13(t, frame):
    """An old beat-up spring? Kids want lights."""
    sc = Scene(); sets_a.store(sc)
    sc.add("spring", 0.0, SPRING_COIL, x=-170, y=-60, scale=1.0)
    sc.add("buyer", -80.0, BUYER["sceptical"], x=250, y=-20, scale=1.0)
    cam = Camera(zoom=push_in(1.16, 1.34, t), cx=0, cy=-300, aperture=1.7, focus_z=0)
    return sc, cam


SHOTS = [
    shot("S1", s1, note="hook, store wide"),
    shot("S2", s2, note="price insert"),
    shot("S3", s3, note="Richard, tired"),
    shot("S4", s4, note="the job"),
    shot("S5", s5, note="the box falls"),
    shot("S6", s6, note="it walks"),
    shot("S7", s7, note="the idea"),
    shot("S8", s8, note="80 feet, 98 coils"),
    shot("S9", s9, note="Betty names it"),
    shot("S10", s10, note="500 borrowed, 400 made"),
    shot("S11", s11, note="no takers"),
    shot("S12", s12, note="the buyer"),
    shot("S13", s13, note="the objection"),
]


def prewarm() -> None:
    """Build every sprite once, before the workers fork."""
    for e in hero.EXPRESSIONS:
        hero.bust(e)
    for p in hero.POSES:
        hero.figure(p, "tired")
