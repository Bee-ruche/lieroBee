"""Writes the judge's inputs for every script: <out>/list and <out>/s/<name>, the bundle bee/judge/execution.c reads
(the same bytes bee/judge/project.py makes). usage: bundle.py <data folder> <scripts folder> <out>"""
import os
import re
import sys

DATA = ("LIERO.EXE", "LIERO.CHR", "NAMES.DAT", "LIERO.DAT")
EPOCH = re.compile(r"epoch (0|[1-9][0-9]{0,11})")
KEYS = re.compile(r"([1-9][0-9]{0,5}) ([0-9a-f]{64})")

data, scripts, out = sys.argv[1:4]
files = b"".join(len(d).to_bytes(4, "little") + d for d in (open(os.path.join(data, n), "rb").read() for n in DATA))
lines = []
for name in sorted(n[:-5] for n in os.listdir(scripts) if n.endswith(".keys")):
    epoch, keys = None, []
    for line in open(os.path.join(scripts, name + ".keys"), encoding="ascii").read().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            m = (EPOCH if epoch is None else KEYS).fullmatch(line)
            if not m:
                sys.exit(f"{name}.keys: bad line {line!r}")
            if epoch is None:
                epoch = int(m.group(1))
            else:
                keys.append(bytes.fromhex(m.group(2)) * int(m.group(1)))
    keys = b"".join(keys)
    bundle = b"LIEROBE1" + epoch.to_bytes(8, "little", signed=True) + files + (len(keys) // 32).to_bytes(4, "little") + keys
    with open(os.path.join(out, "s", name), "wb") as f:
        f.write(bundle)
    lines.append(f"s {name} {len(bundle)}")
with open(os.path.join(out, "list"), "w", encoding="ascii") as f:
    f.write("\n".join(lines) + "\n")
