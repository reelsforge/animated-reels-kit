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
    cw, ch = 300, 534
    sheet = Image.new("RGB", (cols * cw, rows * ch), "#101010")
    d = ImageDraw.Draw(sheet)
    tmp = out.parent / "_frame.png"
    for i, s in enumerate(shots):
        a, b = s["start_frame"], s["end_frame"]
        picks = [a + 2, (a + b) // 2, max(a, b - 3)][:per_shot]
        for k, f in enumerate(picks):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4),
                            "-vf", f"select=eq(n\\,{f})", "-vframes", "1", str(tmp)],
                           check=True)
            im = Image.open(tmp).convert("RGB").resize((cw // per_shot, ch - 22))
            x = (i % cols) * cw + k * (cw // per_shot)
            y = (i // cols) * ch
            sheet.paste(im, (x, y + 18))
        d.text(((i % cols) * cw + 4, (i // cols) * ch + 3),
               f"{s['id']}  {a}-{b}", fill="#FFD400")
    tmp.unlink(missing_ok=True)
    sheet.save(out)
    return out


def main(slug: str) -> int:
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

    sheet = contact_sheet(mp4, timings, review / f"{name}_contact.png")
    insta = encode.upload_copy(mp4, out / f"{name}_instagram.mp4")

    # twelve frames out of the finished file, looked at one last time
    for i in range(12):
        f = int(i * (timings["total_frames"] - 1) / 11)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4),
                        "-vf", f"select=eq(n\\,{f})", "-vframes", "1",
                        str(review / f"final_{i:02d}.png")], check=True)

    info = encode.probe(mp4)
    report = {"film": str(mp4.relative_to(ROOT)), "instagram": str(insta.relative_to(ROOT)),
              "contact_sheet": str(sheet.relative_to(ROOT)),
              "duration": float(info.get("format", {}).get("duration", 0)),
              "size_mb": round(int(info.get("format", {}).get("size", 0)) / 1e6, 2),
              "video": info.get("streams", [{}])[0] if info.get("streams") else {},
              "voice": timings.get("backend")}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "slinky"))
