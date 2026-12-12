#!/usr/bin/env python3
"""The delivery step: contact sheets, twelve frames from the finished file, the
Instagram copy, and a plain report of what was produced.

    python3 tools/deliver.py slinky
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toon"))

from PIL import Image, ImageDraw  # noqa: E402

from toon.stage import encode  # noqa: E402

FPS = 24


def contact_sheet(mp4: Path, timings: dict, out: Path, per_shot: int = 3) -> Path:
    """Three frames per shot, labelled, so a person can review the film as stills."""
    shots = timings["shots"]
    cols = 6
    rows = (len(shots) + cols - 1) // cols
    cw = 300
    # three frames sit side by side in one cell, so the cell is only as tall as
    # a third of its width at 9:16, plus a label strip
    ch = int((cw / 3) * 16 / 9) + 26
    sheet = Image.new("RGB", (cols * cw, rows * ch), "#101010")
    d = ImageDraw.Draw(sheet)
    # One decode pass, then pick the frames we need: spawning ffmpeg per frame
    # is 75 process starts and takes minutes.
    small = out.parent / "_small"
    small.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4),
                    "-vf", f"scale={cw // per_shot}:-1", "-vsync", "0",
                    str(small / "%05d.png")], check=True)
    frames = sorted(small.glob("*.png"))
    for i, s in enumerate(shots):
        a, b = s["start_frame"], s["end_frame"]
        picks = [a + 2, (a + b) // 2, max(a, b - 3)][:per_shot]
        for k, f in enumerate(picks):
            if f >= len(frames):
                continue
            im = Image.open(frames[f]).convert("RGB")
            fw = cw // per_shot
            im = im.resize((fw, int(fw * 16 / 9)), Image.LANCZOS)
            x = (i % cols) * cw + k * fw
            y = (i // cols) * ch
            sheet.paste(im, (x, y + 22))
        d.text(((i % cols) * cw + 4, (i // cols) * ch + 3),
               f"{s['id']}  {a}-{b}", fill="#FFD400")
    import shutil as _sh
    _sh.rmtree(small, ignore_errors=True)
    sheet.save(out)
    return out


def main(slug: str, steps=("contact", "finals", "insta")) -> int:
    film = ROOT / "films" / slug
    out = film / "out"
    name = slug.replace("-", "_")
    mp4 = out / f"{name}.mp4"
    if not mp4.is_file():
        print(f"no film at {mp4}")
        return 1
    review = out / "review"
    review.mkdir(parents=True, exist_ok=True)
    timings = json.loads((film / "timings.json").read_text())

    sheet = None
    if "contact" in steps:
        sheet = contact_sheet(mp4, timings, review / f"{name}_contact.png")
        print(f"contact sheet -> {sheet}")
    insta = None
    if "insta" in steps:
        insta = encode.upload_copy(mp4, out / f"{name}_instagram.mp4")
        print(f"instagram copy -> {insta}")

    # twelve frames out of the finished file, looked at one last time:
    # one select pass, not twelve seeks
    if "finals" in steps:
        total = timings["total_frames"]
        picks = [int(i * (total - 1) / 11) for i in range(12)]
        sel = "+".join(f"eq(n\\,{f})" for f in picks)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4),
                        "-vf", f"select='{sel}'", "-vsync", "0",
                        str(review / "final_%02d.png")], check=True)
        print(f"12 final frames -> {review}")

    info = encode.probe(mp4)
    report = {"film": str(mp4.relative_to(ROOT)),
              "instagram": str(insta.relative_to(ROOT)) if insta else None,
              "contact_sheet": str(sheet.relative_to(ROOT)) if sheet else None,
              "duration": float(info.get("format", {}).get("duration", 0)),
              "size_mb": round(int(info.get("format", {}).get("size", 0)) / 1e6, 2),
              "video": info.get("streams", [{}])[0] if info.get("streams") else {},
              "voice": timings.get("backend")}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    slug = sys.argv[1] if len(sys.argv) > 1 else "slinky"
    steps = tuple(a for a in sys.argv[2:] if not a.startswith("-")) or ("contact", "finals", "insta")
    sys.exit(main(slug, steps))
