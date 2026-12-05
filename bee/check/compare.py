"""Compares the harness's digests (<results>/h/<script>), sealed (SHA-256 again), with the reference
(<reference>/<script>.sha256: one seal per step).
usage: compare.py <reference folder> <results folder>"""
import hashlib
import os
import sys

reference, results = sys.argv[1:3]
total = 0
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
print(f"frames_missed: {total}")
