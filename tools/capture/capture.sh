#!/bin/sh
# One capture, inside the capture image, in a container without network:
#   capture.sh <data folder> <frames> <key events or -> <output folder> [<epoch>]
# Liero's files are copied afresh into /liero with a fixed date (the DOS drive shows the host's file dates), then
# DOSBox runs LIERO.EXE /n headless until frame <frames> has started.
set -eu
data="$1"; frames="$2"; keys="$3"; out="$4"; epoch="${5:-915192000}"
mkdir -p /liero /tmp/home "$out"
for f in LIERO.EXE LIERO.CHR NAMES.DAT LIERO.DAT; do
  cp "$data/$f" "/liero/$f"
  touch -d "1999-01-01 12:00:00" "/liero/$f"
done
printf 'LIERO\r\n' > /liero/LIERO.OPT
touch -d "1999-01-01 12:00:00" /liero/LIERO.OPT
[ "$keys" = "-" ] && keys=""
export HOME=/tmp/home TZ=UTC SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy
export LIEROBEE_EPOCH="$epoch" LIEROBEE_OUT="$out" LIEROBEE_FRAMES="$frames" LIEROBEE_KEYS="$keys"
exec dosbox-lierobee -conf "$(dirname "$0")/dosbox.conf" >"$out/dosbox.log" 2>&1
