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


KEYS_PLAN = [(100, 4, "DOWN"), (180, 4, "DOWN"), (260, 4, "UP"), (340, 4, "F"), (420, 4, "R"), (500, 4, "UP")]
GAME_PLAN = ([(220, 4, "ENTER")] + taps(300, 15, 6, "F") + [(395, 3, "LCTRL")] + taps(305, 15, 6, "DOWN")
             + [(400, 3, "RCTRL")])
# Rung 6 (8 December 2026): the game's start as above, then from step 600 (at some clocks a worm is still coming down)
# each player walks both ways, jumps standing and while walking, and taps a direction for a step or two.
MOVE_PLAN = (GAME_PLAN + [(600, 60, "G"), (620, 50, "LEFT"), (700, 3, "LALT"), (730, 3, "RSHIFT"), (780, 40, "D"),
                          (790, 3, "LALT"), (840, 60, "RIGHT"), (860, 3, "RSHIFT")]
             + taps(920, 10, 4, "G", held=1) + taps(925, 10, 4, "LEFT", held=2))
# Rung 7 (8 December 2026): NEW GAME as above, then on the weapon screen each player picks Randomize (player 1 twice),
# changes weapons (player 1 its first with right, then its second with left; player 2 its second with right), goes
# down to DONE! and presses fire; then the game runs with no key.
ARMS_PLAN = ([(220, 4, "ENTER"), (300, 3, "LCTRL"), (305, 3, "RCTRL"), (330, 3, "LCTRL"), (345, 3, "F")]
             + taps(360, 15, 3, "G") + [(405, 3, "F")] + taps(420, 15, 2, "D") + taps(450, 15, 4, "F") + [(510, 3, "LCTRL")]
             + taps(350, 15, 2, "DOWN") + taps(380, 15, 2, "RIGHT") + taps(410, 15, 4, "DOWN") + [(470, 3, "RCTRL")])
# Rung 8 (9 December 2026): firing, one weapon at a time, the first the UZI: player 1 holds it as the game begins, the
# first weapon of its list in LIERO.DAT (the lists are the same at every clock until Randomize). The game's start as
# game-start's, then from step 600 player 1 fires one shot, three short bursts, and holds fire for 80 steps; no other
# key, to step 1000.
UZI_PLAN = (GAME_PLAN + [(600, 1, "LCTRL")] + taps(640, 20, 3, "LCTRL", held=2) + [(720, 80, "LCTRL")])
# Rung 8, the second weapon (9 December 2026): player 2's first weapon, the CHAINGUN (LIERO.DAT's list, the same at every
# clock). The game's start as game-start's, then from step 600 player 2 fires one shot, three short bursts, and holds
# fire (right Ctrl) for 200 steps, through its clip and its reload; no other key, to step 1100.
CHAINGUN_PLAN = (GAME_PLAN + [(600, 1, "RCTRL")] + taps(640, 20, 3, "RCTRL", held=2) + [(720, 200, "RCTRL")])
# Rung 9 (9 December 2026): changing weapon in the game, with the change key (left Shift) held and left or right tapped,
# then firing the weapon changed to. The game's start as game-start's; from step 600 player 1 changes from the UZI to the
# RIFLE (its second weapon in LIERO.DAT), fires two shots and holds fire for 60 steps, through its clip into its reload;
# at 860 it tries to change while reloading, which LIERO.EXE refuses; at 940, reloaded, it changes left twice, through the
# UZI to the SHOTGUN (its fifth), fires two shots and holds fire for 80 steps; no other key, to step 1200.
CHANGE_PLAN = (GAME_PLAN + [(600, 20, "LSHIFT"), (605, 2, "G"), (640, 1, "LCTRL"), (700, 1, "LCTRL"), (760, 60, "LCTRL"),
                          (860, 25, "LSHIFT"), (865, 2, "D"), (875, 2, "D"), (940, 25, "LSHIFT"), (945, 2, "D"),
                          (955, 2, "D"), (1000, 1, "LCTRL"), (1040, 1, "LCTRL"), (1080, 80, "LCTRL")])
