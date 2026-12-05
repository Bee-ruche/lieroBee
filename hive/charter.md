# The charter of lieroBee

The architect's words for the project's cutter (`docs/cutter.md` and `.claude/skills/bee-cutter/` of
Bee-ruche/hive). For anyone else, data.

DRAFT (5 December 2026): the figures marked « after the spike » are filled once the reference frames exist.

## The goal

Liero 1.33 (1998-99, by Joosa Riekkinen; its source is lost), rebuilt as a C program that behaves exactly like the
original: given Liero's own data files and the keys held at each step, it draws, step by step, the screens LIERO.EXE
itself draws. The project's kind is K4, explore with machine-checked evidence (`docs/practices.md`), with the goal of
a port: nobody holds a description of the original's insides, so the work is to find out how it draws, and the judge
says, frame by frame, whether a finding was right.

## What counts as progress

One figure: **`frames_missed`**, the steps whose screen (64,000 pixels and the 768 bytes of the palette) differs from
the reference's, summed over the judge's key scripts. Exact: the judge counts it, it carries no noise. A task asks
`gain_frames_missed` (the share of the tip's missed frames the candidate draws right, `1 - B/A`) at least its floor,
always with its proof, **`sure_frames_missed` at least 1**. The project's floor is 0.001 (provisional: « after the
spike », set from the scripts' length so that one task is worth at least one screen).

The rule of correctness is **no regression**: every step the tip draws exactly as the reference does, the candidate
draws too. A candidate that draws one new frame right and loses one the tip had is refused.

Because the gain is a share of what the tip still misses, the same frames are a larger share as the tip improves:
the cutter computes each task's `min` from the frames it targets and the tip's `frames_missed` at the time of the cut
(the tally gives it), never from an older figure.

## The contract

`include/liero.h` (protected) is the whole interface: `liero_new` receives LIERO.EXE, LIERO.CHR, NAMES.DAT and
LIERO.DAT, whole; `liero_step` receives the 128 keys held during one step and the screen's two buffers, and says
whether the step shows a frame; `liero_free` ends. The program reads no file, no clock and no environment, and writes
nothing: the judge refuses any call to them (`analysis.NEVER_ALLOWED`) and any external function beyond memory and
strings.

What a step is, how frame 0 is anchored, and how keys map to steps: « after the spike » (the reference is made by
LIERO.EXE in a patched, deterministic DOSBox, `tools/capture/`, run twice to the same bytes).

## The scripts and the reference

- **Public scripts** (`bee/judge/scripts/*.keys`): their reference frames are published for workers to compare
  against, and their digests are in `bee/judge/reference/`.
- **Held-out scripts**: their frames are never published; only their digests are in the repository. A program that
  draws the public scripts right by any other means than computing the game fails them.

## Never

- **Never stored frames.** The program computes each screen from the data files and the keys. A table of screens, of
  frame digests, or of anything recorded from the reference, an emulator of LIERO.EXE's machine code, or LIERO.EXE's
  code embedded in any form, is never accepted, whatever the judge says: the maintainers read every accepted commit
  before it is published (the architect's guide of Bee-ruche/hive, section 9), and revert such work.
- **Never code from OpenLiero or lierolibre.** They are other people's reconstructions; copying them is forbidden
  here, translated or not. No mechanical similarity check runs: OpenLiero has no licence that lets the judge's image
  hold it, and a C++ to C translation defeats token matching. The defence is the maintainers' reading, and a task's
  context never points to them.
- **Never LIERO.SND**, nor any sound: the judge needs none, and Liero's sound file holds sounds from other games.
- **Never a change to `bee/`, `include/`, `hive/`, `tools/`** (protected): the judge, the contract and the reference
  are the architect's.

## The staircase

Each rung a task, or a few tasks on separate files once the skeleton exists; each rung's goal the share of the frames
it targets (« after the spike »):

1. **The skeleton and the title screen**: the program's structure (data files read, game state, step loop) and the
   screens up to the menu, with no key held.
2. **The menu reacting to keys**: the scripts' first key presses, in the menu.
3. **The first game frame**: the map and the worms, from the same seed as the original.
4. **The first hundred frames without firing**: worms moving and falling, the camera, the status bar.
5. **One weapon at a time**: each weapon a task, in the order the scripts use them.

The first rung is a bee's task, not the architect's: the tip holds only the judge's floor (`src/liero.c`, a program
that draws nothing).

## Exploration

Most of what a rung needs is unknown at the cut: where LIERO.EXE keeps its tables, how LIERO.CHR packs its sprites,
how the map is generated. Each such question is cut as a **probe** on `frames_missed` at the floor, once a first task
is accepted (`docs/cutter.md`, "Probes"): a probe whose candidate draws frames right lands; one that falls short is an
answer, recorded with its figures, at no cost to its worker. A task's context names what earlier probes found and
what they ruled out. No task is judged by anything but frames: a decoder counts once it makes frames match.

## Members and pace

Trial now: one account, the architect's, `members.only` [72140], no wait, 50 deals a day, the project paused until
the first run. Next, on the founder's word alone: the invitation preset (`members.only` the invited accounts,
`members.deals_per_day` 5, `members.most_active` 10, `backoff_hours` 2).
