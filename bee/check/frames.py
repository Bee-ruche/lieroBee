"""One step of one script, as PNG: the reference's frame (public scripts: reference/<script>.frames.tar.xz) and your
program's (built from the objects bee/check.sh left), and how many pixels and palette entries differ.
usage (after sh bee/check.sh): python3 bee/check/frames.py <script> <step>; the PNGs go to $TMPDIR/lierobee-check/."""
import glob
import hashlib
import lzma
import os
import struct
import subprocess
import sys
import tarfile
import zlib

name, step = sys.argv[1], int(sys.argv[2])
out = os.path.join(os.environ.get("TMPDIR", "/tmp"), "lierobee-check")


def png(frame, path):
    pix, pal = frame[:64000], frame[64000:]
    rows = b"".join(b"\0" + bytes(c for i in pix[y * 320:(y + 1) * 320]
                                  for c in (pal[3 * i] * 255 // 63, pal[3 * i + 1] * 255 // 63, pal[3 * i + 2] * 255 // 63))
                    for y in range(200))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 320, 200, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
    print("wrote", path)


seal = open(f"bee/judge/reference/{name}.sha256").read().split()[step - 1]  # SHA-256 of the frame's SHA-256
reference = None
if os.path.exists(f"reference/{name}.frames.tar.xz"):
    with tarfile.open(fileobj=lzma.open(f"reference/{name}.frames.tar.xz")) as t:
        # The archive names each frame by its own SHA-256: the one whose SHA-256 is the step's seal.
        member = next(m for m in t.getnames() if hashlib.sha256(bytes.fromhex(m[:-4])).hexdigest() == seal)
        reference = t.extractfile(member).read()
    png(reference, os.path.join(out, f"{name}-{step}-reference.png"))
else:
    print(f"{name}: a held-out script, its frames are not published")
subprocess.run(["cc", "-O2", "-std=gnu11", "-Iinclude", "bee/check/dump.c"] + sorted(glob.glob(os.path.join(out, "obj", "*.o")))
               + ["-o", os.path.join(out, "dump")], check=True)
mine_path = os.path.join(out, f"{name}-{step}-yours.bin")
subprocess.run([os.path.join(out, "dump"), os.path.join(out, "in", "s", name), str(step), mine_path], check=True)
mine = open(mine_path, "rb").read()
if not mine:
    print("your program shows no frame at this step")
else:
    png(mine, os.path.join(out, f"{name}-{step}-yours.png"))
    if reference:
        print("pixels differing:", sum(a != b for a, b in zip(mine[:64000], reference[:64000])),
              "palette entries differing:", sum(mine[64000 + 3 * i:64003 + 3 * i] != reference[64000 + 3 * i:64003 + 3 * i] for i in range(256)))
