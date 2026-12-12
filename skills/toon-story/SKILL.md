---
name: toon-story
description: Write the story, the fact sheet, the script and the shot list for a code-drawn cartoon reel. Use before any drawing starts. Output is one file, films/<slug>/film.json, plus a summary for approval.
---

# toon-story: the story, facts, script and shot list

You are the writer and director. The output of this skill is one file,
`films/<slug>/film.json`, plus a short summary for the user to approve. Nothing
is drawn or rendered here.

The worked example is `films/slinky/film.json`. Read it before writing a new one
and match its structure exactly.

## 1. Pick the story

The films that work are true business or history stories with a twist, told
about one active person, that end on a lesson the page owner sells. The page is
about making brands famous, so the last line should be a truth about branding,
marketing or selling.

A story qualifies only if all of these hold:

- It is true and checkable. A named person, a year, at least three hard numbers
  (price, quantity, time).
- One line can state the twist: something worthless, ignored or laughed at
  wins. Slinky: "a spring that was useless at its job became a toy because a man
  built a board and let it walk."
- The opening image is strange or extreme by itself, with no explanation.
- Every beat can be shown with objects and faces. If a beat is an abstract idea
  (strategy, positioning, "the market shifted"), it does not qualify.
- It can be staged with the cast, props and sets that exist (section 5), or the
  user has supplied drawings for the new ones. Say plainly which it is.

Offer two or three candidate stories in one line each with the twist and the
closing lesson, recommend one, and write that one unless the user picks another.

## 2. Fact sheet first

Before writing any narration, write `facts_to_verify`: every claim the script
will make (dates, prices, quantities, names, places, the order of events), each
with a source. Use web search. Then run the fact check:

- A number sources disagree on becomes a safe wording ("hundreds", "more than a
  million") or is dropped.
- A claim with no source is removed, however good it sounds.
- Record the result in `fact_check`: date, safe_numbers, dropped, verdict.

Never invent a quote, a number or a detail. If the real story lacks a beat you
want, restructure; do not fabricate. A quote lifted from a newspaper is still a
quote: paraphrase it in the narration unless the source is the person's own
words and you are certain of the wording.

## 3. Write the script

- Length: 12-20 lines. About 2.9 spoken words per second with the comic pauses
  this style uses: 115-130 words for 40-45 seconds, 170-180 for 60 seconds.
  Shorter is faster to produce; default to 40-45 seconds.
- Line 1, the hook (done by 4 seconds): the strangest true moment, present
  tense, with a number.
- Line 2: jump back. Who this is, in one line, as an underdog.
- Middle: what they did, in small physical steps. Short sentences. Fragments
  are good: "Two years. Eighty feet of steel. Ninety-eight coils."
- One running gag that pays off three times. Slinky: it walks.
- The rise: three quick escalations, each one line.
- The turn: one quiet line that reframes everything. "He never changed the
  spring. Not once."
- Last line: the lesson, as a plain sentence the viewer can repeat. Then an end
  card of two short lines.
- Present tense throughout. No adjectives doing the work of a picture. At least
  three numbers per 100 words.
- Every clause must be something a viewer can see. For each sentence ask "what
  is on screen?" If the answer is "the narrator talking", rewrite it.
- Read each line aloud for the text-to-speech voice: no tongue twisters, no
  brackets, no abbreviations, years written so they can be spoken.

## 4. Shot list

One shot per sentence or clause, 1-3 seconds each, about 1.5 shots per line. A
45-second film is 18-22 shots; 60 seconds is about 30.

Each shot has: `id` (S1...), `line`, `framing`, `on_screen`, `expression`,
`action`, `camera`, `set`.

Rules that come from the reference film and from mistakes already made:

- The camera always moves: a push-in or a pull-out on every shot. The only
  exceptions are deliberate dead-still holds for a joke (at most two per film).
- Alternate framings: close-up of a face, insert of an object, wide of a room.
  Never three of the same in a row.
- One idea per shot. One thing moves; it moves fast (2-3 frames) and holds.
- Hard cuts by default. Mark a whip only on a change of place or time.
- Faces need a reason to change: write the expression before and after, and the
  word it changes on.
- No hands doing things in close-up. Objects move by themselves.
- On-screen lettering is written out exactly in `on_screen`, is at most four
  words, and must be historically true (a real date, a real price).
- Repeat one framing later for meaning.
- Leave the bottom fifth of the frame free: captions sit there.

Also fill in `cast`, `colour_script` (one palette note per sequence) and
`end_card`.

## 5. What exists (a film that uses only these is the fast route)

Cast: the hero (bust with tired, idea, grin, blink, worried, proud, flat;
figure with stand, hold, look_down, point), a department store buyer
(sceptical, impressed), a child hugging a box, a shopper crowd.

Props: coil spring (coil, walk, stretch), carton, stairs, sloped board, price
sign, paper tag, year card, newspaper, order form, rubber stamp, banknote, coin,
clipboard, booklet, tick, gold star, riveted steel plate, end card.

Sets: shipyard workshop at night, department store, living room with a
staircase, plain stage.

A story that needs a person, object or place not on this list needs a drawing of
it, or must be restaged. Say what is missing before writing, not after.

## 6. Hand over

1. Run `python3 tools/new_film.py <slug>` if the film folder does not exist.
2. Write `films/<slug>/film.json`.
3. Write `audio/plans/<slug>.json` with one segment per line and the sound
   events.
4. Report the script gate: word count, estimated length, hook word count,
   numbers per 100 words, shot count, any clause you could not make visible, any
   fact left unverified.
5. Show the user the title, the numbered script and the end card, and ask for
   approval. Do not start production before the user approves the script: a
   script change after narration costs a full re-time of the film.
