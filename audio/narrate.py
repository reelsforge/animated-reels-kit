"""Narration: a local voice, per line, with the durations the picture is cut to.

Three backends, in order of preference:

  kokoro    the voice the guide specifies. Runs locally on CPU, no API, no key.
  espeak    the system synthesiser, for a machine without the model. Plain, and
            obviously a placeholder to anyone listening.
  silent    no voice at all: exact durations at the guide's speaking rate, so
            the timing layer, the shots and the captions can all be built and
            tested before the voice exists. The mix says it is a placeholder.

Nothing here calls a network service.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 24000
WORDS_PER_SECOND = 2.9        # the guide's measured rate for this style


def _write(path: Path, samples: np.ndarray, sr: int = SR) -> float:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return len(samples) / sr


def _kokoro_available() -> bool:
    try:
        import kokoro  # noqa: F401
        import soundfile  # noqa: F401
        return True
    except Exception:
        return False


def _espeak_available() -> bool:
    return shutil.which("espeak-ng") is not None or shutil.which("espeak") is not None


def _why_unavailable(mod: str) -> str:
    try:
        __import__(mod)
        return f"{mod}: imported"
    except Exception as exc:                      # noqa: BLE001
        return f"{mod}: {type(exc).__name__}: {exc}"


def pick_backend(requested: str = "auto", verbose: bool = True) -> str:
    """Choose the voice. A fallback says why: a silent film must never be a surprise."""
    if requested != "auto":
        return requested
    if _kokoro_available():
        return "kokoro"
    if verbose:
        import sys as _sys
        print("kokoro is not usable here, so the narration falls back. Reasons:",
              file=_sys.stderr)
        for mod in ("kokoro", "soundfile", "torch"):
            print("  " + _why_unavailable(mod), file=_sys.stderr)
    if _espeak_available():
        return "espeak"
    return "silent"


# -- kokoro -----------------------------------------------------------------

_PIPE = None


def _kokoro_say(text: str, voice: str, speed: float, out: Path) -> float:
    global _PIPE
    import soundfile as sf
    from kokoro import KPipeline
    if _PIPE is None:
        _PIPE = KPipeline(lang_code="a")      # American English, CPU
    chunks = []
    for _, _, audio in _PIPE(text, voice=voice, speed=speed):
        chunks.append(audio)
    if not chunks:
        raise RuntimeError(f"kokoro produced no audio for {text!r}")
    audio = np.concatenate([np.asarray(c, dtype=np.float32) for c in chunks])
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out), audio, SR)
    return len(audio) / SR


# -- espeak -----------------------------------------------------------------

def _espeak_say(text: str, out: Path, speed: float) -> float:
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    out.parent.mkdir(parents=True, exist_ok=True)
    wpm = int(175 * speed)
    subprocess.run([exe, "-v", "en-us", "-s", str(wpm), "-w", str(out), text],
                   check=True, capture_output=True)
    return _duration(out)


# -- silent -----------------------------------------------------------------

def _silent_say(text: str, out: Path, speed: float) -> float:
    words = len(text.split())
    seconds = max(0.4, words / (WORDS_PER_SECOND * speed))
    return _write(out, np.zeros(int(SR * seconds), dtype=np.float32))


def _duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def speak(text: str, out: Path, backend: str, voice="af_heart", speed=1.0) -> float:
    if backend == "kokoro":
        return _kokoro_say(text, voice, speed, out)
    if backend == "espeak":
        return _espeak_say(text, out, speed)
    return _silent_say(text, out, speed)


def build(plan_path: Path, film_dir: Path, backend="auto", scratch=False) -> dict:
    """Speak every line in the plan and write the narration track and manifest."""
    plan = json.loads(Path(plan_path).read_text())
    slug = plan["slug"]
    backend = pick_backend(backend)
    voice_dir = Path(film_dir) / "audio" / "voice"
    segments = []
    track = []
    cursor = 0.0
    gap_default = plan.get("gap", 0.18)
    for i, seg in enumerate(plan["segments"]):
        text = seg["text"]
        wav = voice_dir / f"{i:02d}.wav"
        dur = speak(text, wav, backend, plan.get("voice", "af_heart"), seg.get("speed", 1.0))
        gap = seg.get("gap", gap_default)
        segments.append({"index": i, "text": text, "start": round(cursor, 3),
                         "duration": round(dur, 3), "gap": gap,
                         "wav": str(wav.relative_to(Path(film_dir)))})
        # pad only up to where this line starts: the track already holds
        # everything spoken so far, so the pad is the remainder, not a fresh
        # copy of the whole timeline
        have = sum(len(x) for x in track)
        pad = int(SR * cursor) - have
        if pad > 0:
            track.append(np.zeros(pad, dtype=np.float32))
        track.append(_resample(_read(wav), dur))
        cursor += dur + gap
    total = cursor
    narration = np.concatenate(track) if track else np.zeros(1, dtype=np.float32)
    pad = int(SR * total) - len(narration)
    if pad > 0:
        narration = np.concatenate([narration, np.zeros(pad, dtype=np.float32)])
    out = Path(film_dir) / "audio" / ("narration.wav" if not scratch else "narration_scratch.wav")
    _write(out, narration)
    manifest = {"backend": backend, "segments": segments, "duration": round(total, 3),
                "narration": str(out), "voice": plan.get("voice", "af_heart")}
    (Path(film_dir) / "audio" / "narration.json").write_text(json.dumps(manifest, indent=1))
    return manifest


def _read(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if sr != SR:                                   # linear resample to our rate
        idx = np.linspace(0, len(x) - 1, int(len(x) * SR / sr))
        x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    return x


def _resample(x: np.ndarray, want_seconds: float) -> np.ndarray:
    want = int(SR * want_seconds)
    if want <= 0 or len(x) == 0:
        return np.zeros(max(want, 1), dtype=np.float32)
    idx = np.linspace(0, len(x) - 1, want)
    return np.interp(idx, np.arange(len(x)), x).astype(np.float32)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("film")
    ap.add_argument("--backend", default="auto")
    ap.add_argument("--scratch", action="store_true")
    a = ap.parse_args()
    print(json.dumps(build(Path(a.plan), Path(a.film), a.backend, a.scratch), indent=1))
