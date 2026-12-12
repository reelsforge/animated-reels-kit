"""The effects: one synthesised hit on every event frame in timings.json.

A spring sound is a metallic ring: a fast-decaying stack of inharmonic partials.
A thud is a low sine with a pitch drop. A till is two short bright clicks. The
paper is filtered noise. Every one is built here, so nothing is sampled.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import synth  # noqa: E402

FPS = 24


def spring_ring(base=520.0, dur=0.9, seed=3) -> np.ndarray:
    n = int(synth.SR * dur)
    out = np.zeros(n, dtype=np.float32)
    rnd = np.random.default_rng(seed)
    for k in range(7):
        f = base * (1 + 0.62 * k + rnd.uniform(-0.03, 0.03))
        part = synth.sine(f, dur) * np.exp(-np.linspace(0, 6 + k, n))
        out += part.astype(np.float32) * (0.5 ** k)
    return out * 0.5


def thud(dur=0.35) -> np.ndarray:
    return (synth.sweep(150, 55, dur) * synth.env(int(synth.SR * dur), 0.002, 0.2, 0.2, 0.7)
            * 0.9).astype(np.float32)


def tick(dur=0.09) -> np.ndarray:
    n = int(synth.SR * dur)
    x = synth.noise(dur, seed=7) * np.exp(-np.linspace(0, 12, n))
    return synth.highpass(x.astype(np.float32), 1800) * 0.7


def paper(dur=0.5) -> np.ndarray:
    n = int(synth.SR * dur)
    x = synth.noise(dur, seed=11) * np.exp(-np.linspace(0, 5, n))
    return synth.lowpass(x.astype(np.float32), 5200) * 0.5


def whoosh(dur=0.4) -> np.ndarray:
    n = int(synth.SR * dur)
    x = synth.noise(dur, seed=13)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    return synth.lowpass((x * env).astype(np.float32), 1400) * 0.45


def main(film_dir: str) -> int:
    film = Path(film_dir)
    timings = json.loads((film / "timings.json").read_text())
    total = timings["duration"]
    track = np.zeros(int(synth.SR * (total + 1.0)), dtype=np.float32)
    table = {"drop": thud(), "walk": spring_ring(620), "coil": spring_ring(700, 1.1),
             "refuse": thud(0.25), "shelf": tick(), "tilt": whoosh(),
             "walk2": spring_ring(560, 1.0), "rush": spring_ring(840, 0.7),
             "crowd": whoosh(0.6), "turn": spring_ring(300, 1.4),
             "last": spring_ring(680, 1.2)}
    placed = 0
    for eid, frame in timings["events"].items():
        sound = table.get(eid)
        if sound is None:
            continue
        synth.place(track, sound, frame / FPS, 0.55)
        placed += 1
    # a paper rustle on the two shots that show paper
    for s in timings["shots"]:
        if s["line"] in (11, 12):
            synth.place(track, paper(), s["start"] + 0.05, 0.25)
    synth.write_wav(film / "audio" / "sfx.wav", track)
    print(f"sfx: {placed} events on their frames, {len(track)/synth.SR:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "../films/slinky"))
