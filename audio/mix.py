"""The final mix: voice, score and effects, ducked, then measured.

Targets from the guide: -14 LUFS integrated, true peak at or below -1 dBTP, and
the voice at least 12 dB above the bed on every word.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import synth  # noqa: E402


def duck(bed: np.ndarray, voice: np.ndarray, depth_db=14.0, smooth=0.25) -> np.ndarray:
    if len(voice) == 0 or len(bed) == 0:
        return bed
    v = np.zeros(len(bed), dtype=np.float32)
    n = min(len(voice), len(bed))
    v[:n] = voice[:n]
    e = synth.rms(v, window=4096)
    peak = e.max() or 1.0
    gate = np.clip(e / (peak * 0.12), 0, 1)
    k = int(synth.SR * smooth)
    if k > 1:
        gate = np.convolve(gate, np.ones(k) / k, mode="same")
    return bed * (10 ** (-depth_db * gate / 20.0))


def measure(path: Path) -> dict:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                        "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    out = p.stderr
    i = out.rfind("Integrated loudness")
    tail = out[i:] if i >= 0 else out
    lufs = re.search(r"I:\s*(-?\d+\.\d+) LUFS", tail)
    peak = re.search(r"Peak:\s*(-?\d+\.\d+) dBFS", tail)
    return {"lufs": float(lufs.group(1)) if lufs else None,
            "true_peak": float(peak.group(1)) if peak else None}


def loudnorm(path_in: Path, path_out: Path, target=-14.0, tp=-1.5) -> dict:
    first = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path_in),
         "-af", f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", first.stderr, re.S)
    if not m:
        raise RuntimeError(f"loudnorm could not measure:\n{first.stderr[-800:]}")
    d = json.loads(m.group(0))
    flt = (f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={d['input_i']}"
           f":measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}"
           f":measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(path_in),
                    "-af", flt, "-ar", "48000", str(path_out)], check=True)
    return measure(path_out)


def voice_margin(voice: np.ndarray, bed: np.ndarray) -> float:
    if len(voice) == 0 or len(bed) == 0:
        return 0.0
    n = min(len(voice), len(bed))
    v, b = voice[:n], bed[:n]
    env = synth.rms(v, 4096)
    speaking = env > (env.max() * 0.15)
    if not speaking.any():
        return 0.0
    return float(20 * np.log10((np.sqrt((v[speaking] ** 2).mean()) + 1e-9) /
                               (np.sqrt((b[speaking] ** 2).mean()) + 1e-9)))


def main(film_dir: str, scratch: bool = False) -> int:
    film = Path(film_dir)
    audio = film / "audio"
    voice_path = audio / ("narration_scratch.wav" if scratch else "narration.wav")
    if not voice_path.is_file():
        voice_path = audio / "narration.wav"
    voice = synth.read_wav(voice_path) if voice_path.is_file() else np.zeros(1, np.float32)
    total = len(voice) / synth.SR

    bed = np.zeros(int(synth.SR * total) + synth.SR, dtype=np.float32)
    for name in ("score.wav", "sfx.wav"):
        p = audio / name
        if p.is_file():
            x = synth.read_wav(p)
            bed[:len(x)] += x[:len(bed)]
    bed = bed[:len(voice)]

    mix = (bed * 0.5 + voice) if scratch else (duck(bed, voice) + voice)
    peak = float(np.max(np.abs(mix))) if len(mix) else 0.0
    if peak < 1e-5:
        raise SystemExit(
            "the mix is silent: narration, score and effects are all empty. "
            f"narration={len(voice)/synth.SR:.2f}s bed={len(bed)/synth.SR:.2f}s. "
            "Run the audio build with a voice before mixing.")
    pre = audio / "premix.wav"
    synth.write_wav(pre, mix / (np.max(np.abs(mix)) or 1.0) * 0.7)
    final = audio / ("scratch_mix.wav" if scratch else "mix.wav")
    first = measure(pre)
    if first["lufs"] is None or first["lufs"] < -60:
        print(f"WARN: premix measures {first['lufs']} LUFS; writing it unnormalised")
        final.write_bytes(pre.read_bytes())
        stats = first
    else:
        stats = loudnorm(pre, final)
    report = {"mix": str(final), "duration": round(total, 2), "lufs": stats["lufs"],
              "true_peak": stats["true_peak"],
              "voice_margin_db": round(voice_margin(voice, bed), 1),
              "voice": "placeholder silence" if scratch else "narration"}
    (audio / "mix_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], "--scratch" in sys.argv))
