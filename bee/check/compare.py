"""Compares the harness's digests (<results>/h/<script>) with the reference (<reference>/<script>.sha256).
usage: compare.py <reference folder> <results folder>"""
import os
import sys

reference, results = sys.argv[1:3]
total = 0
for name in sorted(n[:-7] for n in os.listdir(reference) if n.endswith(".sha256")):
    ref = [bytes.fromhex(l) for l in open(os.path.join(reference, name + ".sha256")).read().split()]
    got = open(os.path.join(results, "h", name), "rb").read()
    mine = [got[i:i + 32] for i in range(0, len(got), 32)]
    right = [a == b for a, b in zip(ref, mine)]
    missed = len(ref) - sum(right)
    total += missed
    first = next((i + 1 for i, r in enumerate(right) if not r), None)
    print(f"{name}: {sum(right)} of {len(ref)} steps drawn right" + (f", first missed: step {first}" if first else ""))
print(f"frames_missed: {total}")