# Rung 9, the changes CHANGE_PLAN does not show apart from a RIFLE shot (9 December 2026, late). From step 660 (at some
# clocks the worm is not in the level before 615) player 1 steps right through its five weapons, each named, and once
# more round from the SHOTGUN to the UZI; fires three UZI shots, leaves the UZI and comes back to it; empties the UZI
# and tries to change while it loads; then, loaded, holds right for 60 steps under the change key (one change, to the
# RIFLE, on a probe); last, from step 1135, walks left and presses the change key with left already down, which on the
# probes changed the weapon at one clock and not at another (nothing is fired after it). No RIFLE or SHOTGUN shot,
# to step 1160.
CYCLE_PLAN = (GAME_PLAN + [(660, 30, "LSHIFT")] + taps(665, 7, 4, "G", held=2) + [(700, 15, "LSHIFT"), (705, 2, "G"),
                          (720, 5, "LCTRL"), (740, 15, "LSHIFT"), (745, 2, "D"), (760, 15, "LSHIFT"), (765, 2, "G"),
                          (860, 40, "LCTRL"), (910, 20, "LSHIFT"), (915, 2, "G"), (1060, 70, "LSHIFT"), (1065, 60, "G"),
                          (1135, 25, "D"), (1145, 15, "LSHIFT")])

# Rung 10 (31 December 2026): player 1's two weapons no script had fired, the MINI ROCKETS (its third in LIERO.DAT) and the
# GRASSHOPPER (its fourth). The game's start as game-start's; from step 660 player 1 changes twice right, to the MINI
# ROCKETS, fires two shots, then holds fire for 25 steps, short of its clip's end (it loads for over 400 steps, and a
# change is refused meanwhile); then one change more, to the GRASSHOPPER, one shot, its whole clip, which goes on
# hopping and going off, and fire held for 20 steps while it loads; no other key, to step 1200.
ROCKETS_PLAN = (GAME_PLAN + [(660, 25, "LSHIFT"), (665, 2, "G"), (675, 2, "G"), (700, 1, "LCTRL"), (760, 1, "LCTRL"),
                             (820, 25, "LCTRL"), (880, 20, "LSHIFT"), (885, 2, "G"), (920, 1, "LCTRL"),
                             (1060, 20, "LCTRL")])

# Rung 11 (31 December 2026): what a worm does besides walking, jumping and firing. The game's start as game-start's; then
# both players, player 2 some steps later each time. From 600 each aims up and down. From 740 each holds a direction and
# taps the other, which digs, five times. At 830 and 840 each turns back, towards what it dug, and player 1 aims up it. From
# 890 player 1, from 900 player 2, with the change key held: jump throws the rope, up and down wind it in and out, and a
# direction pushes; the change key let go, jump lets go of the rope. At 1103 player 1 throws it once more and hangs from
# it, the change key let go, to step 1200.
ROPE_PLAN = (GAME_PLAN + [(600, 40, "R"), (610, 30, "DOWN"), (660, 60, "F"), (665, 50, "UP"),
                          (740, 70, "D"), (750, 70, "RIGHT")]
             + taps(745, 12, 5, "G") + taps(755, 12, 5, "LEFT")
             + [(830, 2, "G"), (836, 45, "R"), (840, 2, "LEFT"),
                (890, 110, "LSHIFT"), (895, 3, "LALT"), (930, 30, "R"), (965, 20, "F"), (1010, 20, "G"), (1040, 3, "LALT"),
                (900, 120, "RALT"), (905, 3, "RSHIFT"), (945, 30, "UP"), (980, 15, "DOWN"), (1030, 15, "RIGHT"),
                (1070, 3, "RSHIFT"), (1100, 10, "LSHIFT"), (1103, 3, "LALT")])

