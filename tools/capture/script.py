"""lieroBee's scripts and the capture (MIT, like the repository; run inside a container, python3 -I).

  script.py events SCRIPT EVENTS   writes the capture's key events for SCRIPT and prints « EPOCH FRAMES »
  script.py reference SCRIPT CAPTURE OUT.sha256 [FRAMES_FOLDER]
                                   the reference of SCRIPT from one capture: one seal per step (the SHA-256
                                   of the frame's SHA-256); with FRAMES_FOLDER, each distinct frame copied there
                                   as <SHA-256 of the frame>.bin

A script (bee/judge/scripts/*.keys): « epoch SECONDS », then « COUNT KEYS » lines (bee/judge/project.py,
read_script). The capture runs LIERO.EXE /n from DOS; its text screen ("Press any key...") is dismissed by Space at
frame PRELUDE (released 6 frames later), the same in every capture; step 1 is the first frame LIERO.EXE draws in
320x200 graphics, frame FIRST; step s is frame FIRST + s - 1, and the keys of step s are pressed or released at that
frame's start. A frame (f/<SHA-256>.bin of the capture) is the 64,000 pixels then the 768 palette bytes: the bytes the
judge's harness digests.
"""
import hashlib
import os
import re
import shutil
import sys

PRELUDE = 200
FIRST = 237
EPOCH_LINE = re.compile(r"epoch (0|[1-9][0-9]{0,11})")
KEY_LINE = re.compile(r"([1-9][0-9]{0,5}) ([0-9a-f]{64})")


def read_script(path):
    epoch, steps = None, []
    for number, line in enumerate(open(path, encoding="ascii").read().splitlines(), 1):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        m = (EPOCH_LINE if epoch is None else KEY_LINE).fullmatch(line)
        if not m:
            sys.exit(f"{path}, line {number}: bad line")
        if epoch is None:
            epoch = int(m.group(1))
        else:
            steps += [bytes.fromhex(m.group(2))] * int(m.group(1))
    if epoch is None or not steps:
        sys.exit(f"{path}: an epoch and steps")
    return epoch, steps


def events(script, out):
    epoch, steps = read_script(script)
    lines = [f"{PRELUDE} 39", f"{PRELUDE + 6} b9"]
    held = bytes(32)
    for s, keys in enumerate(steps, 1):
        codes = []
        for k in range(256):
            was, now = held[k >> 3] >> (k & 7) & 1, keys[k >> 3] >> (k & 7) & 1
            if was != now:
                code = k & 0x7F if now else 0x80 | (k & 0x7F)
                codes += [0xE0, code] if k >= 128 else [code]
        if codes:
            lines.append(f"{FIRST + s - 1} " + "".join(f"{c:02x}" for c in codes))
        held = keys
    with open(out, "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    print(epoch, FIRST + len(steps) - 1)


def reference(script, capture, out, frames=None):
    _, steps = read_script(script)
    rows = {}
    for line in open(os.path.join(capture, "frames.tsv"), encoding="ascii"):
        f, _, w, h, bpp, digest = line.split()
        rows[int(f)] = (int(w), int(h), int(bpp), digest)
    graphic = sorted(f for f, r in rows.items() if r[:3] == (320, 200, 8))
    if not graphic or graphic[0] != FIRST:
        sys.exit(f"{capture}: the first 320x200 frame is {graphic[:1]}, not {FIRST}: the prelude changed")
    digests = []
    for s in range(1, len(steps) + 1):
        r = rows.get(FIRST + s - 1)
        if r is None or r[:3] != (320, 200, 8):
            sys.exit(f"{capture}: step {s} (frame {FIRST + s - 1}) is {r}, not a 320x200 frame")
        digests.append(r[3])
    with open(out, "w", encoding="ascii") as f:
        # Sealed: the SHA-256 of each frame's SHA-256 (bee/judge/project.py, seal); the frames keep their own names.
        f.write("\n".join(hashlib.sha256(bytes.fromhex(d)).hexdigest() for d in digests) + "\n")
    if frames:
        os.makedirs(frames, exist_ok=True)
        for d in sorted(set(digests)):
            shutil.copyfile(os.path.join(capture, "f", d + ".bin"), os.path.join(frames, d + ".bin"))
    print(f"{len(digests)} steps, {len(set(digests))} distinct frames")


if __name__ == "__main__":
    if sys.argv[1:2] == ["events"] and len(sys.argv) == 4:
        events(*sys.argv[2:])
    elif sys.argv[1:2] == ["reference"] and len(sys.argv) in (5, 6):
        reference(*sys.argv[2:])
    else:
        sys.exit(__doc__)
