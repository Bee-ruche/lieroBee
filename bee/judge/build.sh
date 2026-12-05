#!/bin/sh
# Build of a variant (A = the tip, B = a candidate) of lieroBee for the hive's common judge, INSIDE the container
# without network. Run by the common judge as BUILD of the TIP's bee/judge/project.py says: nothing of Liero runs here,
# it compiles.
#
# Usage: build.sh <sources> <tooling> <output>
#   <sources>  the variant's src/*.c, src/*.h and include/liero.h (read-only)
#   <tooling>  copy of the TIP: bee/judge, and its include/liero.h in base/include/
#   <output>   writable folder: obj/ (one object per .c file of src/) and execution
#
# The harness is compiled with the TIP's liero.h, never the candidate's: a macro slipped into a candidate's header
# cannot rewrite the harness. Each src/*.c is compiled on its own, with the variant's own headers; two files of the
# same name cannot exist in one folder, so obj/<name>.o is one object per translation unit, as the judge asks.
set -eu
umask 000  # the host (another user) must be able to delete what the container writes

sources="$1"
tooling="$2"
output="$3"

mkdir -p "$output/obj"
for f in "$sources"/src/*.c; do
  [ -f "$f" ] || continue
  name=$(basename "$f" .c)
  cc -O2 -g -std=gnu11 -fno-strict-aliasing -I"$sources/include" -I"$sources/src" -c "$f" -o "$output/obj/$name.o"
done
set -- "$output"/obj/*.o
[ -f "$1" ] || { echo "build: no object (src/*.c is empty)" >&2; exit 1; }
cc -O2 -g -std=gnu11 -D_GNU_SOURCE -Wall -Wextra -I"$tooling/base/include" -I"$tooling/bee/judge" \
  "$tooling/bee/judge/execution.c" "$tooling/bee/judge/sha256.c" "$@" -o "$output/execution"
echo "build done"
