#!/usr/bin/env bash
# Voice, timings, score, effects and the mix, in the order the guide specifies.
#   ./build.sh ../films/slinky --scratch     voice + timings + a plain bed
#   ./build.sh ../films/slinky               the final mix, voice kept
#   ./build.sh ../films/slinky --renarrate   re-record after a script change
set -euo pipefail
cd "$(dirname "$0")"
FILM="${1:?usage: build.sh ../films/<slug> [--scratch] [--renarrate]}"
SLUG="$(basename "$FILM")"
SCRATCH=""
RENARRATE=""
for a in "$@"; do
  [ "$a" = "--scratch" ] && SCRATCH="--scratch"
  [ "$a" = "--renarrate" ] && RENARRATE="1"
done
mkdir -p "$FILM/audio"

if [ ! -f "$FILM/audio/narration.json" ] || [ -n "$RENARRATE" ]; then
  python3 narrate.py "plans/${SLUG}.json" "$FILM"
fi

# The mix is cut to the narration track. If it is not there, say so here with
# the directory listing, rather than letting a silent mix surface four steps on.
if [ ! -f "$FILM/audio/narration.wav" ]; then
  echo "FAIL: no narration.wav in $FILM/audio. Contents:" >&2
  ls -la "$FILM/audio" >&2
  exit 1
fi
python3 align.py "$FILM"
python3 "score_${SLUG%%-*}.py" "$FILM"
python3 "sfx_${SLUG%%-*}.py" "$FILM"
python3 mix.py "$FILM" ${SCRATCH}
echo "sound ready: $FILM/audio"
