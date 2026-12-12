"""Logical font names -> a CSS font stack, resolved on the machine that runs.

Code never names a font file. It asks for a logical font (caption, slab, mono,
display, didone, label) and this module turns it into a stack, in the order the
guide specifies: $TOON_FONT_DIR, then video-system/fonts/, then the open Linux
packages the setup installs.

`resolve_report()` says which file each logical font actually lands on, so the
setup checker can print it and a stand-in is visible rather than silent.
"""
from __future__ import annotations

import functools
import os
import shutil
import subprocess
from pathlib import Path

# The open fallbacks the setup installs (apt package in brackets).
LOGICAL = {
    # every frame
    "caption": ["M PLUS 1 ExtraBold", "Arial Rounded MT Bold", "Nunito ExtraBold",
                "DejaVu Sans"],
    # signs, price cards
    "slab": ["Roboto Slab", "Rockwell", "DejaVu Serif"],
    # manual, order form, typewriter inserts
    "mono": ["Courier Prime", "Courier New", "DejaVu Sans Mono"],
    # year cards, signs, end card
    "display": ["League Spartan", "Futura", "Nimbus Sans Narrow", "DejaVu Sans"],
    # newspaper masthead
    "didone": ["GFS Didot", "Bodoni 72", "DejaVu Serif"],
    # labels on review sheets and small caps in sets
    "label": ["Liberation Sans", "Arial", "DejaVu Sans"],
}

# A face we know is a stand-in rather than the intended design.
_STANDINS = {"DejaVu Sans", "DejaVu Serif", "DejaVu Sans Mono"}


def _font_dirs() -> list[Path]:
    dirs = []
    env = os.environ.get("TOON_FONT_DIR")
    if env:
        dirs.append(Path(env))
    here = Path(__file__).resolve()
    for parent in here.parents:
        d = parent / "fonts"
        if d.is_dir():
            dirs.append(d)
            break
    return dirs


@functools.lru_cache(maxsize=1)
def _system_families() -> set[str]:
    if not shutil.which("fc-list"):
        return set()
    try:
        out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return set()
    fams = set()
    for row in out.stdout.splitlines():
        for part in row.split(","):
            fams.add(part.strip())
    return fams


@functools.lru_cache(maxsize=1)
def _bundled_families() -> set[str]:
    fams = set()
    for d in _font_dirs():
        for f in d.glob("*"):
            if f.suffix.lower() in (".ttf", ".otf", ".ttc"):
                fams.add(f.stem.replace("-", " ").replace("_", " "))
    return fams


def family(logical: str) -> str:
    """CSS font-family stack for a logical font name."""
    if logical not in LOGICAL:
        raise KeyError(f"unknown logical font {logical!r}; known: {sorted(LOGICAL)}")
    have = _system_families() | _bundled_families()
    stack = []
    for fam in LOGICAL[logical]:
        if fam in have or not have:
            stack.append(fam)
    stack.extend(f for f in LOGICAL[logical] if f not in stack)
    return ", ".join(f"'{f}'" for f in stack)


def resolve_report() -> list[dict]:
    """Which family each logical font resolves to here, and whether it is a stand-in."""
    have = _system_families() | _bundled_families()
    rows = []
    for logical, wanted in LOGICAL.items():
        picked = next((f for f in wanted if f in have), None)
        if picked is None:
            picked = wanted[0]
            status = "MISSING"
        elif picked in _STANDINS:
            status = "WARN stand-in"
        else:
            status = "ok"
        rows.append({"logical": logical, "family": picked, "status": status,
                     "preferred": wanted[0]})
    return rows
