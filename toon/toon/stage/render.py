"""The renderer.

    python -m toon.stage.render toon.films.<module>.film --still 120 -o /tmp/f.png
    python -m toon.stage.render toon.films.<module>.film --frames 0:300 --preview
    python -m toon.stage.render toon.films.<module>.film --workers 4

A frame is built as SVG from the film's shot code, rasterised, composited with
its background blur and its caption, and handed to ffmpeg. Nothing is sampled,
loaded or downloaded: the frame is a function of its frame number.
"""
from __future__ import annotations

import argparse
import importlib
import json
import multiprocessing as mp
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

from ..core import FPS, H, W, Caption, Scene
from ..draw import raster, svg
from . import captions, encode

_ROOT = Path(__file__).resolve().parents[3]
_FILM = None            # set in each worker


def load_film(module: str):
    mod = importlib.import_module(module)
    for name in ("FILM", "film"):
        if hasattr(mod, name):
            return getattr(mod, name)
    raise SystemExit(f"{module} does not export FILM")


def load_timings(film) -> dict:
    p = _ROOT / "films" / film.slug / "timings.json"
    if p.is_file():
        return json.loads(p.read_text())
    return {}


def split_layers(scene: Scene, cam):
    """Background (behind the focus plane) and foreground (on or in front of it).

    Far layers are rasterised on their own so the background can be blurred
    without touching the subject: that is the depth the house style asks for.
    """
    bg_layers = [l for l in scene.ordered() if l.z > cam.focus_z + 1e-6]
    fg_layers = [l for l in scene.ordered() if l.z <= cam.focus_z + 1e-6]
    return bg_layers, fg_layers


def compose(scene: Scene, cam, out_w: int, out_h: int):
    from PIL import Image, ImageFilter
    bg_layers, fg_layers = split_layers(scene, cam)

    bg_doc = svg.Doc(W, H, scene.background)
    for layer in bg_layers:
        for placed in layer.items:
            placed.render(bg_doc, cam)
    img = raster.rasterize(bg_doc.render(), out_w, out_h).convert("RGB")

    if bg_layers and cam.aperture > 0:
        mean_z = sum(l.z for l in bg_layers) / len(bg_layers)
        radius = cam.blur_radius(mean_z) * (out_w / W)
        if radius > 0.4:
            img = img.filter(ImageFilter.GaussianBlur(radius))

    if fg_layers:
        fg_doc = svg.Doc(W, H)
        for layer in fg_layers:
            for placed in layer.items:
                placed.render(fg_doc, cam)
        fg = raster.rasterize(fg_doc.render(), out_w, out_h)
        img = Image.alpha_composite(img.convert("RGBA"), fg).convert("RGB")
    return img


def frame_image(film, frame: int, scale: float = 1.0, chunks=None):
    shot = film.shot_at(frame)
    span = max(1, shot.end - shot.start)
    t = (frame - shot.start) / span
    scene, cam = shot.build(t, frame)
    out_w, out_h = int(W * scale), int(H * scale)
    img = compose(scene, cam, out_w, out_h)
    if chunks:
        cap = Caption(y=shot.caption_y if shot.caption_y is not None else 1560.0)
        img = captions.draw(img, cap, frame / FPS, chunks)
    return img


_CHUNKS: list = []


def _worker_init(module: str, chunks: list):
    global _FILM, _CHUNKS
    _FILM = load_film(module)
    _CHUNKS = chunks


def _render_one(job):
    frame, out_dir, scale = job
    img = frame_image(_FILM, frame, scale, _CHUNKS)
    img.save(Path(out_dir) / f"{frame:05d}.png", compress_level=1)
    return frame


def build_chunks(timings: dict) -> list:
    words = timings.get("words") or []
    return captions.group_words(words) if words else []


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="toon.stage.render")
    ap.add_argument("film", help="dotted module path, e.g. toon.films.slinky.film")
    ap.add_argument("--still", type=int, default=None, help="render one frame to -o")
    ap.add_argument("--frames", default=None, help="a:b frame range")
    ap.add_argument("--preview", action="store_true", help="half size, fast")
    ap.add_argument("--scale", type=float, default=None)
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--audio", default=None)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--crf", type=int, default=17)
    ap.add_argument("--keep-frames", action="store_true")
    ap.add_argument("--png-dir", default=None,
                    help="write frames here and keep them (for rendering in chunks)")
    ap.add_argument("--no-encode", action="store_true",
                    help="render frames only; encode later with tools/encode_frames.py")
    args = ap.parse_args(argv)

    film = load_film(args.film)
    chunks = build_chunks(load_timings(film))
    scale = args.scale if args.scale else (0.5 if args.preview else 1.0)
    total = film.total_frames()

    t0 = time.time()
    if args.still is not None:
        img = frame_image(film, args.still, scale, chunks)
        out = Path(args.out or (_ROOT / "films" / film.slug / "out" / f"still_{args.still:05d}.png"))
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out)
        print(f"still {args.still} -> {out} ({img.size[0]}x{img.size[1]}) "
              f"[{raster.backend()}] {time.time()-t0:.2f}s")
        return 0

    if args.frames:
        a, b = (int(x) for x in args.frames.split(":"))
    else:
        a, b = 0, total
    b = min(b, total)
    frames = list(range(a, b))
    out_dir = Path(args.out or (_ROOT / "films" / film.slug / "out"))
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.png_dir:
        frames_dir = Path(args.png_dir)
        frames_dir.mkdir(parents=True, exist_ok=True)
    else:
        frames_dir = Path(tempfile.mkdtemp(prefix="toonframes-"))

    audio = Path(args.audio) if args.audio else None
    if audio is None:
        for cand in (_ROOT / "films" / film.slug / "audio" / "mix.wav",
                     _ROOT / "films" / film.slug / "audio" / "scratch_mix.wav"):
            if cand.is_file():
                audio = cand
                break

    jobs = [(f, str(frames_dir), scale) for f in frames]
    workers = max(1, args.workers)
    print(f"rendering {len(frames)} frames at scale {scale} with {workers} worker(s) "
          f"[{raster.backend()}]", flush=True)
    if workers == 1:
        _worker_init(args.film, chunks)
        for i, job in enumerate(jobs):
            _render_one(job)
            if i % 48 == 0:
                print(f"  {i}/{len(jobs)}", flush=True)
    else:
        ctx = mp.get_context("fork") if hasattr(os, "fork") else mp.get_context("spawn")
        with ctx.Pool(workers, initializer=_worker_init,
                      initargs=(args.film, chunks)) as pool:
            for i, _ in enumerate(pool.imap_unordered(_render_one, jobs, chunksize=4)):
                if i % 48 == 0:
                    print(f"  {i}/{len(jobs)}", flush=True)

    if args.no_encode:
        print(f"{len(frames)} frames -> {frames_dir} ({time.time()-t0:.1f}s)")
        return 0

    name = film.slug.replace("-", "_")
    mp4 = out_dir / f"{name}.mp4"
    encode.encode(frames_dir, mp4, fps=FPS, crf=args.crf, audio=audio, start_number=a)
    print(f"film -> {mp4} ({time.time()-t0:.1f}s)")
    if not args.keep_frames and not args.png_dir:
        shutil.rmtree(frames_dir, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
