"""lieroBee's plug-in for the hive's common judge (tools/judge/ of Bee-ruche/hive, docs/common-judge.md).

The program is Liero 1.33 rebuilt in C. The judge feeds it Liero's own data files and a key script, step by step; the
harness (execution.c, compiled from the tip) writes the SHA-256 of the screen at each step. The reference is what
LIERO.EXE itself drew in a deterministic DOSBox, made once (tools/capture/, the charter's "The contract"), kept as one
seal per step (the SHA-256 of the screen's SHA-256: seal() below) in bee/judge/reference/.

The rule of correctness is no regression against the reference: every step the tip (A) draws exactly as the reference
does, the candidate (B) draws exactly as well. The figure is frames_missed, the steps whose screen differs from the
reference, summed over the scripts: exact, read by this plug-in on the harness's digests, lower is better. The common
judge's rule that B's outputs are A's, byte for byte, is replaced here by that rule (agreed with the hive's builder,
4 December 2026); everything else of the common judge holds.

Nothing here runs anything: the plug-in reads the tip's files and the containers' outputs, through reading.Outputs.
"""

import hashlib
import os
import re

from inputs import Input
from reading import JudgeError, Refusal

DIGEST = 32
NO_FRAME = bytes(DIGEST)
MAX_STEPS = 200000
KEYS = 32  # LIERO_KEYS: 256 bits a step
MAX_FILE = 16 << 20
DATA = ("LIERO.EXE", "LIERO.CHR", "NAMES.DAT", "LIERO.DAT")  # the order of the bundle and of struct liero_data
DATA_FOLDER = "bee/data"
SCRIPTS = "bee/judge/scripts"
REFERENCE = "bee/judge/reference"
SCRIPT_NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,40}")
EPOCH_LINE = re.compile(r"epoch (0|[1-9][0-9]{0,11})")
KEY_LINE = re.compile(r"([1-9][0-9]{0,5}) ([0-9a-f]{64})")
DIGEST_LINE = re.compile(r"[0-9a-f]{64}")

