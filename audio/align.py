"""Word timings, shot frames and event frames: the file the picture is cut to.

Input: the narration manifest and the plan (which says how many shots each line
is cut into, and where the sound-and-picture hits are).
Output: films/<slug>/timings.json

Line boundaries are exact, because the line durations come from the audio
itself. Word times inside a line are measured with a local Whisper pass when
faster-whisper is installed, and otherwise estimated by syllable weight and
punctuation.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FPS = 24
VOWELS = "aeiouy"


def syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1
    n, prev = 0, False
    for ch in w:
        is_v = ch in VOWELS
        if is_v and not prev:
            n += 1
        prev = is_v
    if w.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def estimate_words(text: str, start: float, duration: float) -> list[dict]:
    toks = text.split()
    if not toks:
        return []
    weights = []
    for w in toks:
        wt = float(syllables(w))
        if w.endswith((".", "!", "?")):
            wt += 3.0
        elif w.endswith((",", ";", ":")):
            wt += 1.5
        weights.append(wt)
    total = sum(weights)
    out, t = [], start
    for w, wt in zip(toks, weights):
        d = duration * wt / total
        out.append({"word": w, "start": round(t, 3), "end": round(t + d * 0.86, 3)})
        t += d
    return out


def whisper_words(wav: str) -> list[dict] | None:
    try:
        from faster_whisper import WhisperModel
    except Exception:
        return None
    try:
        model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(wav, word_timestamps=True, language="en")
        words = []
        for s in segs:
            for w in (s.words or []):
                words.append({"word": w.word.strip(), "start": round(w.start, 3),
                              "end": round(w.end, 3)})
        return words or None
    except Exception:
        return None


def main(film_dir: str, use_whisper: bool = True) -> int:
    film = Path(film_dir)
    manifest = json.loads((film / "audio" / "narration.json").read_text())
    plan = json.loads((film / "film.json").read_text())

    words, lines = [], []
    for seg in manifest["segments"]:
        measured = whisper_words(seg["wav"]) if use_whisper else None
        seg_words = measured or estimate_words(seg["text"], seg["start"], seg["duration"])
        for w in seg_words:
            w["line"] = seg["index"]
        words.extend(seg_words)
        lines.append({"index": seg["index"], "text": seg["text"], "start": seg["start"],
                      "end": round(seg["start"] + seg["duration"], 3),
                      "gap": seg.get("gap", 0.0)})

    shots, sid = [], 0
    for line in lines:
        line_words = [w for w in words if w["line"] == line["index"]]
        n = max(1, int(plan["segments"][line["index"]].get("shots", 1)))
        n = min(n, max(1, len(line_words)))
        cuts = [round(k * len(line_words) / n) for k in range(n)] + [len(line_words)]
        for k in range(n):
            sid += 1
            a, b = cuts[k], cuts[k + 1]
            start_t = line_words[a]["start"] if a < len(line_words) else line["start"]
            end_t = (line_words[b]["start"] if b < len(line_words)
                     else line["end"] + line["gap"])
            shots.append({"id": f"S{sid}", "line": line["index"],
                          "words": " ".join(w["word"] for w in line_words[a:b]),
                          "start": round(start_t, 3), "end": round(end_t, 3),
                          "start_frame": int(round(start_t * FPS)),
                          "end_frame": int(round(end_t * FPS))})

    plan_path = Path(__file__).parent / "plans" / f"{plan['slug']}.json"
    ev_source = (json.loads(plan_path.read_text()).get("events", [])
                 if plan_path.is_file() else plan.get("events", []))
    events = {}
    for ev in ev_source:
        line_words = [w for w in words if w["line"] == ev["line"]]
        hit = next((w for w in line_words
                    if w["word"].lower().startswith(ev.get("w", "").lower())), None)
        if hit is None:
            continue
        t = hit["start"] if ev.get("edge", "start") == "start" else hit["end"]
        events[ev["id"]] = int(round((t + ev.get("offset", 0.0)) * FPS))

    duration = manifest["duration"]
    out = {"slug": plan["slug"], "fps": FPS, "duration": duration,
           "total_frames": int(round(duration * FPS)),
           "backend": manifest["backend"], "voice": manifest.get("voice"),
           "lines": lines, "words": words, "shots": shots, "events": events}
    (film / "timings.json").write_text(json.dumps(out, indent=1))
    print(f"{len(words)} words, {len(shots)} shots, {len(events)} events, "
          f"{duration:.2f}s ({out['total_frames']} frames), voice: {manifest['backend']}")
    if manifest["backend"] == "silent":
        print("NOTE: narration is a silent placeholder with exact durations.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "../films/slinky"))
