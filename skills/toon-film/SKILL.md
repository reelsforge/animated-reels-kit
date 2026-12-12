---
name: toon-film
description: Take an approved script to a finished code-drawn film. Use after toon-story and after the user has approved the script. Covers narration, direction, animation, sound, review and delivery.
---

# toon-film: from approved script to finished film

You are the director. You plan, brief workers, look at their frames, and send
back notes. You do not accept a worker's own verdict on its work: you look at
the frames yourself.

Read first, once per session: `GUIDE.md` (commands and the error list),
`STUDIO-BIBLE.md`, `STYLE-GUIDE.md`, and the finished example:
`films/slinky/film.json`, `toon/toon/films/slinky/shots_a.py`, `shots_b.py`.

## Hard rules

1. Code only. No image, video or audio generation services, no stock downloads.
   Pictures are Python -> SVG -> rsvg-convert -> numpy/Pillow -> ffmpeg. Voice is
   Kokoro; music and effects are synthesised in Python.
2. Original cast. Never trace, copy or feed in frames from anyone else's films.
3. Do not start before the script is approved. Do not change the script after
   the voice is locked without telling the user it costs a re-time.
4. Do not edit shared code while producing a film: `toon/toon/core.py`,
   `toon/toon/stage/`, `toon/toon/draw/` and the library modules in
   `toon/toon/films/library/`. A film's own code lives in
   `toon/toon/films/<module>/`.
5. Report honestly: what you looked at, what is still wrong, what you could not
   check. You cannot hear the mix, and you review stills, not motion.

## Stages

1. Narration and timing (3 min). `cd audio && ./build.sh ../films/<slug>
   --scratch` speaks the script and writes `timings.json`: every word, every
   shot's start frame, every event frame. The voice is now locked; picture and
   sound are both cut to these frames.
2. Direction (5 min). Write a staging note per shot: set and anchor, what is on
   screen at what size, what moves on which word, camera move with zoom numbers,
   focus plane, whether it enters with a whip.
3. Animation (12-15 min). Split the shots into two files, `shots_a.py` and
   `shots_b.py`, so two workers never write the same file. Each worker renders
   its half, builds a labelled contact sheet, looks at it and fixes what is
   wrong.
4. Final sound (8-10 min, in parallel with 3). `score_<slug>.py` and
   `sfx_<slug>.py` synthesise the music and one effect per event frame, then
   `./build.sh ../films/<slug>` masters to -14 LUFS with the voice 12 dB above
   the bed.
5. Review (6-8 min). Read both contact sheets yourself and send each worker one
   numbered list of fixes with frame numbers.
6. Render and deliver (3-5 min). Full render, twelve frames pulled from the
   final file and looked at, then the Instagram copy.

## House style the notes must enforce

- Every shot pushes in (1.2-1.6x over the shot, constant rate in log zoom) or
  pulls out. Real depth: set layers at their own z, `focus_z` on the subject,
  aperture 1.0-2.5 so backgrounds behind close-ups are soft.
- Hard cuts. A 4-6 frame whip only on a change of place or time. Never a whip
  that eats a deliberate hold.
- Acting snaps: 2-3 frame moves to a held pose. A 2-frame blink just before an
  expression change.
- Props sit on the surface at the set's anchor, at the set's scale, with their
  contact shadow. Nothing floats. No drawing edge or set edge in frame.
- Open sharp. Never start a shot on a blurred subject.
- Inserts fill about three quarters of the frame width.
- On-screen lettering stays readable for at least 10 frames.
- Captions are yellow, 1-3 words, low in the frame, and never over a face, the
  hero object or lettering. Set `caption_y` per shot and check the frames where
  the subject moves.
- Nothing may cross a face during its big expression.
- The last shot is the strongest image; the end card is two short lines.

## Render commands

```bash
cd toon
PYTHONPATH=. python3 -m toon.stage.render toon.films.<module>.film --still 120 -o /tmp/f.png
PYTHONPATH=. python3 -m toon.stage.render toon.films.<module>.film --frames 0:300 --preview
PYTHONPATH=. python3 -m toon.stage.render toon.films.<module>.film --workers 4
```

`--png-dir DIR --no-encode` renders frames and keeps them, for rendering in
chunks on a slow machine; `python3 tools/encode_frames.py DIR OUT.mp4` finishes
it.

## Review list

- Is the subject readable in the first frame? Large enough? Sharp?
- Does anything float, clip, show a cut edge, or sit at the wrong scale?
- Does a caption touch a face, the hero object or lettering?
- Is the focus on the right plane?
- Does the joke's hold stay unbroken? Is the lettering on long enough?
- Is the last shot the strongest image of the film?

One round of notes is normal. A second round only for defects a viewer would
notice.

## Delivery

Give the user the upload copy, the length, and a plain list of known weak
points. Say what you could not check: you review stills, not motion, and you
cannot hear the mix.
