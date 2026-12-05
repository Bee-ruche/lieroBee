"""The source of lieroBee's key scripts (MIT): writes bee/judge/scripts/<name>.keys from the plans below.
python3 -I scripts.py <output folder>. Each plan: the epoch, the number of steps, and (first step, steps held, key).
Player 1's keys (LIERO.DAT): R up, F down, D left, G right, left Ctrl fire, left Shift change, left Alt jump; player
2's: the arrows (0xE0), right Ctrl (0xE0) fire, right Alt (0xE0) change, right Shift jump."""
import os
import sys

E = 128  # the 0xE0 prefix
KEY = {"ESC": 0x01, "ENTER": 0x1C, "SPACE": 0x39, "R": 0x13, "F": 0x21, "D": 0x20, "G": 0x22, "LCTRL": 0x1D,
       "LSHIFT": 0x2A, "LALT": 0x38, "UP": E + 0x48, "DOWN": E + 0x50, "LEFT": E + 0x4B, "RIGHT": E + 0x4D,
       "RCTRL": E + 0x1D, "RALT": E + 0x38, "RSHIFT": 0x36}


def taps(first, every, count, key, held=3):
    return [(first + i * every, held, key) for i in range(count)]


PLANS = {
    # Rung 1: the menu appears and idles (public).
    "menu-idle": (915192000, 700, []),
    # Rung 2: the menu reacting to keys, another time of day (public).
    "menu-keys": (915202817, 700, [(100, 4, "DOWN"), (180, 4, "DOWN"), (260, 4, "UP"), (340, 4, "F"),
                                   (420, 4, "R"), (500, 4, "UP")]),
    # Rungs 3 and 4: NEW GAME, both players DONE!, then the game runs with no key (public).
    "game-start": (930000017, 1100, [(220, 4, "ENTER")] + taps(300, 15, 6, "F") + [(395, 3, "LCTRL")]
                   + taps(305, 15, 6, "DOWN") + [(400, 3, "RCTRL")]),
    # Held out: its frames are never published, only their digests.
    "held-1": (951234567, 1000, [(230, 4, "DOWN"), (250, 4, "UP"), (280, 4, "ENTER"), (320, 3, "LCTRL"),
                                 (325, 3, "RCTRL")] + taps(350, 15, 6, "F") + [(450, 3, "LCTRL")]
               + taps(355, 15, 6, "DOWN") + [(455, 3, "RCTRL"), (540, 80, "G"), (560, 80, "LEFT"),
                                             (670, 3, "LALT"), (720, 3, "RSHIFT")]),
}


def write(name, epoch, steps, presses, folder):
    keys = [bytearray(32) for _ in range(steps)]
    for first, held, key in presses:
        k = KEY[key]
        for s in range(first, min(first + held, steps + 1)):
            keys[s - 1][k >> 3] |= 1 << (k & 7)
    lines = [f"# {name}: written by tools/capture/scripts.py", f"epoch {epoch}"]
    run, count = None, 0
    for k in keys + [None]:
        if k == run:
            count += 1
            continue
        if run is not None:
            lines.append(f"{count} {bytes(run).hex()}")
        run, count = k, 1
    with open(os.path.join(folder, name + ".keys"), "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    for name, (epoch, steps, presses) in PLANS.items():
        write(name, epoch, steps, presses, sys.argv[1])
