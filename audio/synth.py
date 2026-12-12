"""Sound, synthesised: no samples, no libraries, just numpy.

Everything the mix is made of comes from these few functions: oscillators, an
envelope, a one-pole filter, a noise source and a small reverb. That is enough
for a music bed and the handful of effects a 45-second cartoon needs, and it
keeps the promise that nothing is sampled from anyone else's recording.
"""
from __future__ import annotations

import math
import wave

import numpy as np

SR = 48000


def t_axis(seconds: float) -> np.ndarray:
    return np.arange(int(SR * seconds)) / SR


def sine(freq, seconds, phase=0.0) -> np.ndarray:
    return np.sin(2 * math.pi * freq * t_axis(seconds) + phase)


def triangle(freq, seconds) -> np.ndarray:
    x = (t_axis(seconds) * freq) % 1.0
    return 4 * np.abs(x - 0.5) - 1


def saw(freq, seconds) -> np.ndarray:
    return 2 * ((t_axis(seconds) * freq) % 1.0) - 1


def noise(seconds, seed=0) -> np.ndarray:
    return np.random.default_rng(seed).uniform(-1, 1, int(SR * seconds))


def sweep(f0, f1, seconds, kind="sine") -> np.ndarray:
    """A glide: the sound of something falling, or of a spring letting go."""
    n = int(SR * seconds)
    f = np.linspace(f0, f1, n)
    phase = np.cumsum(2 * math.pi * f / SR)
    if kind == "tri":
        return 4 * np.abs(((phase / (2 * math.pi)) % 1.0) - 0.5) - 1
    return np.sin(phase)


def env(n: int, attack=0.01, decay=0.1, sustain=0.7, release=0.2) -> np.ndarray:
    """ADSR over n samples, with times in fractions of the whole note."""
    a, d, r = (int(n * attack), int(n * decay), int(n * release))
    s = max(0, n - a - d - r)
    return np.concatenate([
        np.linspace(0, 1, max(a, 1)),
        np.linspace(1, sustain, max(d, 1)),
        np.full(s, sustain),
        np.linspace(sustain, 0, max(r, 1)),
    ])[:n]


def lowpass(x: np.ndarray, cutoff_hz: float, sr: int = SR) -> np.ndarray:
    """One-pole low pass. Cheap, and enough to take the edge off a saw."""
    a = math.exp(-2 * math.pi * cutoff_hz / sr)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def highpass(x: np.ndarray, cutoff_hz: float, sr: int = SR) -> np.ndarray:
    return x - lowpass(x, cutoff_hz, sr)


def reverb(x: np.ndarray, mix=0.25, decay=0.35) -> np.ndarray:
    """Three comb delays: a room, not a hall."""
    out = x.copy()
    for delay_ms, gain in ((37, 0.6), (53, 0.45), (71, 0.35)):
        d = int(SR * delay_ms / 1000)
        echo = np.zeros_like(x)
        echo[d:] = x[:-d] * gain * decay
        out += echo
    return out


def place(track: np.ndarray, sound: np.ndarray, at_seconds: float, gain=1.0) -> None:
    """Add a sound into a track at a time, clipped to the track's length."""
    i = int(SR * at_seconds)
    if i >= len(track):
        return
    n = min(len(sound), len(track) - i)
    track[i:i + n] += sound[:n] * gain


def write_wav(path, mono: np.ndarray) -> None:
    """Write 16-bit stereo: the same signal on both channels, peak-safe."""
    peak = float(np.max(np.abs(mono))) or 1.0
    x = mono / peak * 0.89
    data = np.stack([x, x], axis=1)
    pcm = (np.clip(data, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def read_wav(path) -> np.ndarray:
    """Read a wav and hand it back at this module's rate, whatever it was stored at."""
    with wave.open(str(path), "rb") as w:
        n, ch, sr = w.getnframes(), w.getnchannels(), w.getframerate()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if sr != SR and len(x) > 1:
        idx = np.linspace(0, len(x) - 1, int(len(x) * SR / sr))
        x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    return x


def rms(x: np.ndarray, window=2048) -> np.ndarray:
    """Short-time RMS, for the ducking envelope."""
    k = np.ones(window) / window
    return np.sqrt(np.convolve(x ** 2, k, mode="same"))