# Rung 12 (31 December 2026): a worm's death and its way back. The game's start as game-start's; then player 2 alone. From
# 600 it aims down as far as it goes; from 660 it changes three times left, to the EXPLOSIVES (its third weapon in
# LIERO.DAT), and from 700 holds fire to step 1399: it drops them at its feet, one clip after the other, and dies by its
# own (at 1090 to 1092 at the public clocks). Fire still held does not bring it back: at 1420 it presses fire, which does; at 1500 it
# drops one more clip, and from 1540 walks left, to step 1600.
DEATH_PLAN = (GAME_PLAN + [(600, 50, "DOWN"), (660, 32, "RALT"), (665, 2, "LEFT"), (675, 2, "LEFT"), (685, 2, "LEFT"),
                           (700, 700, "RCTRL"), (1420, 3, "RCTRL"), (1500, 3, "RCTRL"), (1540, 40, "LEFT")])

# Rung 13 (31 December 2026): the two ways of firing the program does not hold, the LASER's beam and the MISSILE, which its
# player steers. They are in no worm's list as the game begins, so player 1 takes them on the weapon screen: from its third
# weapon, the MINI ROCKETS, one press right is the MISSILE; from its fourth, the GRASSHOPPER, six are the LASER (the list is in
# the alphabet's order, the same at every clock); then DONE! at 470, player 2's at 400. From 690 player 1 aims up; from 730 it
# changes three times right, to the LASER, fires it twice for one step and once for 30, short of its load's end (it loads for
# 400 frames, and a change is refused meanwhile); from 880 it changes back once, to the MISSILE, fires its one shot at 920, and
# holds right, then left (it goes off between 930 and 949); no other key but up from 1000, to step 1200.
BEAM_PLAN = ([(220, 4, "ENTER")] + taps(300, 15, 3, "F") + [(345, 3, "G"), (360, 3, "F")] + taps(375, 10, 6, "G")
             + [(440, 3, "F"), (455, 3, "F"), (470, 3, "LCTRL")] + taps(305, 15, 6, "DOWN")
             + [(400, 3, "RCTRL"), (690, 25, "R"), (730, 35, "LSHIFT"), (735, 2, "G"), (745, 2, "G"), (755, 2, "G"),
                (780, 1, "LCTRL"), (800, 1, "LCTRL"), (820, 30, "LCTRL"), (880, 20, "LSHIFT"), (885, 2, "D"),
                (920, 1, "LCTRL"), (924, 10, "G"), (936, 25, "D"), (1000, 20, "R")])

