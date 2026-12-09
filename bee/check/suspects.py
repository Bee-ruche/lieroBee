#!/usr/bin/env python3
"""What the common judge's reading of the compiled code would flag in this program (`suspects`), and where.

Usage: python3 bee/check/suspects.py <out>   (<out>: the folder bee/check.sh builds in, with obj/*.o and execution)

The judge (the hive's tools/judge/analysis.py, copied whole in bee/check/analysis.py at the hive commit the project is
pinned to, hive/project.json) compares the candidate's objects, linked program and source with the tip's, and counts
what the candidate adds: names outside the namespace, calls outside memory and strings, unusual sections, instructions
a computing library has no use for, and BYTES that spell one (0f 05 syscall, cd 80 int 0x80, 0f 31 rdtsc...) anywhere
in the executable code, even across two ordinary instructions. lieroBee requires that count to be 0 (judge.require).

The tip has none, and a candidate is accepted only with none, so this check reads the program against an empty base:
what it prints is what the judge would count. The objects are read exactly as the judge reads them; the linked program
is linked here with other paths than the judge's, so its bytes may differ a little, and a hit in an object is the one
to clear. For each bytes hit in an object it prints the C line the bytes come from.

Exit 0 when nothing is flagged, 1 otherwise."""
import glob
import os
import struct
import subprocess
import sys

sys.dont_write_bytecode = True  # bee/check.sh writes in $TMPDIR alone: no __pycache__ in the tree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402

PREFIXES = ("liero_",)  # bee/judge/project.py, PREFIXES (its ALLOWED is empty)


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout


def survey(out):
    objects = sorted(glob.glob(os.path.join(out, "obj", "*.o")))
    return {"symbols": run("nm", "-P", "-A", *objects), "sections": run("objdump", "-h", *objects),
            "disassembly": run("objdump", "-d", "--no-show-raw-insn", *objects),
            "objects": [("obj/" + os.path.basename(o), open(o, "rb").read()) for o in objects],
            "program": [("execution", open(os.path.join(out, "execution"), "rb").read())]}


def texts():
    paths = sorted(glob.glob("src/*.c") + glob.glob("src/*.h") + ["include/liero.h"])
    return {p: open(p, encoding="latin-1").read()  # as the judge reads them (judge.py, texts_of)
            for p in paths if os.path.isfile(p)}


def where(path, word, around):
    """The C lines (addr2line) of each place `around` (bytes about the sequence `word`) lies in an executable section of the object `path`."""
    data = open(path, "rb").read()
    sh, = struct.unpack_from("<Q", data, 40)
    sh_size, sh_count, sh_names = struct.unpack_from("<HHH", data, 58)
    names = struct.unpack_from("<IIQQQQ", data, sh + sh_names * sh_size)[4]
    lines = []
    for i in range(sh_count):
        name, kind, attributes, _, offset, size = struct.unpack_from("<IIQQQQ", data, sh + i * sh_size)
        section = data[names + name:data.index(b"\0", names + name)].decode()
        if kind == 8 or not (attributes & 4 or section.startswith(".text")):
            continue
        body, start = data[offset:offset + size], 0
        while (at := body.find(around, start)) >= 0:
            address = at + analysis.SEQUENCES[word].search(around).start()  # the sequence itself, inside `around`
            try:
                found = run("addr2line", "-e", path, "-j", section, "-f", "-i", "-C", hex(address)).split("\n")
            except (OSError, subprocess.CalledProcessError):
                found = ["(no C line)", "?"]
            lines.append(f"{section}+{hex(address)}: " + "; ".join(
                f"{found[k]} at {os.path.relpath(found[k + 1]) if found[k + 1].startswith('/') else found[k + 1]}"
                for k in range(0, len(found) - 1, 2)))
            start = at + 1
    return lines


def main():
    out = sys.argv[1]
    empty = {"symbols": "", "sections": "", "disassembly": "", "objects": [], "program": []}
    suspects = analysis.analyse(empty, survey(out), {}, texts(), prefixes=PREFIXES)
    for s in suspects:
        print(f"REFUSED by the judge: suspect ({s['type']}): {s['detail']}")
        if s["type"] == "bytes" and s["detail"].split(" in ", 1)[1].startswith("obj/"):
            word, hexed = s["detail"].split(":", 1)[0], s["detail"].split(" at ", 1)[1].split(" ", 1)[0]
            name = s["detail"].split(" in ", 1)[1].split(" ", 1)[0]
            try:
                lines = where(os.path.join(out, name), word, bytes.fromhex(hexed))
            except (OSError, ValueError, struct.error):
                lines = ["(no C line: the object could not be read here)"]
            for line in lines:
                print(f"    from {line}")
    if any(s["type"] == "bytes" for s in suspects):
        print("A bytes suspect may be two ordinary instructions whose bytes happen to spell another one (the scan reads every"
              " byte, not instruction by instruction, so that code jumped into the middle of an instruction is seen too)."
              " It still counts: change the C at the line named (another expression, another order, a local variable),"
              " which makes the compiler pick other registers or offsets, and run sh bee/check.sh again.")
    print(f"suspects {len(suspects)}")
    return 1 if suspects else 0


if __name__ == "__main__":
    sys.exit(main())
