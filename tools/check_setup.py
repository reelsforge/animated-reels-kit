#!/usr/bin/env python3
"""Is this machine ready to draw a film?

Checks the OS, Python, the SVG rasteriser, ffmpeg with libx264, every logical
font (and prints which family each one lands on), RAM and cores with a
recommended --workers value, free disk, the Python imports, and then renders
one frame and compares it with the reference still.

Every FAIL line prints its fix. Font stand-ins are WARN, not FAIL.
Exit code is 1 if anything FAILs.
"""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toon"))

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
rows: list[tuple[str, str, str]] = []


def check(name: str, status: str, detail: str = "", fix: str = "") -> None:
    rows.append((status, name, detail + (f"  ->  {fix}" if fix and status != PASS else "")))


def main() -> int:
    # -- OS and location ----------------------------------------------------
    try:
        osrel = Path("/etc/os-release").read_text()
        pretty = next((l.split("=", 1)[1].strip('"') for l in osrel.splitlines()
                       if l.startswith("PRETTY_NAME")), "unknown")
    except OSError:
        pretty = platform.platform()
    if platform.system() == "Linux":
        check("operating system", PASS, pretty)
    else:
        check("operating system", WARN, pretty,
              "the pipeline is tested on Ubuntu 24.04; other systems may differ")

    if str(ROOT).startswith("/mnt/"):
        check("project location", FAIL, str(ROOT),
              "move the project into the Linux home folder: caches are many times "
              "slower under /mnt and font lookup breaks")
    else:
        check("project location", PASS, str(ROOT))

    v = sys.version_info
    if v >= (3, 10):
        check("python", PASS, f"{v.major}.{v.minor}.{v.micro}")
    else:
        check("python", FAIL, f"{v.major}.{v.minor}", "install Python 3.10 or newer")

    # -- rasteriser ---------------------------------------------------------
    from toon.draw import raster
    rep = raster.report()
    if rep["backend"] == "rsvg":
        try:
            ver = subprocess.run([rep["rsvg_convert"], "--version"], capture_output=True,
                                 text=True, timeout=20).stdout.strip()
        except Exception:
            ver = "rsvg-convert"
        check("svg rasteriser", PASS, f"{ver} ({rep['rsvg_convert']})")
    elif rep["backend"] == "cairosvg":
        check("svg rasteriser", WARN, "cairosvg in-process fallback",
              "for pixel-identical output install librsvg2-bin and re-run")
    else:
        check("svg rasteriser", FAIL, "none found",
              "sudo apt install -y librsvg2-bin   (or pip install cairosvg)")

    # -- ffmpeg -------------------------------------------------------------
    ff = shutil.which("ffmpeg")
    if not ff:
        check("ffmpeg", FAIL, "not found", "sudo apt install -y ffmpeg")
    else:
        enc = subprocess.run([ff, "-hide_banner", "-encoders"], capture_output=True,
                             text=True).stdout
        has264 = "libx264" in enc
        ver = subprocess.run([ff, "-version"], capture_output=True, text=True).stdout.split("\n")[0]
        check("ffmpeg", PASS if has264 else FAIL, ver,
              "" if has264 else "ffmpeg has no libx264: install a build with x264")
        check("ffprobe", PASS if shutil.which("ffprobe") else FAIL,
              shutil.which("ffprobe") or "not found", "sudo apt install -y ffmpeg")

    # -- fonts --------------------------------------------------------------
    from toon import fonts
    for row in fonts.resolve_report():
        if row["status"] == "ok":
            check(f"font: {row['logical']}", PASS, row["family"])
        elif row["status"].startswith("WARN"):
            check(f"font: {row['logical']}", WARN, f"{row['family']} (stand-in)",
                  f"install the font package for {row['preferred']}, or put the file "
                  f"in {ROOT / 'fonts'}")
        else:
            check(f"font: {row['logical']}", FAIL, f"{row['family']} missing",
                  "sudo apt install -y fonts-mplus fonts-roboto-slab "
                  "fonts-courier-prime fonts-league-spartan fonts-gfs-didot "
                  "fonts-liberation fonts-dejavu-core")

    # -- machine ------------------------------------------------------------
    try:
        cores = os.cpu_count() or 1
        mem_gb = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    except (ValueError, OSError, AttributeError):
        cores, mem_gb = 1, 0.0
    workers = max(1, min(cores, int((mem_gb - 2.5) / 1.75) or 1))
    check("cpu cores", PASS, f"{cores}")
    check("memory", PASS if mem_gb >= 7.5 else WARN, f"{mem_gb:.1f} GB",
          "8 GB or more keeps four workers happy")
    check("recommended --workers", PASS, str(workers),
          "" if workers > 1 else "one worker: renders will be slow but correct")
    free_gb = shutil.disk_usage(ROOT).free / 1e9
    check("free disk", PASS if free_gb >= 8 else WARN, f"{free_gb:.0f} GB",
          "a full film writes about 2 GB of frames")

    # -- imports ------------------------------------------------------------
    for mod in ("numpy", "PIL", "PIL.ImageFilter"):
        try:
            __import__(mod)
            check(f"import {mod}", PASS, "")
        except Exception as exc:  # noqa: BLE001
            check(f"import {mod}", FAIL, str(exc), "pip install -r requirements.txt")

    # -- a real frame -------------------------------------------------------
    try:
        from toon.stage.render import frame_image, load_film
        film = load_film("toon.films.smoke_test.film")
        img = frame_image(film, 12, 1.0, [])
        out = ROOT / "films" / "smoke-test" / "out" / "check_frame.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out)
        ref = ROOT / "films" / "smoke-test" / "out" / "reference.png"
        if ref.is_file():
            import numpy as np
            a = np.asarray(img.convert("RGB"), dtype=np.int16)
            b = np.asarray(__import__("PIL.Image", fromlist=["Image"]).open(ref).convert("RGB"),
                           dtype=np.int16)
            if a.shape != b.shape:
                check("reference frame", WARN, "size differs from reference",
                      "re-render reference.png on this machine")
            else:
                diff = float(np.abs(a - b).mean())
                check("reference frame", PASS if diff < 6 else WARN,
                      f"mean pixel difference {diff:.2f}/255")
        check("renders a frame", PASS, str(out.relative_to(ROOT)))
    except Exception as exc:  # noqa: BLE001
        check("renders a frame", FAIL, f"{type(exc).__name__}: {exc}",
              "read the error above; it names the file and the fix")

    # -- report -------------------------------------------------------------
    width = max(len(r[1]) for r in rows)
    fails = 0
    for status, name, detail in rows:
        fails += status == FAIL
        print(f"{status:4}  {name:<{width}}  {detail}")
    counts = {s: sum(1 for r in rows if r[0] == s) for s in (PASS, WARN, FAIL)}
    print(f"\n{counts[PASS]} PASS, {counts[WARN]} WARN, {counts[FAIL]} FAIL")
    if fails:
        print("\nDo not go on while a line says FAIL.")
        return 1
    print("\nThis machine can draw a film.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