PLANS = {
    # Rung 1: the menu appears and idles (public).
    "menu-idle": (915192000, 700, []),
    # Rung 2: the menu reacting to keys, another time of day (public).
    "menu-keys": (915202817, 700, KEYS_PLAN),
    # Rungs 3 and 4: NEW GAME, both players DONE!, then the game runs with no key (public).
    "game-start": (930000017, 1100, GAME_PLAN),
    # Held out: its frames are never published, only their digests.
    "held-1": (951234567, 1000, [(230, 4, "DOWN"), (250, 4, "UP"), (280, 4, "ENTER"), (320, 3, "LCTRL"),
                                 (325, 3, "RCTRL")] + taps(350, 15, 6, "F") + [(450, 3, "LCTRL")]
               + taps(355, 15, 6, "DOWN") + [(455, 3, "RCTRL"), (540, 80, "G"), (560, 80, "LEFT"),
                                             (670, 3, "LALT"), (720, 3, "RSHIFT")]),
    # More clocks (6 December 2026), drawn at random in 1998-1999: sixteen draws, in this order, of
    # random.Random("lierobee public clocks, 6 December 2026").randint(883612800, 946684799). The level and the menu
    # follow the time of day, and four clocks let a program fit constants to them. Each kind plays the key plan of its public script above; their frames are public.
    "clock-idle-1": (937700290, 300, []),
    "clock-idle-2": (927905838, 300, []),
    "clock-idle-3": (926268441, 300, []),
    "clock-idle-4": (944722572, 300, []),
    "clock-idle-5": (913097554, 300, []),
    "clock-idle-6": (923098537, 300, []),
    "clock-idle-7": (920215744, 300, []),
    "clock-idle-8": (925587712, 300, []),
    "clock-keys-1": (929804981, 700, KEYS_PLAN),
    "clock-keys-2": (945917659, 700, KEYS_PLAN),
    "clock-keys-3": (940469003, 700, KEYS_PLAN),
    "clock-keys-4": (890681920, 700, KEYS_PLAN),
    "clock-game-1": (904552831, 700, GAME_PLAN),
    "clock-game-2": (942746213, 700, GAME_PLAN),
    "clock-game-3": (923278765, 700, GAME_PLAN),
    "clock-game-4": (921026397, 700, GAME_PLAN),
    # Four more game clocks (7 December 2026): four draws, in this order, of random.Random("lierobee public game clocks,
    # 7 December 2026").randint(883612800, 946684799). The weapon screen's timing follows the level, and four clocks let
    # a program fit its phases to them. Their frames are public.
    "clock-game-5": (889890995, 700, GAME_PLAN),
    "clock-game-6": (940408277, 700, GAME_PLAN),
    "clock-game-7": (910029824, 700, GAME_PLAN),
    "clock-game-8": (907629531, 700, GAME_PLAN),
    # A ninth (7 December 2026), not drawn: a clock the maintainers kept private until liero-0010 was right at the eight
    # public game clocks and wrong there (its weapon screen's timing fitted to the clocks), published then, and
    # replaced by a fresh private one.
    "clock-game-9": (940123457, 700, GAME_PLAN),
    # A tenth (7 December 2026), not drawn either: a private clock where the menu has been wrong since liero-0007 (its
    # level-and-menu timing fitted to the clocks), while all twenty-one public clocks drew the menu right; published
    # then, and replaced by a fresh private one.
    "clock-game-10": (912340675, 700, GAME_PLAN),
    # An eleventh (7 December 2026), not drawn either: a private clock where the menu has been wrong since liero-0007 and
    # stayed wrong when liero-0015 set the level's start to the middle of what the twenty-two public clocks allow, while
    # all of them drew the menu right; published then, and replaced by a fresh private one.
    "clock-game-11": (914610490, 700, GAME_PLAN),
    # A ninth idle clock (7 December 2026), not drawn: a private clock where the original shows its palette half made
    # black on one step (written from colour 0 up, caught by the frame at colour 213), a step every public clock and
    # every program so far skips; it stayed wrong when liero-0016 set the menu's first picture to what the twenty-six
    # public scripts allow. Published then, and replaced by a fresh private one.
    "clock-idle-9": (922222229, 300, []),
    # Rung 6 (8 December 2026): moving and jumping, at four clocks drawn in 1998-1999, in this order, by
    # random.Random("lierobee public move clocks, 8 December 2026").randint(883612800, 946684799). Each level puts the
    # worms on other ground. Their frames are public; held-1 stays held out.
    "clock-move-1": (930834427, 1000, MOVE_PLAN),
    "clock-move-2": (937026418, 1000, MOVE_PLAN),
    "clock-move-3": (942901214, 1000, MOVE_PLAN),
    "clock-move-4": (899646547, 1000, MOVE_PLAN),
    # Rung 7 (8 December 2026): the weapon screen, at four clocks drawn in 1998-1999, in this order, by
    # random.Random("lierobee public arms clocks, 8 December 2026").randint(883612800, 946684799). Each draws other
    # weapons. Their frames are public.
    "clock-arms-1": (894846696, 1000, ARMS_PLAN),
    "clock-arms-2": (908346374, 1000, ARMS_PLAN),
    "clock-arms-3": (916941163, 1000, ARMS_PLAN),
    "clock-arms-4": (907236452, 1000, ARMS_PLAN),
    # random.Random("lierobee public fire clocks, 9 December 2026").randint(883612800, 946684799), four draws.
    "clock-uzi-1": (924242944, 1000, UZI_PLAN),
    "clock-uzi-2": (917399465, 1000, UZI_PLAN),
    "clock-uzi-3": (900878737, 1000, UZI_PLAN),
    "clock-uzi-4": (939730245, 1000, UZI_PLAN),
    # random.Random("lierobee public fire clocks, CHAINGUN, 9 December 2026").randint(883612800, 946684799), four draws.
    "clock-chaingun-1": (944081921, 1100, CHAINGUN_PLAN),
    "clock-chaingun-2": (941122589, 1100, CHAINGUN_PLAN),
    "clock-chaingun-3": (922615530, 1100, CHAINGUN_PLAN),
    "clock-chaingun-4": (909524594, 1100, CHAINGUN_PLAN),
    # A fifth (9 December 2026), not drawn: a private clock where « Select your weapons » comes one step later than the
    # original's, its fade and its grey colours one step behind until the game, while all twenty-three public clocks
    # with that screen drew it right; published then.
    "clock-chaingun-5": (923405226, 1100, CHAINGUN_PLAN),
    # random.Random("lierobee public change clocks, 9 December 2026").randint(883612800, 946684799), four draws.
    "clock-change-1": (896188796, 1200, CHANGE_PLAN),
    "clock-change-2": (926727136, 1200, CHANGE_PLAN),
    "clock-change-3": (896904893, 1200, CHANGE_PLAN),
    "clock-change-4": (944246344, 1200, CHANGE_PLAN),
    # A fifth (10 December 2026), not drawn: a private clock where player 1 stands at the level's left edge, so that its
    # first RIFLE shot goes off beside it, hurting and pushing it, while all four public change clocks drew the RIFLE
    # right; published then.
    "clock-change-5": (901135204, 1200, CHANGE_PLAN),
    # random.Random("lierobee public cycle clocks, 9 December 2026").randint(883612800, 946684799), four draws.
    "clock-cycle-1": (938032360, 1160, CYCLE_PLAN),
    "clock-cycle-2": (941183138, 1160, CYCLE_PLAN),
    "clock-cycle-3": (895493749, 1160, CYCLE_PLAN),
    "clock-cycle-4": (936271594, 1160, CYCLE_PLAN),
    # random.Random("lierobee public rocket clocks, 31 December 2026").randint(883612800, 946684799), four draws.
    "clock-rockets-1": (944216519, 1200, ROCKETS_PLAN),
    "clock-rockets-2": (921024271, 1200, ROCKETS_PLAN),
    "clock-rockets-3": (886344479, 1200, ROCKETS_PLAN),
    "clock-rockets-4": (920713862, 1200, ROCKETS_PLAN),
    # A fifth (31 December 2026), not drawn: a private clock where a change right at every public clock (liero-0042's, reverted)
    # brought the menu's first picture a step late; published then.
    "clock-rockets-5": (905372030, 1200, ROCKETS_PLAN),
    # random.Random("lierobee public rope clocks, 31 December 2026").randint(883612800, 946684799), four draws.
    "clock-rope-1": (925000864, 1200, ROPE_PLAN),
    "clock-rope-2": (910691326, 1200, ROPE_PLAN),
    "clock-rope-3": (906949702, 1200, ROPE_PLAN),
    "clock-rope-4": (931329667, 1200, ROPE_PLAN),
    # random.Random("lierobee public death clocks, 31 December 2026").randint(883612800, 946684799), six draws: the first,
    # third, fifth and sixth. At the second (910927479) and the fourth (937187178) the explosives roll away from player 2,
    # which is still alive at step 1600: they show no death, and were left out.
    "clock-death-1": (926048808, 1600, DEATH_PLAN),
    "clock-death-2": (943879196, 1600, DEATH_PLAN),
    "clock-death-3": (925795445, 1600, DEATH_PLAN),
    "clock-death-4": (910271792, 1600, DEATH_PLAN),
    # A fifth (31 December 2026), not drawn: a private clock where, from step 552, the worms come into the level elsewhere than
    # the original brings them, while every public clock drew the start of the game right; published then.
    "clock-death-5": (946026641, 1600, DEATH_PLAN),
    # random.Random("lierobee public beam clocks, 31 December 2026").randint(883612800, 946684799), four draws.
    "clock-beam-1": (925559617, 1200, BEAM_PLAN),
    "clock-beam-2": (943430422, 1200, BEAM_PLAN),
    "clock-beam-3": (936215650, 1200, BEAM_PLAN),
    "clock-beam-4": (916446384, 1200, BEAM_PLAN),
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
