"""Slinky: a true story with a twist, 25 shots.

The module the renderer loads. The two halves are kept separate because two
workers can render them at the same time without touching the same file.
"""
from __future__ import annotations

from ...core import FilmDef
from . import shots_a, shots_b


def _shots():
    return shots_a.SHOTS + shots_b.SHOTS


FILM = FilmDef(
    slug="slinky",
    title="The spring that failed at its job",
    shots_fn=_shots,
    end_card="Your product is the spring. Your brand is the walk.",
)
