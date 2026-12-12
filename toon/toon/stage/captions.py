"""Yellow captions: 1-3 words, low in the frame, added on every frame.

The caption text comes from the word timings, never from the shot code, so
picture and voice cannot drift apart. A shot may move the caption down or keep
it clear of a face by setting caption_y.
"""
from __future__ import annotations

import functools

from .. import fonts
from ..core import Caption, H, W
from ..draw import svg

MAX_WORDS = 3


def group_words(words: list[dict], max_words: int = MAX_WORDS) -> list[dict]:
    """Turn a flat word list into caption chunks of 1-3 words.

    Chunks break on punctuation and on a hard word budget, so a caption never
    changes mid-phrase.
    """
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        end_punct = bool(w["word"]) and w["word"][-1] in ".!?,;:"
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt["start"] - w["end"]) if nxt else 99
        if len(cur) >= max_words or end_punct or gap > 0.30 or nxt is None:
            chunks.append({"text": " ".join(x["word"].strip() for x in cur),
                           "start": cur[0]["start"], "end": cur[-1]["end"]})
            cur = []
    return chunks


def chunk_at(chunks: list[dict], t: float) -> str:
    for c in chunks:
        if c["start"] - 0.02 <= t < c["end"] + 0.06:
            return c["text"]
    return ""


@functools.lru_cache(maxsize=512)
def render_rgba(text: str, size: float, y: float, colour: str, outline: str,
                outline_width: float, out_w: int, out_h: int, family: str) -> bytes:
    """One caption as an RGBA buffer at out_w x out_h, cached by its words."""
    from ..draw import raster
    doc = svg.Doc(W, H)                      # logical space is always 1080x1920
    doc.add(svg.outlined_text(W / 2, y, text.upper(), size, family, fill=colour,
                              outline=outline, width=outline_width))
    return raster.rasterize(doc.render(), out_w, out_h).tobytes()


def draw(img, caption: Caption | None, t: float, chunks: list[dict]):
    """Composite the caption for time t onto a PIL image."""
    if caption is None or not chunks:
        return img
    text = chunk_at(chunks, t)
    if not text:
        return img
    from PIL import Image
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    w, h = img.size
    key = (text, caption.size, caption.y, caption.colour, caption.outline,
           caption.outline_width, w, h, fonts.family("caption"))
    layer = Image.frombytes("RGBA", (w, h), render_rgba(*key))
    return Image.alpha_composite(img, layer)