# The scenes: each script cut into the parts a task can be about, each with an exact figure of its own,
# frames_missed_<scene> (the steps of the scene whose screen differs from the reference's), besides frames_missed, the
# sum over every scene. A task's goal names its subject's scene, so that frames won elsewhere do not meet it (the
# charter, "What counts as progress"). For each script, the step each of its scenes starts at, the first at step 1; a
# scene ends where the next starts, the last at the script's end. Every script of the tip has its entry here, and every
# step of a script is in exactly one scene: corpus() refuses anything else. The bounds were read on the public frames
# (6 December 2026): menu-keys' first key is at step 100; game-start's Enter at step 220 shows nothing until step 254,
# where the screen goes black before « Select your weapons »; its game is on screen from step 403.
# bee/check/compare.py holds the same table (the judge check holds them equal).
SCENES = {
    "game-start": ((1, "game_start_menu"), (254, "game_start_weapons"), (403, "game_start_game")),
    "held-1": ((1, "held_1"),),
    "menu-idle": ((1, "menu_idle"),),
    "menu-keys": ((1, "menu_keys_idle"), (100, "menu_keys_cursor")),
    # The clocks (6 December 2026): sixteen more times of day, each kind with the key plan of its script above. Their
    # scenes share four names, each figure summed over its scripts: a task about « any clock » is judged on all of them.
    "clock-idle-1": ((1, "clocks_menu"),),
    "clock-idle-2": ((1, "clocks_menu"),),
    "clock-idle-3": ((1, "clocks_menu"),),
    "clock-idle-4": ((1, "clocks_menu"),),
    "clock-idle-5": ((1, "clocks_menu"),),
    "clock-idle-6": ((1, "clocks_menu"),),
    "clock-idle-7": ((1, "clocks_menu"),),
    "clock-idle-8": ((1, "clocks_menu"),),
    "clock-idle-9": ((1, "clocks_menu"),),
    "clock-keys-1": ((1, "clocks_menu"), (100, "clocks_cursor")),
    "clock-keys-2": ((1, "clocks_menu"), (100, "clocks_cursor")),
    "clock-keys-3": ((1, "clocks_menu"), (100, "clocks_cursor")),
    "clock-keys-4": ((1, "clocks_menu"), (100, "clocks_cursor")),
    "clock-game-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    "clock-game-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    "clock-game-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    "clock-game-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    # Four more game clocks (7 December 2026), in the same three scenes: the weapon screen's timing follows the level.
    "clock-game-5": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    "clock-game-6": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    "clock-game-7": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    "clock-game-8": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    "clock-game-9": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    "clock-game-10": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    "clock-game-11": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game")),
    # Rung 6 (8 December 2026): four move clocks, the game's start in the same scenes, then from step 600, where the
    # players first press a key in the game, their own: what walking and jumping show.
    "clock-move-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_moves")),
    "clock-move-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_moves")),
    "clock-move-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_moves")),
    "clock-move-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_moves")),
    # Rung 7 (8 December 2026): four arms clocks, the menu and the weapon screen in the same scenes until step 300, where
    # the players first press a key there; then their own: the weapon screen (Randomize, a weapon changed, DONE!) to step
    # 512, and the game from step 513.
    "clock-arms-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (300, "clocks_arms"), (513, "clocks_arms_game")),
    "clock-arms-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (300, "clocks_arms"), (513, "clocks_arms_game")),
    "clock-arms-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (300, "clocks_arms"), (513, "clocks_arms_game")),
    "clock-arms-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (300, "clocks_arms"), (513, "clocks_arms_game")),
    # Rung 8 (9 December 2026): four UZI clocks, game-start's keys to step 400 in the same scenes as the move clocks;
    # from step 600, where player 1 first fires, their own.
    "clock-uzi-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_uzi")),
    "clock-uzi-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_uzi")),
    "clock-uzi-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_uzi")),
    "clock-uzi-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_uzi")),
    # Rung 8, the second weapon (9 December 2026): four CHAINGUN clocks, game-start's keys to step 400 as above; from
    # step 600 player 2 fires: its own scene.
    "clock-chaingun-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_chaingun")),
    "clock-chaingun-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_chaingun")),
    "clock-chaingun-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_chaingun")),
    "clock-chaingun-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_chaingun")),
    "clock-chaingun-5": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_chaingun")),
    # Rung 9 (9 December 2026): four clocks changing weapon in the game, game-start's keys to step 400 as above. Player
    # 1 changes to the RIFLE from step 600 (clocks_change), fires it from 640 (clocks_rifle), tries to change while it
    # reloads, then changes to the SHOTGUN from 860 (clocks_change again) and fires that from 1000 (clocks_shotgun).
    "clock-change-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_change"),
                       (640, "clocks_rifle"), (860, "clocks_change"), (1000, "clocks_shotgun")),
    "clock-change-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_change"),
                       (640, "clocks_rifle"), (860, "clocks_change"), (1000, "clocks_shotgun")),
    "clock-change-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_change"),
                       (640, "clocks_rifle"), (860, "clocks_change"), (1000, "clocks_shotgun")),
    "clock-change-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_change"),
                       (640, "clocks_rifle"), (860, "clocks_change"), (1000, "clocks_shotgun")),
    "clock-change-5": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_change"),
                       (640, "clocks_rifle"), (860, "clocks_change"), (1000, "clocks_shotgun")),
    # Rung 9 again (9 December 2026, late): four clocks changing weapon with no RIFLE shot, game-start's keys to step 400
    # as above. From step 600 (clocks_cycle), and from 660 on, player 1 goes round its five weapons both ways, fires the
    # UZI, tries to change while it loads, holds right under the change key and last changes with left already down.
    "clock-cycle-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_cycle")),
    "clock-cycle-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_cycle")),
    "clock-cycle-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_cycle")),
    "clock-cycle-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_cycle")),
    # Rung 10 (31 December 2026): four clocks firing player 1's two weapons no script had fired, game-start's keys to step
    # 400 as above. From step 600 (clocks_rockets), and from 660 on, it changes to the MINI ROCKETS and fires them; from 880
    # (clocks_grasshopper) it changes to the GRASSHOPPER and fires it once, its whole clip.
    "clock-rockets-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_rockets"),
                        (880, "clocks_grasshopper")),
    "clock-rockets-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_rockets"),
                        (880, "clocks_grasshopper")),
    "clock-rockets-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_rockets"),
                        (880, "clocks_grasshopper")),
    "clock-rockets-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_rockets"),
                        (880, "clocks_grasshopper")),
    # A fifth, a private clock published the same day: its menu's first picture comes a step after the black palette, and a
    # change right at every public clock drew it two steps after.
    "clock-rockets-5": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_rockets"),
                        (880, "clocks_grasshopper")),
    # Rung 11 (31 December 2026): four clocks where both players aim up and down (from step 600, clocks_aim), dig with both
    # directions held (from 740, clocks_dig), then throw the rope, wind it in and out, push along it and let go (from 890,
    # clocks_rope); game-start's keys to step 400 as above.
    "clock-rope-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_aim"),
                     (740, "clocks_dig"), (890, "clocks_rope")),
    "clock-rope-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_aim"),
                     (740, "clocks_dig"), (890, "clocks_rope")),
    "clock-rope-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_aim"),
                     (740, "clocks_dig"), (890, "clocks_rope")),
    "clock-rope-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_aim"),
                     (740, "clocks_dig"), (890, "clocks_rope")),
    # Rung 12 (31 December 2026): four clocks where player 2 changes to the EXPLOSIVES and drops them at its own feet (from
    # step 600, clocks_explosives) until it dies, waits, comes back in another place and drops one clip more (from 1090, the
    # first step of the four that shows a death, clocks_death); game-start's keys to step 400 as above.
    "clock-death-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_explosives"),
                      (1090, "clocks_death")),
    "clock-death-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_explosives"),
                      (1090, "clocks_death")),
    "clock-death-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_explosives"),
                      (1090, "clocks_death")),
    "clock-death-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_explosives"),
                      (1090, "clocks_death")),
    # A fifth, a private clock published the same day: its worms come in elsewhere, and player 2 dies at 1205.
    "clock-death-5": ((1, "clocks_menu"), (254, "clocks_weapons"), (403, "clocks_game"), (600, "clocks_explosives"),
                      (1205, "clocks_death")),
    # Rung 13 (31 December 2026): four clocks where player 1 takes the LASER and the MISSILE on the weapon screen (its keys from
    # step 300, as the arms clocks', DONE! at 470), changes to the LASER in the game (from step 730) and fires it
    # (clocks_laser), then changes to the MISSILE and fires it at 920 (clocks_missile).
    "clock-beam-1": ((1, "clocks_menu"), (254, "clocks_weapons"), (300, "clocks_arms"), (473, "clocks_arms_game"),
                     (730, "clocks_laser"), (920, "clocks_missile")),
    "clock-beam-2": ((1, "clocks_menu"), (254, "clocks_weapons"), (300, "clocks_arms"), (473, "clocks_arms_game"),
                     (730, "clocks_laser"), (920, "clocks_missile")),
    "clock-beam-3": ((1, "clocks_menu"), (254, "clocks_weapons"), (300, "clocks_arms"), (473, "clocks_arms_game"),
                     (730, "clocks_laser"), (920, "clocks_missile")),
    "clock-beam-4": ((1, "clocks_menu"), (254, "clocks_weapons"), (300, "clocks_arms"), (473, "clocks_arms_game"),
                     (730, "clocks_laser"), (920, "clocks_missile")),
}
SCENE_NAMES = tuple(dict.fromkeys(scene for scenes in SCENES.values() for _, scene in scenes))  # each once
FIGURES = ("frames_missed",) + tuple(f"frames_missed_{scene}" for scene in SCENE_NAMES)


