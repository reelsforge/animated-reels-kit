#!/usr/bin/env python3
"""Render a library module's PROOF grid to a PNG so the drawings can be looked at.

    python3 tools/proof_sheet.py toon.films.library.hero films/slinky/out/review/hero.png
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toon"))

from toon.stage import proof  # noqa: E402

if __name__ == "__main__":
    module = sys.argv[1]
    out = Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    print(proof.run(module, str(out), cols=cols))
