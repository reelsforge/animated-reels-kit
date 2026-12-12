#!/usr/bin/env python3
"""Encode a directory of rendered PNG frames into an mp4.

    python3 tools/encode_frames.py /tmp/slframes films/slinky/out/slinky.mp4 --audio films/slinky/audio/mix.wav
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toon"))

from toon.stage import encode  # noqa: E402

if __name__ == "__main__":
    frames = Path(sys.argv[1])
    out = Path(sys.argv[2])
    audio = None
    if "--audio" in sys.argv:
        audio = Path(sys.argv[sys.argv.index("--audio") + 1])
    crf = 17
    if "--crf" in sys.argv:
        crf = int(sys.argv[sys.argv.index("--crf") + 1])
    print(encode.encode(frames, out, fps=24, crf=crf, audio=audio))
    print(encode.probe(out))
