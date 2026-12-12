"""PNG frames + a WAV mix -> an mp4, with ffmpeg."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


def encode(frames_dir: Path, out_path: Path, fps: int = 24, crf: int = 17,
           audio: Path | None = None, start_number: int = 0,
           preset: str = "medium", quiet: bool = True) -> Path:
    frames_dir, out_path = Path(frames_dir), Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error" if quiet else "info",
           "-framerate", str(fps), "-start_number", str(start_number),
           "-i", str(frames_dir / "%05d.png")]
    has_audio = audio is not None and Path(audio).is_file()
    if has_audio:
        cmd += ["-i", str(audio)]
    cmd += ["-c:v", "libx264", "-preset", preset, "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-r", str(fps)]
    if has_audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", str(out_path)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg encode failed:\n{p.stderr[-1500:]}")
    return out_path


def upload_copy(src: Path, dst: Path, crf: int = 20) -> Path:
    """The Instagram copy: same picture, smaller, faststart."""
    src, dst = Path(src), Path(dst)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src),
           "-c:v", "libx264", "-crf", str(crf), "-preset", "medium",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", str(dst)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg upload copy failed:\n{p.stderr[-1500:]}")
    return dst


def probe(path: Path) -> dict:
    cmd = ["ffprobe", "-v", "error", "-show_entries",
           "format=duration,size,bit_rate:stream=codec_name,width,height,r_frame_rate,channels",
           "-of", "json", str(path)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        return {}
    return json.loads(p.stdout)
