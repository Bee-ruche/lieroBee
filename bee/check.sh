#!/bin/sh
# lieroBee's quick check, for a worker, in the project's sandbox (bee/sandbox/): builds src/*.c with the judge's own
# harness (bee/judge/execution.c, as bee/judge/build.sh does), plays every script, and compares each step's screen
# with the reference digests (bee/judge/reference/). It prints, per script, the steps drawn right, the first step
# missed, and frames_missed, the judge's figure (held-out scripts included: their digests are public, their frames
# are not). Writes in $TMPDIR (or /tmp) alone. Exit 0 when it ran, whatever the figure; 1 if the build failed.
#   sh bee/check.sh                 everything
#   python3 bee/check/frames.py ... a step's frames as PNG (see that file)
set -eu
out="${TMPDIR:-/tmp}/lierobee-check"
mkdir -p "$out"
rm -f "$out"/obj/*.o "$out"/execution 2>/dev/null || true
mkdir -p "$out/obj" "$out/in/s" "$out/res"
for f in src/*.c; do
  cc -O2 -g -std=gnu11 -fno-strict-aliasing -Iinclude -Isrc -c "$f" -o "$out/obj/$(basename "$f" .c).o"
done
cc -O2 -g -std=gnu11 -D_GNU_SOURCE -Wall -Wextra -Iinclude -Ibee/judge bee/judge/execution.c bee/judge/sha256.c \
  "$out"/obj/*.o -o "$out/execution"
python3 bee/check/bundle.py bee/data bee/judge/scripts "$out/in"
printf 'verify %s %s\n' "$out/in" "$out/res" | "$out/execution"
python3 bee/check/compare.py bee/judge/reference "$out/res"
