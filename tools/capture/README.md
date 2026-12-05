# The capture: LIERO.EXE's own frames, made once

DOSBox 0.74-3 (Debian's source package `dosbox_0.74-3-5`), patched by `dosbox-lierobee.patch` (GPL-2.0-or-later,
like DOSBox; written by `hooks.py`, with `lierobee_capture.h` and `lierobee_sha256.c`), runs LIERO.EXE headless and
writes every frame it draws. What the patch does is said at the top of `lierobee_capture.h`: fast-forward with fixed
cycles, no host clock (a fixed epoch plus emulated time), keys fed at given frames, each frame's lines and displayed
palette written once by SHA-256, and one line per frame in `frames.tsv`.

- `build-image.sh`: the image (`lierobee-dosbox:1`); the network for Debian's mirror alone, the compilation without.
- `capture.sh <data> <frames> <keys or -> <out>`: one capture, in a container with `--network none`.
- `dosbox.conf`: the machine (S3 SVGA, 16 MB, normal core, `cycles=fixed 40000`, no sound device).

Determinism, 5 December 2026: the same key script (Space at frame 200, Enter at 450, 2,500 frames) captured twice,
once with `--cpus 4` (8 s) and once with `--cpus 1` and three busy loops in the same container (27 s), gave the same
`frames.tsv` (SHA-256 67a4b5d7d34e443d95ad278c6ce8feaf8c247203fed85d30f7e3ef268c1fb8a8) and the same 118 frame files.
A different time of day in the epoch changes the frames from frame 285 on (the menu's random level): the epoch is
part of a script's conditions.
