"""SVG document builder.

Everything the camera sees is written here as SVG text, built by Python from
shapes. No bitmap is ever loaded from disk: there is no image library in this
project and no asset folder.

The output is a plain SVG document. `toon.draw.raster` turns it into pixels.
"""
from __future__ import annotations

import math


def esc(s: str) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def num(v: float) -> str:
    """Compact fixed-point number for SVG attributes."""
    if v == int(v):
        return str(int(v))
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _attrs(**kw) -> str:
    out = []
    for k, v in kw.items():
        if v is None:
            continue
        k = k.rstrip("_").replace("_", "-")
        if isinstance(v, float):
            v = num(v)
        out.append(f'{k}="{v}"')
    return (" " + " ".join(out)) if out else ""


class Doc:
    """An SVG document: a defs block plus a body."""

    def __init__(self, w: int, h: int, background: str | None = None):
        self.w, self.h = int(w), int(h)
        self.background = background
        self._defs: list[str] = []
        self._body: list[str] = []
        self._n = 0

    def uid(self, prefix: str = "d") -> str:
        self._n += 1
        return f"{prefix}{self._n}"

    def define(self, markup: str) -> str:
        self._defs.append(markup)
        return markup

    def add(self, markup: str) -> None:
        self._body.append(markup)

    def extend(self, markup) -> None:
        self._body.extend(markup)

    def render(self) -> bytes:
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" shape-rendering="geometricPrecision" '
            f'text-rendering="geometricPrecision">'
        )
        defs = ("<defs>" + "".join(self._defs) + "</defs>") if self._defs else ""
        bg = ""
        if self.background:
            bg = f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="{self.background}"/>'
        return (head + defs + bg + "".join(self._body) + "</svg>").encode("utf-8")


def _stops(doc: Doc, stops) -> str:
    body = []
    for st in stops:
        off, col = st[0], st[1]
        op = st[2] if len(st) > 2 else None
        body.append(f'<stop offset="{num(off)}" stop-color="{col}"'
                    + (f' stop-opacity="{num(op)}"' if op is not None else "") + "/>")
    return "".join(body)


def linear_gradient(doc: Doc, stops, x1=0, y1=0, x2=0, y2=1) -> str:
    gid = doc.uid("lg")
    doc.define(f'<linearGradient id="{gid}" x1="{num(x1)}" y1="{num(y1)}" '
               f'x2="{num(x2)}" y2="{num(y2)}">' + _stops(doc, stops) + "</linearGradient>")
    return gid


def radial_gradient(doc: Doc, stops, cx=0.5, cy=0.5, r=0.5) -> str:
    gid = doc.uid("rg")
    doc.define(f'<radialGradient id="{gid}" cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}">'
               + _stops(doc, stops) + "</radialGradient>")
    return gid


def group(children, transform=None, opacity=None, clip=None, extra="") -> str:
    a = _attrs(transform=transform, opacity=opacity, clip_path=f"url(#{clip})" if clip else None)
    if extra:
        a += " " + extra
    return f"<g{a}>" + "".join(children) + "</g>"


def path(d, fill="none", stroke=None, sw=0.0, opacity=None, cap="round",
         join="round", extra="") -> str:
    a = _attrs(d=d, fill=fill, stroke=stroke, stroke_width=sw if stroke else None,
               stroke_linecap=cap if stroke else None,
               stroke_linejoin=join if stroke else None, opacity=opacity)
    return f"<path{a}{(' ' + extra) if extra else ''}/>"


def rect(x, y, w, h, fill="none", rx=0, stroke=None, sw=0.0, opacity=None) -> str:
    a = _attrs(x=x, y=y, width=w, height=h, rx=rx if rx else None, fill=fill,
               stroke=stroke, stroke_width=sw if stroke else None, opacity=opacity)
    return f"<rect{a}/>"


def ellipse(cx, cy, rx, ry, fill="none", stroke=None, sw=0.0, opacity=None) -> str:
    a = _attrs(cx=cx, cy=cy, rx=rx, ry=ry, fill=fill, stroke=stroke,
               stroke_width=sw if stroke else None, opacity=opacity)
    return f"<ellipse{a}/>"


def circle(cx, cy, r, fill="none", stroke=None, sw=0.0, opacity=None) -> str:
    a = _attrs(cx=cx, cy=cy, r=r, fill=fill, stroke=stroke,
               stroke_width=sw if stroke else None, opacity=opacity)
    return f"<circle{a}/>"


def line(x1, y1, x2, y2, stroke="#000", sw=1.0, opacity=None, cap="round") -> str:
    a = _attrs(x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke, stroke_width=sw,
               stroke_linecap=cap, opacity=opacity)
    return f"<line{a}/>"


def polygon(points, fill="none", stroke=None, sw=0.0, opacity=None) -> str:
    pts = " ".join(f"{num(x)},{num(y)}" for x, y in points)
    a = _attrs(points=pts, fill=fill, stroke=stroke,
               stroke_width=sw if stroke else None, opacity=opacity)
    return f"<polygon{a}/>"


def text(x, y, s, size, family, fill="#000", anchor="middle", weight="bold",
         spacing=None, stroke=None, sw=0.0, opacity=None) -> str:
    a = _attrs(x=x, y=y, font_family=family, font_size=size, font_weight=weight,
               fill=fill, text_anchor=anchor, letter_spacing=spacing,
               stroke=stroke, stroke_width=sw if stroke else None, opacity=opacity)
    return f"<text{a}>{esc(s)}</text>"


def outlined_text(x, y, s, size, family, fill="#FFD400", outline="#141010",
                  width=10.0, anchor="middle", weight="bold", spacing=None) -> str:
    """Text with a hard outline: a stroke pass, then a fill pass.

    Two text elements rather than paint-order, because two elements work in
    every rasteriser and paint-order does not.
    """
    out = text(x, y, s, size, family, fill="none", anchor=anchor, weight=weight,
               spacing=spacing, stroke=outline, sw=width * 2)
    out += text(x, y, s, size, family, fill=fill, anchor=anchor, weight=weight,
                spacing=spacing)
    return out


def catmull(points, closed=False, tension=1.0):
    """Smooth cubic path through points (Catmull-Rom converted to bezier)."""
    p = list(points)
    if len(p) < 2:
        return ""
    if closed:
        p = [p[-1]] + p + [p[0], p[1]]
    else:
        p = [p[0]] + p + [p[-1]]
    d = f"M {num(p[1][0])} {num(p[1][1])}"
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0 * tension, p1[1] + (p2[1] - p0[1]) / 6.0 * tension)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0 * tension, p2[1] - (p3[1] - p1[1]) / 6.0 * tension)
        d += (f" C {num(c1[0])} {num(c1[1])} {num(c2[0])} {num(c2[1])} "
              f"{num(p2[0])} {num(p2[1])}")
    if closed:
        d += " Z"
    return d


def blob(cx, cy, r, wobble, seed=0.0, n=14):
    """A closed organic shape: a circle pushed around by two sine terms."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1.0 + wobble * math.sin(3 * a + seed)
                  + 0.5 * wobble * math.sin(5 * a + 2 * seed))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return catmull(pts, closed=True)
