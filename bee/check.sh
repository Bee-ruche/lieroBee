#!/bin/sh
# lieroBee's quick check, for a worker, in the project's sandbox (bee/sandbox/): builds src/*.c with the judge's own
# harness (bee/judge/execution.c, as bee/judge/build.sh does), plays every script, then all of them again last first
# (the harness checks that each step shows the same screen), and compares each step's screen with the reference digests
# (bee/judge/reference/). It prints, per script, the steps drawn right, the first step missed, and frames_missed, the
# judge's figure (held-out scripts included: their seals are public, their frames are not), then frames_missed_<scene> for
# each scene, the figures a task's goal names (hive/charter.md, "What counts as progress"). It also says what the judge
# would refuse before it measures anything: an external name without the prefix liero_, a call outside memory and
# strings, every construct the judge's reading of the compiled code counts as a suspect (bee/check/suspects.py and
# analysis.py, the hive's own, copied from the commit the project pins: the same reading, and for each byte sequence
# where it is, its function and C line), and a game that leaves state for the next (the harness
# stops: played again, a script draws differently).
# Writes in $TMPDIR (or /tmp) alone. Exit 0 when all is well, 1 otherwise.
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
status=0
# The judge's namespace and its list of allowed calls (bee/judge/project.py, the hive's tools/judge/analysis.py).
allowed=" memcpy memmove memset memcmp malloc calloc realloc free strlen abort __assert_fail __stack_chk_fail __memcpy_chk __memmove_chk __memset_chk _GLOBAL_OFFSET_TABLE_ "
for o in "$out"/obj/*.o; do
  for s in $(nm -u "$o" | awk '{print $NF}'); do
    case "$s" in liero_*) ;; *) case "$allowed" in *" $s "*) ;; *) echo "REFUSED by the judge: $(basename "$o") calls $s"; status=1;; esac;; esac
  done
  for s in $(nm -g --defined-only "$o" | awk '{print $NF}'); do
    case "$s" in liero_*) ;; *) echo "REFUSED by the judge: $(basename "$o") defines $s, without the prefix liero_"; status=1;; esac
  done
done
rm -rf "$out/sources"; mkdir -p "$out/sources/src" "$out/sources/include"  # the judged files (project.py: SOURCES)
for f in src/*.c src/*.h; do if [ -f "$f" ]; then cp "$f" "$out/sources/src/"; fi; done
cp include/liero.h "$out/sources/include/"
if ! python3 -B bee/check/suspects.py "$out" --sources "$out/sources" --prefix liero_ > "$out/suspects.txt"; then
  cat "$out/suspects.txt"; echo "the reading of the compiled code could not run (its message above)"; status=1
elif ! grep -qx "SUSPECTS 0" "$out/suspects.txt"; then
  sed "s/^SUSPECT /REFUSED by the judge: suspect /" "$out/suspects.txt"
  echo "(the project requires none: change the code each one comes from; a byte sequence spelled by chance across two"
  echo "instructions or inside a constant goes away when that code compiles differently, hive/charter.md, \"The contract\")"
  status=1
fi
python3 bee/check/bundle.py bee/data bee/judge/scripts "$out/in"
if ! printf 'verify %s %s\n' "$out/in" "$out/res" | "$out/execution"; then
  echo "REFUSED by the judge: the harness stopped (its message above): a crash, or a game that leaves state for the next"
  echo "(the harness plays every script again, last first, and each step must show the same screen)"
  exit 1
fi
python3 bee/check/compare.py bee/judge/reference "$out/res"
exit $status
