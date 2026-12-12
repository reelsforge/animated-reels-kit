"""The score: a small warm loop for a 1945 shop, synthesised.

Tempo 96. A four-bar cycle of I-vi-IV-V in F, played on a triangle-ish lead
with a soft bass, low-passed so it sits behind a voice. The music stops dead
under the turn ("He never changed the spring") and comes back for the last line,
which is the rule the guide sets: music stops for the quiet turn and the joke.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import synth  # noqa: E402

BPM = 96
BEAT = 60.0 / BPM
CHORDS = [(174.61, 220.00, 261.63), (146.83, 174.61, 220.00),
          (130.81, 174.61, 220.00), (196.00, 246.94, 293.66)]   # F, Dm, Bb, C


def main(film_dir: str) -> int:
    film = Path(film_dir)
    timings = json.loads((film / "timings.json").read_text())
    total = timings["duration"]
    track = np.zeros(int(synth.SR * (total + 1.5)), dtype=np.float32)

    # where the music must not play: the quiet turn
    quiet = None
    for s in timings["shots"]:
        if s["line"] == 16:
            quiet = (s["start"], s["end"])
            break

    t = 0.0
    bar = 0
    while t < total:
        chord = CHORDS[bar % len(CHORDS)]
        for beat in range(4):
            at = t + beat * BEAT
            if quiet and quiet[0] - 0.15 <= at < quiet[1] + 0.35:
                continue
            # bass on 1 and 3
            if beat in (0, 2):
                b = synth.triangle(chord[0] / 2, BEAT * 1.6) * synth.env(
                    int(synth.SR * BEAT * 1.6), 0.01, 0.3, 0.35, 0.5)
                synth.place(track, synth.lowpass(b, 320), at, 0.20)
            # a plucked chord on every beat
            for k, f in enumerate(chord):
                lead = synth.triangle(f * (2 if k == 2 else 1), BEAT * 1.1)
                lead *= synth.env(int(synth.SR * BEAT * 1.1), 0.005, 0.25, 0.18, 0.6)
                synth.place(track, synth.lowpass(lead, 2200), at + k * 0.012, 0.075)
        t += 4 * BEAT
        bar += 1

    track = synth.reverb(track, mix=0.2, decay=0.25)
    # a tail that rings under the end card
    end = np.zeros(int(synth.SR * 1.5), dtype=np.float32)
    for f in CHORDS[0]:
        tail = synth.sine(f, 1.4) * synth.env(int(synth.SR * 1.4), 0.02, 0.4, 0.3, 0.6)
        synth.place(end, tail, 0.0, 0.10)
    synth.place(track, synth.reverb(end, 0.4, 0.5), max(0.0, total - 0.6), 0.9)

    synth.write_wav(film / "audio" / "score.wav", track)
    print(f"score: {len(track)/synth.SR:.1f}s, {bar} bars, music out {quiet}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "../films/slinky"))
