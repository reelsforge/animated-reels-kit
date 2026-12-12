"""SVG -> pixels.

Two backends, same interface:

  rsvg     the production one: the `rsvg-convert` binary from librsvg2-bin,
           exactly as the guide specifies.
  cairosvg the development one: the same cairo stack in process, used on a
           machine that cannot install apt packages. The setup checker reports
           which backend is live.

Nothing here reads an image file. The only input is SVG text.
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
from functools import lru_cache

from PIL import Image


def rsvg_path() -> str | None:
    env = os.environ.get("RSVG_CONVERT")
    if env and os.path.isfile(env):
        return env
    return shutil.which("rsvg-convert")


@lru_cache(maxsize=1)
def backend() -> str:
    if rsvg_path():
        return "rsvg"
    try:
        import cairosvg  # noqa: F401
        return "cairosvg"
    except Exception:
        return "none"


def _rsvg(svg_bytes: bytes, w: int, h: int) -> Image.Image:
    # No FILE argument: rsvg-convert then reads the document from stdin,
    # which behaves the same on 2.48 and on current releases.
    cmd = [rsvg_path(), "-w", str(w), "-h", str(h), "-f", "png"]
    p = subprocess.run(cmd, input=svg_bytes, capture_output=True, timeout=120)
    if p.returncode != 0:
        raise RuntimeError(f"rsvg-convert failed: {p.stderr.decode('utf-8', 'replace')[:400]}")
    return Image.open(io.BytesIO(p.stdout)).convert("RGBA")


def _cairosvg(svg_bytes: bytes, w: int, h: int) -> Image.Image:
    import cairosvg
    png = cairosvg.svg2png(bytestring=svg_bytes, output_width=w, output_height=h)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def rasterize(svg_bytes: bytes, w: int, h: int) -> Image.Image:
    """Render an SVG document to an RGBA image at w x h."""
    b = backend()
    if b == "rsvg":
        return _rsvg(svg_bytes, w, h)
    if b == "cairosvg":
        return _cairosvg(svg_bytes, w, h)
    raise RuntimeError(
        "no SVG rasteriser found. Install librsvg2-bin (rsvg-convert), or "
        "`pip install cairosvg`, or set RSVG_CONVERT=/path/to/rsvg-convert."
    )


def report() -> dict:
    b = backend()
    return {"backend": b, "rsvg_convert": rsvg_path() or "", "ok": b != "none"}
