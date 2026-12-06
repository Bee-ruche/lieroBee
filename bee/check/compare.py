"""Compares the harness's digests (<results>/h/<script>), sealed (SHA-256 again), with the reference
(<reference>/<script>.sha256: one seal per step), and prints the judge's figures: frames_missed and, for each scene,
frames_missed_<scene> (the figures a task's goal names: hive/charter.md, "What counts as progress").
usage: compare.py <reference folder> <results folder>"""
import hashlib
import os
import sys

# The same table as bee/judge/project.py's SCENES (the judge check holds them equal): for each script, the step each of
# its scenes starts at; a scene ends where the next starts, the last at the script's end.
SCENES = {
    "game-start": ((1, "game_start_menu"), (254, "game_start_weapons"), (403, "game_start_game")),
    "held-1": ((1, "held_1"),),
    "menu-idle": ((1, "menu_idle"),),
    "menu-keys": ((1, "menu_keys_idle"), (100, "menu_keys_cursor")),
}

reference, results = sys.argv[1:3]
total, scenes = 0, []
for name in sorted(n[:-7] for n in os.listdir(reference) if n.endswith(".sha256")):
    ref = [bytes.fromhex(l) for l in open(os.path.join(reference, name + ".sha256")).read().split()]
    path = os.path.join(results, "h", name)
    got = open(path, "rb").read() if os.path.exists(path) else b""
    mine = [hashlib.sha256(got[i:i + 32]).digest() for i in range(0, len(got), 32)]  # sealed, as the reference is
    right = [i < len(mine) and ref[i] == mine[i] for i in range(len(ref))]
    missed = len(ref) - sum(right)
    total += missed
    first = next((i + 1 for i, r in enumerate(right) if not r), None)
    note = "" if len(mine) == len(ref) else f" (the harness wrote {len(mine)} of {len(ref)} steps: did the program crash?)"
    print(f"{name}: {sum(right)} of {len(ref)} steps drawn right" + (f", first missed: step {first}" if first else "") + note)
    starts = [s for s, _ in SCENES.get(name, ())] + [len(ref) + 1]
    for (start, scene), end in zip(SCENES.get(name, ()), starts[1:]):
        scenes.append(f"  frames_missed_{scene}: {end - start - sum(right[start - 1:end - 1])} of {end - start} "
                      f"(steps {start} to {end - 1})")
    if name not in SCENES:
        scenes.append(f"  {name}: in no scene (bee/judge/project.py's SCENES): the judge refuses to run")
print(f"frames_missed: {total}")
print("\n".join(scenes))
names = {n[:-7] for n in os.listdir(reference) if n.endswith(".sha256")}
sys.exit(0 if names == set(SCENES) else "the scripts and the scenes do not match: the judge refuses to run")
