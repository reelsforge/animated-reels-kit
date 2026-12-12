"""Core scene model: sprites, placed items, depth layers, camera.

A drawing is a function that writes SVG in local coordinates with the origin at
the sprite's anchor (bottom-centre by default: it stands on a surface). A
`Placed` puts that drawing into the world at (x, y, z) with a scale. A `Layer`
is a group of items at one depth. A `Camera` looks at the world and projects it
to 1080x1920 with parallax, so layers at different depths move at different
rates and the frame has real depth.

Depth convention: z grows away from the camera. z=0 is the acting plane (where
characters stand). Sets live at z=+400..+900. A prop in the foreground sits at
z=-150. `Camera.aperture` blurs everything behind `focus_z`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Iterable

from .draw import svg

FPS = 24
W, H = 1080, 1920
DEPTH_BASE = 1500.0        # larger = flatter parallax


# --------------------------------------------------------------------------
# camera
# --------------------------------------------------------------------------

@dataclass
class Camera:
    zoom: float = 1.0
    cx: float = W / 2
    cy: float = H / 2
    aperture: float = 0.0      # 0 = everything sharp; 1.0-2.5 = soft behind focus
    focus_z: float = 0.0
    rotate: float = 0.0

    def scale_at(self, z: float) -> float:
        return self.zoom * DEPTH_BASE / (DEPTH_BASE + z)

    def project(self, x: float, y: float, z: float = 0.0) -> tuple[float, float, float]:
        k = self.scale_at(z)
        return (W / 2 + (x - self.cx) * k, H / 2 + (y - self.cy) * k, k)

    def blur_radius(self, z: float) -> float:
        """Pixels of gaussian blur for a layer at depth z (0 when in focus)."""
        if self.aperture <= 0:
            return 0.0
        d = abs(z - self.focus_z) / 600.0
        return min(18.0, self.aperture * d * 4.0)

    def lerp_to(self, other: "Camera", t: float) -> "Camera":
        def l(a, b):
            return a + (b - a) * t
        return Camera(zoom=l(self.zoom, other.zoom), cx=l(self.cx, other.cx),
                      cy=l(self.cy, other.cy), aperture=l(self.aperture, other.aperture),
                      focus_z=l(self.focus_z, other.focus_z),
                      rotate=l(self.rotate, other.rotate))


def push_in(start: float, end: float, t: float, ease=None) -> float:
    """Zoom from start to end at a constant rate in log zoom (the house move)."""
    if ease:
        t = ease(t)
    return math.exp(math.log(start) + (math.log(end) - math.log(start)) * t)


def ease_out(t: float) -> float:
    return 1 - (1 - t) ** 2.4


def ease_in_out(t: float) -> float:
    return t * t * (3 - 2 * t)


def snap(t: float, at: float, dur: float) -> float:
    """0 before `at`, 1 after `at+dur`, smooth between: the 2-3 frame acting snap."""
    if t <= at:
        return 0.0
    if t >= at + dur:
        return 1.0
    return ease_out((t - at) / dur)


# --------------------------------------------------------------------------
# sprites and layers
# --------------------------------------------------------------------------

DrawFn = Callable[[svg.Doc], None]


@dataclass
class Sprite:
    """A drawing, in local coordinates, anchored at (0,0)."""
    name: str
    draw: DrawFn
    w: float = 400.0            # nominal width at scale 1, for layout maths
    h: float = 400.0
    anchor: str = "bottom"      # bottom | centre

    def render(self, doc: svg.Doc) -> None:
        self.draw(doc)


@dataclass
class Placed:
    sprite: Sprite
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    scale: float = 1.0
    rot: float = 0.0
    alpha: float = 1.0
    flip: bool = False

    def transform(self, cam: Camera) -> str:
        sx, sy, k = cam.project(self.x, self.y, self.z)
        s = k * self.scale * (-1 if self.flip else 1)
        parts = [f"translate({svg.num(sx)} {svg.num(sy)})"]
        if self.rot:
            parts.append(f"rotate({svg.num(self.rot)})")
        parts.append(f"scale({svg.num(s)})")
        return " ".join(parts)

    def render(self, doc: svg.Doc, cam: Camera) -> str:
        """Draw into `doc` as one transformed group.

        The sprite's own markup is captured by slicing the document body, so
        gradients and clips a sprite defines still land in the frame's defs.
        """
        sx, sy, k = cam.project(self.x, self.y, self.z)
        s = k * self.scale * (-1 if self.flip else 1)
        t = [f"translate({svg.num(sx)} {svg.num(sy)})"]
        if self.rot:
            t.append(f"rotate({svg.num(self.rot)})")
        t.append(f"scale({svg.num(s)})")
        before = len(doc._body)
        self.sprite.render(doc)
        inner = doc._body[before:]
        del doc._body[before:]
        out = svg.group(inner, transform=" ".join(t),
                        opacity=None if self.alpha == 1 else self.alpha)
        doc.add(out)
        return out


@dataclass
class Layer:
    name: str
    z: float
    items: list[Placed] = field(default_factory=list)

    def add(self, placed: Placed) -> Placed:
        self.items.append(placed)
        return placed


@dataclass
class Scene:
    layers: list[Layer] = field(default_factory=list)
    background: str = "#101014"

    def layer(self, name: str, z: float) -> Layer:
        for l in self.layers:
            if l.name == name:
                return l
        l = Layer(name, z)
        self.layers.append(l)
        return l

    def add(self, name: str, z: float, sprite: Sprite, **kw) -> Placed:
        return self.layer(name, z).add(Placed(sprite=sprite, z=z, **kw))

    def ordered(self) -> list[Layer]:
        """Far to near."""
        return sorted(self.layers, key=lambda l: -l.z)


@dataclass
class Caption:
    words: str = ""
    y: float = 1560.0
    size: int = 74
    colour: str = "#FFD400"
    outline: str = "#141010"
    outline_width: float = 9.0


@dataclass
class FrameSpec:
    w: int = W
    h: int = H
    fps: int = FPS


# --------------------------------------------------------------------------
# a film: shots in order, each a pure function of time
# --------------------------------------------------------------------------

@dataclass
class ShotDef:
    """One shot. `build(t, frame)` returns the scene and camera at that moment.

    t runs 0..1 across the shot. The function must be pure: the renderer calls
    it from several worker processes, in any order.
    """
    id: str
    start: int
    end: int
    build: Callable
    caption_y: float | None = None
    note: str = ""

    @property
    def frames(self) -> int:
        return self.end - self.start


@dataclass
class FilmDef:
    slug: str
    title: str
    shots_fn: Callable[[], list]
    audio: str | None = None
    music: str | None = None
    end_card: str = ""

    def shots(self) -> list:
        return self.shots_fn()

    def total_frames(self) -> int:
        return max(s.end for s in self.shots())

    def shot_at(self, frame: int) -> ShotDef:
        for s in self.shots():
            if s.start <= frame < s.end:
                return s
        return self.shots()[-1]
