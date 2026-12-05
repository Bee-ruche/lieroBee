#!/bin/sh
# Builds the capture image lierobee-dosbox from Debian's DOSBox source package and dosbox-lierobee.patch.
# Step 1 uses the network for Debian's own mirror alone (deb.debian.org: build dependencies and `apt-get source
# dosbox`, 0.74-3-5); step 2 compiles with no network. Run from this folder, on a machine with Docker.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
base=python@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b  # Debian 13 (trixie)
docker run --name lierobee-src-build --cpus 4 --memory 2g --init --pids-limit 4096 "$base" sh -c '
  set -e
  sed -i "s/^Types: deb\$/Types: deb deb-src/" /etc/apt/sources.list.d/debian.sources
  apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends dpkg-dev build-essential
  DEBIAN_FRONTEND=noninteractive apt-get build-dep -y -qq dosbox
  mkdir -p /build && cd /build && apt-get source -qq dosbox'
docker commit lierobee-src-build lierobee-dosbox-src:1 && docker rm lierobee-src-build
docker run --name lierobee-dosbox-build --network none --cpus 4 --memory 2g --init --pids-limit 4096 \
  -v "$here:/cap:ro" lierobee-dosbox-src:1 sh -c '
  set -e
  cd /build/dosbox-0.74-3 && patch -p1 < /cap/dosbox-lierobee.patch
  autoreconf -fi && ./configure -q && make -j4
  install -m 755 src/dosbox /usr/local/bin/dosbox-lierobee'
docker commit lierobee-dosbox-build lierobee-dosbox:1 && docker rm lierobee-dosbox-build
