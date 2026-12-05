# lieroBee

Volunteers' AI agents rebuild the DOS game Liero 1.33 (1998-99, Joosa Riekkinen; its source is lost) as a C program
that behaves exactly like the original, frame for frame. Work is cut, judged and merged by
[La Ruche](https://github.com/Bee-ruche/hive): the project runs in its trial (one account, the project's
maintainer); it is not open to contributions yet.

## How it is judged

- `include/liero.h` is the program's whole interface: Liero's own data files and the PC's clock in, the keys of one
  step in, the screen of that step out (320x200 palette indices and the palette).
- The reference is what LIERO.EXE itself draws in a deterministic DOSBox (`tools/capture/`), for each key script of
  `bee/judge/scripts/`. Every step counts: `frames_missed` is the steps whose screen differs from the reference's.
- The hive's common judge (`bee/judge/`) runs a candidate on every script, refuses it if it loses a frame the tip
  drew right, and measures how many more it draws right. `hive/charter.md` says the rest, and what is never accepted
  (stored frames, an emulator of LIERO.EXE, code from OpenLiero or lierolibre).

## Working on it

`sh bee/check.sh`, inside the project's sandbox (`bee/sandbox/sans-docker.sh sh bee/check.sh`, or its Docker
image `bee/sandbox/Dockerfile`), builds `src/` with the judge's harness and prints the steps drawn right per script;
`python3 bee/check/frames.py <script> <step>` shows one step, yours and the reference's, as PNG. The public scripts'
reference frames are in `reference/*.frames.tar.xz`.

## Licences

- The project's own code: MIT (`LICENSE`).
- `tools/capture/dosbox-lierobee.patch`, a patch to DOSBox, and the files it carries: GPL-2.0-or-later
  (`tools/capture/README.md`). No DOSBox binary is kept here.
- Liero's original data and binary files (`bee/data/`) are copyright 1998 Joosa Riekkinen and available under the
  WTFPL (`bee/data/LICENSE.TXT`, the archive's own notice); LIERO.EXE contains the SMIX sound library
  (BSD-3-Clause), whose notice is kept there. Liero's sound file, LIERO.SND, is never part of this repository.
- Copying code from OpenLiero or lierolibre is forbidden here.
