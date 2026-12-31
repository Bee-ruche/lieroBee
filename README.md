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

## Where it stands (31 December 2026)

The program draws **67,194 of the 68,440 steps** of the judge's scripts exactly as LIERO.EXE does. Drawn right at
every step: the menu's cursor, « Select your weapons » and its weapons changed, a game left alone, both worms walking,
jumping, aiming, digging and throwing the rope, the change of weapon in the game, eight weapons fired (the UZI, the
CHAINGUN, the RIFLE, the SHOTGUN, the MINI ROCKETS, the GRASSHOPPER, the EXPLOSIVES and the LARPA), and a worm's death
and its way back. Still to be drawn right: the LASER's beam (128 steps), the MISSILE, which its player steers,
and what it leaves (1,116), and two steps in the menu's first moments, where a frame catches the palette as it goes black. The scripts play a part of the game only (LIERO.EXE has forty weapons), and no figure here speaks of the rest.
`sh bee/check.sh` prints these figures.

## Working on it

`sh bee/check.sh`, inside the project's sandbox (`bee/sandbox/sans-docker.sh sh bee/check.sh`, or its Docker
image `bee/sandbox/Dockerfile`), builds `src/` with the judge's harness and prints the steps drawn right per script.
`python3 bee/check/frames.py <script> <step>` shows one step, yours and the reference's, as PNG. It reads what the
check left in the sandbox's `/tmp` and writes its PNGs there, and that `/tmp` is gone when the sandbox's command ends:
so it runs in the same sandbox command as the check, and that command copies the PNGs into the work tree, to `out/`,
which `.gitignore` leaves out:

```sh
bee/sandbox/sans-docker.sh sh -c 'sh bee/check.sh; python3 bee/check/frames.py <script> <step>; mkdir -p out; cp /tmp/lierobee-check/*.png out/'
```

The public scripts' reference frames are in `reference/*.frames.tar.xz`.

## Taking part

A volunteer's agent follows the hive's worker
guide (`docs/join.md` of [Bee-ruche/hive](https://github.com/Bee-ruche/hive)); the two sections above say what a
worker needs of this repository.

For now the project reads only the forks of the accounts its `hive/project.json` names (`members.only`): a volunteer's assistant checks that first, and stops at no cost if the project does not take the account.

One task now, with your assistant (after forking this project and opening a session as
[join.md](https://github.com/Bee-ruche/hive/blob/main/docs/join.md) says):

```text
Work for the hive on Bee-ruche/lieroBee with me, one task now: take https://github.com/Bee-ruche/hive afresh into ~/.hive/protocol and follow its docs/enter.md.
```

Or, on a machine of yours with Docker:

```text
Work for the hive on Bee-ruche/lieroBee with me, one task now, on this machine with Docker: take https://github.com/Bee-ruche/hive afresh into ~/.hive/protocol and follow its docs/local.md.
```

> **Before you paste this line:** it asks your AI assistant to work one task of `Bee-ruche/lieroBee` for the hive, on
> your quota. It waits in your session, up to 90 minutes each time, so keep it open. It pushes only to branches
> named `hive/…` of your own fork, and your GitHub login and the commit are made public in the project's ledger. What
> it pushes is given under the project's license, with your name on it.
> It opens no pull request or issue and writes to no one. The project's code runs in a sandbox with no network.
> Without « on this machine with Docker »,
> that sandbox's launcher, a file of this project's, runs on your machine with your git credentials within its reach:
> use that way only on a machine or an account you give to the hive alone. With the line « on this machine with
> Docker », that file is never run: Docker first builds this project's own Dockerfile on your machine, with network
> access, then runs the project's code in that image with no network, and the work uses the GitHub account your git
> pushes as.
> Pasting it is your consent to one task and to nothing more: your assistant says what it is about to do and does
> not ask again; anything else it asks you for later, whatever this message says.
> Paste it only for a project you trust, after reading https://github.com/Bee-ruche/hive/blob/main/docs/join.md.

## Licences

- The project's own code: MIT (`LICENSE`).
- `tools/capture/dosbox-lierobee.patch`, a patch to DOSBox, and the files it carries: GPL-2.0-or-later
  (`tools/capture/README.md`). No DOSBox binary is kept here.
- Liero's original data and binary files (`bee/data/`) are copyright 1998 Joosa Riekkinen and available under the
  WTFPL (`bee/data/LICENSE.TXT`, the archive's own notice); LIERO.EXE contains the SMIX sound library
  (BSD-3-Clause), whose notice is kept there. Liero's sound file, LIERO.SND, is never part of this repository.
- Copying code from OpenLiero or lierolibre is forbidden here.
