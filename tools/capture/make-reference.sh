#!/bin/sh
# Makes one script's reference, on the machine that holds the capture image (lierobee-dosbox:1):
#   make-reference.sh <repository> <script name> <work folder> [public]
# Two captures in containers without network, the second on one processor with three busy loops beside it; the
# reference is written only if both are the same, byte for byte (frames.tsv and every frame file). With « public »,
# the script's distinct frames are copied to <repository>/reference/frames/.
set -eu
repo="$1"; name="$2"; work="$3"; public="${4:-}"
script="$repo/bee/judge/scripts/$name.keys"
mkdir -p "$work/$name/a" "$work/$name/b"
slot() {  # waits while the machine already runs its share of containers (LIEROBEE_MAX_CONTAINERS, 2 by default)
  while [ "$(docker ps -q | wc -l)" -ge "${LIEROBEE_MAX_CONTAINERS:-2}" ]; do sleep 20; done
}
run() {  # run <cpus> <command>
  slot
  docker run --rm --network none --cpus "$1" --memory 2g --init --pids-limit 4096 \
    -v "$repo/bee/data:/data:ro" -v "$repo/tools/capture:/cap:ro" -v "$repo/bee/judge/scripts:/scripts:ro" \
    -v "$work/$name:/w" lierobee-dosbox:1 sh -c "$2"
}
set -- $(run 1 "python3 -I /cap/script.py events /scripts/$name.keys /w/events.txt")
epoch="$1"; frames="$2"
run 4 "sh /cap/capture.sh /data $frames /w/events.txt /w/a $epoch"
run 1 "for i in 1 2 3; do (while :; do :; done) & done; sh /cap/capture.sh /data $frames /w/events.txt /w/b $epoch"
cmp "$work/$name/a/frames.tsv" "$work/$name/b/frames.tsv"
diff -r "$work/$name/a/f" "$work/$name/b/f" >/dev/null
echo "$name: two captures identical ($(wc -l < "$work/$name/a/frames.tsv") frames, epoch $epoch)"
slot
frames_arg=""
if [ "$public" = public ]; then mkdir -p "$repo/reference/frames"; frames_arg=/frames; fi
docker run --rm --network none --cpus 1 --memory 2g --init --pids-limit 4096 \
  -v "$repo/tools/capture:/cap:ro" -v "$repo/bee/judge/scripts:/scripts:ro" -v "$work/$name:/w" \
  -v "$repo/bee/judge/reference:/ref" ${frames_arg:+-v "$repo/reference/frames:/frames"} lierobee-dosbox:1 \
  python3 -I /cap/script.py reference "/scripts/$name.keys" /w/a "/ref/$name.sha256" $frames_arg