def read_script(text, name):
    """A key script: a first line « epoch SECONDS » (the PC's clock when DOS started, struct liero_data.start_time),
    then lines « COUNT KEYS » (KEYS: 256 bits in 64 hexadecimal digits, byte 0 first, bit k as include/liero.h says:
    the key whose set-1 make code is k, or k - 128 after the prefix 0xE0), each holding those keys for COUNT steps;
    « # » begins a comment. Returns (epoch, the keys of every step, KEYS bytes each, joined).
    tools/capture/script.py reads the same format."""
    epoch, steps, count = None, [], 0
    for number, line in enumerate(text.splitlines(), 1):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        if epoch is None:
            m = EPOCH_LINE.fullmatch(line)
            if not m:
                raise JudgeError(f"script {name}, line {number}: « epoch SECONDS » expected first")
            epoch = int(m.group(1))
            continue
        m = KEY_LINE.fullmatch(line)
        if not m:
            raise JudgeError(f"script {name}, line {number}: « COUNT KEYS » expected")
        count += int(m.group(1))
        if count > MAX_STEPS:
            raise JudgeError(f"script {name}: more than {MAX_STEPS} steps")
        steps.append(bytes.fromhex(m.group(2)) * int(m.group(1)))
    keys = b"".join(steps)
    if epoch is None or not 1 <= len(keys) // KEYS <= MAX_STEPS:
        raise JudgeError(f"script {name}: an epoch, then between 1 and {MAX_STEPS} steps")
    return epoch, keys


