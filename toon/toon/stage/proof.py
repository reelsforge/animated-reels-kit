"""Proof sheets: a grid of drawings with labels, for judging the library.

A library module may export PROOF = [(label, Sprite), ...]. This renders that
grid to one PNG so the drawings can be looked at together and compared.
"""
from __future__ import annotations

import importlib
from pathlib import Path

from PIL import Image, ImageDraw

from .. import fonts
from ..core import H, W, Camera, Scene
from ..draw import raster, svg


def _draw_one(sprite, cell_w: int, cell_h: int) -> Image.Image:
    scene = Scene(background="")
    cam = Camera(zoom=1.0, cx=0, cy=-300)
    k = min(cell_w / (sprite.w * 1.12), cell_h / (sprite.h * 1.12))
    scene.add("item", 0.0, sprite, x=0, y=0, scale=k)
    doc = svg.Doc(W, H, None)   # transparent: the bbox is then the drawing
    for layer in scene.ordered():
        for placed in layer.items:
            placed.render(doc, cam)
    img = raster.rasterize(doc.render(), W, H)
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    img.thumbnail((cell_w - 24, cell_h - 40), Image.LANCZOS)
    out = Image.new("RGBA", (cell_w, cell_h), "#EDE7D8")
    out.paste(img, ((cell_w - img.width) // 2, (cell_h - img.height) // 2 - 6), img)
    return out


def sheet(items, out_path, cols=4, cell=(360, 420), title="") -> Path:
    rows = (len(items) + cols - 1) // cols
    top = 64 if title else 20
    canvas = Image.new("RGB", (cols * cell[0], top + rows * cell[1] + 20), "#EDE7D8")
    d = ImageDraw.Draw(canvas)
    if title:
        d.text((24, 18), title, fill="#17130F")
    for i, (label, sprite) in enumerate(items):
        r, c = divmod(i, cols)
        cell_img = _draw_one(sprite, cell[0], cell[1])
        x, y = c * cell[0], top + r * cell[1]
        canvas.paste(cell_img.convert("RGB"), (x, y))
        d.rectangle([x + 6, y + 6, x + cell[0] - 6, y + cell[1] - 6], outline="#B9AF9A")
        d.text((x + 16, y + 12), label, fill="#17130F")
    canvas.save(out_path)
    return Path(out_path)


def run(module: str, out: str, cols: int = 4) -> Path:
    mod = importlib.import_module(module)
    items = getattr(mod, "PROOF")
    return sheet(items, out, cols=cols, title=f"{module}  ({len(items)} drawings)")