def seal(digests):
    """Each 32-byte digest of a screen replaced by its own SHA-256. The reference keeps only sealed digests: a step's
    seal tells whether a screen is right, but gives nothing a program could write in its place, since only the frame
    itself gives the digest whose SHA-256 the seal is. The program runs in the harness's process and could change
    what the harness writes (the charter, "Never"); with sealed references, the held-out script still holds out."""
    return b"".join(hashlib.sha256(digests[i:i + DIGEST]).digest() for i in range(0, len(digests), DIGEST))


def read_reference(text, name):
    """One line per step: the seal of the reference's screen, SHA-256 of the SHA-256 of its 64,768 bytes (pixels then
    palette)."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines or any(not DIGEST_LINE.fullmatch(line) for line in lines):
        raise JudgeError(f"reference {name}: one SHA-256 per line, in lower-case hexadecimal")
    return b"".join(bytes.fromhex(line) for line in lines)


class Project:
    NAME = "liero"
    PACKAGES = []  # the common image's compiler is enough
    SOURCES = ["src/*.c", "src/*.h", "include/liero.h"]
    REQUIRED_SOURCES = ["include/liero.h"]
    TOOLING = ["bee/judge"]
    BASE_HEADERS = ["include/liero.h"]
    BUILD = "bee/judge/build.sh"
    PREFIXES = ("liero_",)
    ALLOWED = ()
    SIDES = ("s",)
    # One scenario: the scripts played again at every repetition, so that every figure is read on each run of its own
    # and the judge checks it is the same number at every measured repetition (docs/common-judge.md, "Exact
    # figures": a figure no scenario returns would be read on verification alone, its agreement never checked).
    SCENARIOS = {"play": "s"}
    INSTRUCTIONS = ()
    METRICS = [(figure, "lower", "frames") for figure in FIGURES]  # the total, then one per scene (SCENES)
    # Counted, not measured: no sign test; B beyond doubt when it misses fewer frames than A, and a count that differs
    # from one repetition to the next stops the judge (an error, never an acceptance).
    EXACT = FIGURES
    METHOD = {
        "frames_missed": "steps whose screen (64,000 pixels and 768 palette bytes) differs from the reference's, "
                         "summed over the scripts; SHA-256 by the tip's harness, sealed (SHA-256 again) and compared "
                         "by the plug-in; exact",
        "scenes": "frames_missed_<scene>: the same count on the steps of one scene (SCENES: each script's scenes and "
                  "the step each starts at); the scenes' figures sum to frames_missed; exact",
        "rule": "no regression against the reference: every step the tip draws as the reference does, the candidate "
                "draws too (replaces « B's outputs are A's »)",
        "inputs": "the key scripts as they are at every repetition: a script cannot be perturbed without new "
                  "reference frames",
    }

    def __init__(self, options):
        if options:
            raise JudgeError("unknown options: " + ", ".join(sorted(options)))
        self.VERIFICATION = {"rule": "no regression against the reference (frames drawn by the tip stay drawn)"}

    # -------------------------------------------------------------- inputs

    def corpus(self, tooling):
        """For each script of the tip, two entries: (s_<name>, the bundle the harness reads) and (r_<name>, its
        reference digests). Every file read here is the tip's own (protected)."""
        def read(relative, limit=MAX_FILE):
            path = os.path.join(tooling, relative)
            if os.path.islink(path) or not os.path.isfile(path) or os.path.getsize(path) > limit:
                raise JudgeError(f"{relative}: missing, a link, or too large in the tip")
            with open(path, "rb") as f:
                return f.read()

        files = b"".join(len(d).to_bytes(4, "little") + d for d in (read(f"{DATA_FOLDER}/{n}") for n in DATA))
        names = sorted(n[:-5] for n in os.listdir(os.path.join(tooling, SCRIPTS)) if n.endswith(".keys"))
        if not names:
            raise JudgeError(f"no script in {SCRIPTS}")
        if sorted(SCENES) != names:
            raise JudgeError(f"the plug-in's SCENES name the scripts {sorted(SCENES)}, the tip holds {names}")
        corpus = []
        for name in names:
            if not SCRIPT_NAME.fullmatch(name):
                raise JudgeError(f"script name: {name!r}")
            epoch, keys = read_script(read(f"{SCRIPTS}/{name}.keys").decode("ascii"), name)
            reference = read_reference(read(f"{REFERENCE}/{name}.sha256").decode("ascii"), name)
            steps = len(keys) // KEYS
            if len(reference) != steps * DIGEST:
                raise JudgeError(f"reference {name}: {len(reference) // DIGEST} digests for {steps} steps")
            starts = [first for first, _ in SCENES[name]]
            if starts[0] != 1 or any(b <= a for a, b in zip(starts, starts[1:])) or starts[-1] > steps:
                raise JudgeError(f"SCENES of {name}: the first scene starts at step 1, each next one later, all within "
                                 f"its {steps} steps")
            bundle = b"LIEROBE1" + epoch.to_bytes(8, "little", signed=True) + files + steps.to_bytes(4, "little") + keys
            corpus += [(f"s_{name}", bundle), (f"r_{name}", reference)]
        return corpus

    def inputs_of(self, corpus):
        references = {n[2:]: d for n, d in corpus if n.startswith("r_")}
        # expected: the script's name (the judge renames every input, e0000…) and its reference, for the plug-in alone
        return [Input("s", n[2:], d, len(d), (n[2:], references[n[2:]])) for n, d in corpus if n.startswith("s_")]

    def verification(self, rng, corpus):
        return self.inputs_of(corpus)

    def repetition(self, rng, corpus):
        return self.inputs_of(corpus)

    def instructions(self, rng, corpus, prefix):
        return []

    # -------------------------------------------------------------- verification

    def digests(self, outputs, e, root, blame):
        """The harness's digests of one input, checked for shape, then sealed as the reference is (SEAL); `blame` is
        JudgeError for the tip, Refusal for B."""
        steps = len(e.expected[1]) // DIGEST
        h = outputs.require("s", f"{root}h/{e.name}")
        code, written = outputs.status("s", f"{root}e/{e.name}")
        if len(h) != steps * DIGEST or written != steps or code not in (0, 1):
            raise blame(f"{e.name}: the harness's outputs are not whole ({len(h) // DIGEST} digests, status {code} "
                        f"{written}, for {steps} steps)")
        return seal(h)

    def missed(self, h, reference):
        """For each step, whether its screen differs from the reference's."""
        return [h[i:i + DIGEST] != reference[i:i + DIGEST] for i in range(0, len(reference), DIGEST)]

    def figures(self, missed):
        """The figures, from each script's missed steps ({script: missed()}): frames_missed, the sum, and
        frames_missed_<scene> for every scene of SCENES, each the steps missed from where the scene starts to where the
        next starts (or the script ends). The scenes' figures sum to frames_missed."""
        values = dict.fromkeys(FIGURES, 0)
        for name, steps in missed.items():
            starts = [first for first, _ in SCENES[name]] + [len(steps) + 1]
            for (first, scene), end in zip(SCENES[name], starts[1:]):
                values[f"frames_missed_{scene}"] += sum(steps[first - 1:end - 1])
            values["frames_missed"] += sum(steps)
        return values

    def correct(self, a, b, e, root=""):
        """The rule, the same in every mode: B draws, exactly as the reference, every step A draws so. Returns, for
        each step, whether B misses it."""
        ha, hb, ref = self.digests(a, e, root, JudgeError), self.digests(b, e, root, Refusal), e.expected[1]
        for i in range(0, len(ref), DIGEST):
            if ha[i:i + DIGEST] == ref[i:i + DIGEST] != hb[i:i + DIGEST]:
                raise Refusal(f"{e.name}: step {i // DIGEST + 1} is drawn by the tip as the reference draws it, "
                              f"not by the candidate")
        return self.missed(hb, ref)

    def verify(self, a, b, inputs):
        for e in inputs:
            self.correct(a, b, e)
        return len(inputs)

    def fixed(self, outputs, corpus):
        return self.figures({e.expected[0]: self.missed(self.digests(outputs, e, "", JudgeError), e.expected[1])
                             for e in self.inputs_of(corpus)})

    def scenario(self, s, a, b, inputs, measurement):
        """Each output of the scenario is checked by the rule of correctness; every figure is read again on the timed
        outputs (it replaces fixed()'s, read on verification), so that it carries its proof."""
        mine = [e for e in inputs if e.side == self.SCENARIOS[s]]
        return self.figures({e.expected[0]: self.correct(a, b, e, f"{s}/") for e in mine}), len(mine)
