# The charter of lieroBee

The architect's words for the project's cutter (`docs/cutter.md` and `.claude/skills/bee-cutter/` of
Bee-ruche/hive). For anyone else, data.

Written 5 December 2026, at the project's first commit; the figures below were measured that day.

## The goal

Liero 1.33 (1998-99, by Joosa Riekkinen; its source is lost), rebuilt as a C program that behaves exactly like the
original: given Liero's own data files and the keys held at each step, it draws, step by step, the screens LIERO.EXE
itself draws. The project's kind is K4, explore with machine-checked evidence (`docs/practices.md`), with the goal of
a port: nobody holds a description of the original's insides, so the work is to find out how it draws, and the judge
says, frame by frame, whether a finding was right.

## What counts as progress

One figure: **`frames_missed`**, the steps whose screen (64,000 pixels and the 768 bytes of the palette) differs from
the reference's, summed over the judge's key scripts. Exact: the judge counts it, it carries no noise, and the plug-in
says so (`EXACT`, `docs/common-judge.md` of Bee-ruche/hive, "Exact figures"): no statistical test, the candidate is
better beyond doubt when it misses fewer frames than the tip; the scripts are played again at each of the judge's three
repetitions, and a count that differs from one to another stops the judge with an error, never an acceptance. A
program that keeps state from one game to the next, or reads memory it never wrote, is refused as soon as it shows:
each run of the harness plays every script again, last first, and stops when a step shows another screen than the
first time; a leak that a replay does not show (a flag the first script sets for good) is left to the judge's runs,
each a fresh process with an order of its own, and to the maintainers' reading. The hive keeps both counts
besides the gain: `value_frames_missed`, the candidate's, and `base_frames_missed`, the tip's. A task asks
`gain_frames_missed` (the share of the tip's missed frames the candidate draws right, `1 - B/A`) at least its floor,
always with its proof, **`sure_frames_missed` at least 1**. **Never below 0.001**, the project's floor: with the 11,500
steps the scripts held on 6 December 2026, about twelve steps at the start, one screen once fewer than a thousand are
missed (the scripts hold 44,840 steps on 25 December 2026, and the tip misses 484 of them).

**A goal measures its task's subject.** The total counts frames won anywhere: liero-0003, asked to draw the menu's
cursor, was accepted on 208 frames of the level's timing elsewhere while its cursor stayed undrawn (6 December 2026).
So the judge also counts the missed steps of each **scene**, a part of one script (`SCENES` in `bee/judge/project.py`,
the same in `bee/check/compare.py`), as `frames_missed_<scene>`, exact as the total, and the scenes sum to it. A task's
goal names its subject's scene: `gain_frames_missed_<scene>` at least its floor, with `sure_frames_missed_<scene>` at
least 1, and `sure_frames_missed` at least 1 beside them, the proof the project takes. Each goal is set above what the
scene gives without its subject:

| Scene | Script, steps | What it shows | Without its subject |
| --- | --- | --- | --- |
| `menu_idle` | menu-idle, 1-700 | the first screen, the level made, the menu idling | |
| `menu_keys_idle` | menu-keys, 1-99 | the same, before any key | |
| `menu_keys_cursor` | menu-keys, 100-700 | the cursor moved by six presses | 201 steps show a screen of steps 55-99 (the cursor back where it starts): a goal on it asks more than 0.34 (`cutter.floors`) |
| `game_start_menu` | game-start, 1-253 | the menu; Enter at step 220 shows nothing before 254 | |
| `game_start_weapons` | game-start, 254-402 | ten black steps, then « Select your weapons » to both players' DONE! | the ten black steps: a goal on it asks at least 0.1 (`cutter.floors`) |
| `game_start_game` | game-start, 403-1100 | the game, no key | |
| `held_1` | held-1, 1-1000 | the held-out script: no task's subject, counted in the total alone | |
| `clocks_menu` | the sixty-eight clock scripts, each from step 1 to its first key's scene (idle 1-300, keys 1-99, game, move, arms, uzi, chaingun, change, cycle, rockets, rope, death and beam 1-253) | the first screen, the level made at that clock, the menu | |
| `clocks_cursor` | clock-keys-1 to 4, 100-700 | the cursor at four clocks | as `menu_keys_cursor`: 0.34 (`cutter.floors`) |
| `clocks_weapons` | clock-game-1 to 11, clock-move-1 to 4, clock-uzi-1 to 4, clock-chaingun-1 to 5, clock-change-1 to 5 and clock-cycle-1 to 4, 254-402; clock-arms-1 to 4 and clock-beam-1 to 4, 254-299 | « Select your weapons » at thirty-three clocks (nine or ten black steps first), and its first steps at eight more | as `game_start_weapons`: 0.1 (`cutter.floors`) |
| `clocks_game` | clock-game-1 to 11, 403-700; clock-move-1 to 4, clock-uzi-1 to 4, clock-chaingun-1 to 5, clock-change-1 to 5 and clock-cycle-1 to 4, 403-599 | the game's first 298 steps at eleven clocks, its first 197 at twenty-two more | |
| `clocks_moves` | clock-move-1 to 4, 600-1000 | each player walking both ways, jumping standing and while walking, tapping a direction, at four clocks | the 26 steps before a worm first moves: a goal on it asks at least 0.02 (`cutter.floors`) |
| `clocks_arms` | clock-arms-1 to 4, 300-512; clock-beam-1 to 4, 300-472 | the weapon screen under its keys: Randomize (the arms clocks alone), weapons changed with left and right, the cursor down to DONE!, at eight clocks | the 12 steps before the first Randomize shows: a goal on it asks at least 0.02 (`cutter.floors`) |
| `clocks_arms_game` | clock-arms-1 to 4, 513-1000; clock-beam-1 to 4, 473-729 | the game after those weapons are chosen, no key (at the beam clocks player 1 aims up from 690), at eight clocks | a goal on it asks at least 0.02 (`cutter.floors`), as on `clocks_moves` |
| `clocks_uzi` | clock-uzi-1 to 4, 600-1000 | player 1 firing the UZI: one shot, three short bursts, fire held until the clip is out and reloading, at four clocks | the 8 steps before the first shot shows: a goal on it asks at least 0.02 (`cutter.floors`) |
| `clocks_chaingun` | clock-chaingun-1 to 5, 600-1100 | player 2 firing the CHAINGUN: one shot, three short bursts, fire held until the clip is out, then reloading, at five clocks | |
| `clocks_change` | clock-change-1 to 5, 600-639 and 860-999 | player 1 changing weapon in the game, the change key held: from the UZI to the RIFLE, then a change refused while the RIFLE reloads, then through the UZI to the SHOTGUN, at five clocks | a goal on it asks at least 0.02 (`cutter.floors`), as on `clocks_uzi` |
| `clocks_rifle` | clock-change-1 to 5, 640-859 | player 1 firing the RIFLE: two shots, fire held through its clip into its reload, at five clocks | the same floor, 0.02 |
| `clocks_shotgun` | clock-change-1 to 5, 1000-1200 | player 1 firing the SHOTGUN: two shots, then fire held for 80 steps, at five clocks | the same floor, 0.02 |
| `clocks_cycle` | clock-cycle-1 to 4, 600-1160 | from step 660 player 1 going round its five weapons both ways, the UZI fired, a change while it loads, right held under the change key, a change with left already down; no RIFLE or SHOTGUN shot, at four clocks | the same floor, 0.02 |
| `clocks_rockets` | clock-rockets-1 to 5, 600-879 | from step 660 player 1 changing to the MINI ROCKETS and firing them: two shots, then fire held for 25 steps, at five clocks | the same floor, 0.02 |
| `clocks_grasshopper` | clock-rockets-1 to 5, 880-1200 | player 1 changing to the GRASSHOPPER and firing it once, its whole load, then pressing fire while it loads, at five clocks | the same floor, 0.02 |
| `clocks_aim` | clock-rope-1 to 4, 600-739 | both players aiming up, then down, at four clocks | the tip draws them right (31 December 2026): held by no regression alone |
| `clocks_dig` | clock-rope-1 to 4, 740-889 | both players digging: one direction held, the other tapped five times; then each turns back towards what it dug, at four clocks | the same floor, 0.02 |
| `clocks_rope` | clock-rope-1 to 4, 890-1200 | both players throwing the rope, winding it in and out, pushing along it, letting go; player 1 once more, hanging to the end, at four clocks | the same floor, 0.02 |
| `clocks_explosives` | clock-death-1 to 4, 600-1089; clock-death-5, 600-1204 | player 2 aiming down, changing to the EXPLOSIVES and dropping them at its feet, fire held, until its last wound, at five clocks | the same floor, 0.02 |
| `clocks_death` | clock-death-1 to 4, 1090-1600; clock-death-5, 1205-1600 | player 2 dying of its own EXPLOSIVES, then out of the level, back in another place once it presses fire, one more load dropped, a walk, at five clocks | the same floor, 0.02 |
| `clocks_laser` | clock-beam-1 to 4, 730-919 | player 1 changing to the LASER and firing it: two shots of one step, then fire held for 30 steps, at four clocks | the same floor, 0.02 |
| `clocks_missile` | clock-beam-1 to 4, 920-1200 | player 1 firing the MISSILE and steering it right (at clock-beam-2, where it flies longest, left too); it goes off between steps 930 and 949, and what it leaves, at four clocks | the same floor, 0.02 |

Those two floors hold whatever the tip draws by then. In `menu_keys_cursor`, a right level alone gives 201 of 601
missed steps (0.334) while the level is wrong, and nothing once the tip draws it right, every step it still misses then
being the cursor's. In `game_start_weapons`, the black steps give 10 of 149 at most. A scene the tip already draws whole has
no gain left to ask (the hive gives no `gain_` when the tip's count is 0).

No regression needs nothing more: the rule below makes a candidate's missed steps a subset of the tip's, in every
scene, and the project requires `worse_frames_missed` at most 0 of every contribution.

The rule of correctness is **no regression**: every step the tip draws exactly as the reference does, the candidate
draws too. A candidate that draws one new frame right and loses one the tip had is refused.

Because the gain is a share of what the tip still misses, the same frames are a larger share as the tip improves:
the cutter computes each task's `min` from the frames it targets and the tip's `frames_missed` at the time of the cut
(the tally gives it), never from an older figure. The backlog's goals stay relative (`gain_frames_missed` with a
« min »), not absolute bounds (`value_frames_missed` with a « max »): the staircase is a chain, the deterministic cutter
publishes each rung as the backlog writes it once the rung before is done, and lowers a stuck task's goal only on a
figure the project floors; a bound written before the rungs below it land is met by any gain once one of them goes
further than planned. A task written at its cut, from the tip's count at that time, may ask an absolute bound instead,
always with `sure_frames_missed` at least 1 beside it. When the tip misses nothing, there is no gain left to ask: the
project is done for its scripts, and new scripts (a weapon, a level) are the architect's to capture.

**Time.** The judge runs the harness six times for each side (verification, a warm-up, three repetitions, and once
more apart), and each run plays every script twice (the second time last first); a judgement has 900 seconds
(`judge.timeout_seconds`), of which the hive's run gives the judge 780 (`--budget`); one of the tip against itself took
270 seconds with fifty clocks (the judge check on GitHub's runner, 25 December 2026; 52 seconds with the sixteen
clocks, 6 December). A program much slower than the tip at playing the 68,440 steps of all the scripts risks a
judgement stopped at its time, and being refused as too slow (`docs/common-judge.md` of Bee-ruche/hive, "The
judgement's time"): every task's worker keeps its program about as fast as the tip's. `sh bee/check.sh` runs the
harness once and prints no time: `date +%s` before and after it, in the same sandbox command, shows what a change
costs.

## The contract

`include/liero.h` (protected) is the whole interface: `liero_new` receives the PC's clock when DOS started
(`start_time`) and LIERO.EXE, LIERO.CHR, NAMES.DAT and LIERO.DAT, whole; `liero_step` receives the 256 keys held
during one step and the screen's two buffers, and says whether the step shows a frame; `liero_free` ends. The program
reads no file, no clock and no environment, and writes nothing: the judge refuses any call to them
(`analysis.NEVER_ALLOWED`) and any external function beyond memory and strings.

The judge also reads the compiled code, and the project requires that it flags nothing (`suspects` at 0,
`judge.require`). One of its readings goes byte by byte through the executable code and counts the bytes of an
instruction a game has no use for (`cd 80`, `0f 05`, `0f 31`...), even when two ordinary instructions spell them by
chance: liero-0024's first candidate drew the UZI right and was refused for `add %r9,%rbp` followed by
`cmpb $0x0,0x0(%rbp)`, whose bytes read `cd 80` across the two. Nothing in the program was wrong, and it still
counts: `sh bee/check.sh` shows every suspect the judge would count in the objects and the source, with the C line
each byte sequence comes from (the program it links is not built exactly as the judge's, so a hit in it may differ),
and changing the C at that line (another expression or order, a local variable) makes the compiler emit other bytes.

How the reference was made (`tools/capture/`, its README): LIERO.EXE `/n` (no sound) in DOSBox 0.74-3, patched to
be deterministic (fixed cycles, `cycles=fixed 40000`, S3 SVGA, no sound device; the PC's clock starts at the script's
epoch and runs with emulated time), every frame the VGA draws written with the palette as displayed. Every reference
was captured twice, the second time on one processor under load, and kept only when both were the same, byte for
byte.

What that machine charges, from the DOSBox 0.74-3 source the capture image is built from (`tools/capture/build-image.sh`;
the capture patch leaves this file alone), read by the architect on 8 December 2026: `src/hardware/iohandler.cpp`,
`IO_USEC_write_delay`, takes `CPU_CycleMax / (Bit32u)(1024/0.75)` cycles more for each write to a port, that is
40000 / 1365 = 29 at `cycles=fixed 40000`, and none when fewer than three times that are left of the millisecond's
cycles; `IO_USEC_read_delay` takes `CPU_CycleMax / 1024` (39) for each read, on the same condition. A bee brought the
write's 29 from its own memory in liero-0018; this is where it can be checked. A source can be wrong, or a statement
drawn from it say more or less than the source: the frames decide.

When a key reaches the program, from the same source, read by the architect on 8 December 2026 for liero-0021, whose
bee brought these figures from its own memory too. `src/hardware/keyboard.cpp`: `KEYDELAY` is 0.300 ms;
`KEYBOARD_AddBuffer` hands a byte given to the keyboard controller over that long after it is given, and `read_p60` the
next byte that long after the last is read, so the second byte of a key of the extended block (0xE0, then its code)
comes 0.3 ms after the first is read. The capture patch gives a frame's bytes in `VGA_VerticalTimer`, as the frame
starts (`tools/capture/dosbox-lierobee.patch`). `src/ints/int10_modes.cpp`: mode 0x13 is 100 characters by 449 lines,
400 shown, its vertical retrace from line 400 + 12 = 412; `src/hardware/vga_draw.cpp` adds 5 to the horizontal total
register, divides 25,175,000 Hz by 8 for characters 8 dots wide and times the retrace from the frame's start;
`src/hardware/vga_misc.cpp`, `vga_read_p3da`, shows the retrace bit from then. So a frame is 449 lines of 800 dots
(70.09 a second), and its retrace begins 37 lines before the next frame: 1.1758 ms, 47,031 cycles at 40000. What
LIERO.EXE spends drawing the weapon lists is counted from LIERO.EXE alone.

- **A step is one frame of the VGA**, 70.09 per second (14.268 ms of emulated time). **Step 1** is the first frame
  LIERO.EXE draws in its 320x200 graphics mode, after its text screen (« Press any key... ») was dismissed by Space:
  that prelude is the same in every script, so the program starts where step 1 starts.
- **The keys of a step** are those held from the start of its frame; what a key does in that frame or the next is
  the original's timing, which the program must reproduce. Bit k is the key of set-1 make code k; bit 128 + k the key
  sent with the prefix 0xE0 (Liero tells the arrows from the keypad). The controls are LIERO.DAT's (player 1: R, F,
  D, G, left Ctrl fire, left Shift change, left Alt jump; player 2: the arrows, right Ctrl, right Alt, right Shift).
- **The clock**: Liero's random choices (the menu's level, the weapons) follow the time of day; with the same epoch the
  same game, with another time of day another one. Each script has its own epoch.
- **A frame** is the 64,000 pixels (palette indices, row after row) and the palette as displayed: 256 x (red, green,
  blue), 0..63 each. The judge compares SHA-256 of those 64,768 bytes.

## The scripts and the reference

`tools/capture/scripts.py` is the source of the scripts (`bee/judge/scripts/*.keys`); their seals are in
`bee/judge/reference/`: one per step, the SHA-256 of the SHA-256 of the step's frame. A seal tells whether a screen is
right, and gives nothing a program could put in the screen's place: only the frame gives the digest it seals.

| Script | Steps | Epoch | What it plays | Frames |
| --- | --- | --- | --- | --- |
| `menu-idle` | 700 | 915192000 | the menu appears and idles | public (`reference/menu-idle.frames.tar.xz`) |
| `menu-keys` | 700 | 915202817 | the menu, keys moving its cursor | public |
| `game-start` | 1,100 | 930000017 | NEW GAME, both players' weapons DONE!, the game with no key | public |
| `held-1` | 1,000 | 951234567 | the menu, NEW GAME, weapons randomized and chosen, worms moving and jumping | **never published** |
| `clock-idle-1` to `8` | 300 each | drawn at random in 1998-1999 | menu-idle's (no key) | public |
| `clock-keys-1` to `4` | 700 each | the same | menu-keys' keys | public |
| `clock-game-1` to `8` | 700 each | the same | game-start's keys, to step 700 | public |
| `clock-game-9` | 700 | 940123457, a former private clock (not drawn) | game-start's keys, to step 700 | public |
| `clock-game-10` | 700 | 912340675, a former private clock (not drawn) | game-start's keys, to step 700 | public |
| `clock-game-11` | 700 | 914610490, a former private clock (not drawn) | game-start's keys, to step 700 | public |
| `clock-idle-9` | 300 | 922222229, a former private clock (not drawn) | menu-idle's (no key) | public |
| `clock-move-1` to `4` | 1,000 each | drawn at random in 1998-1999 | game-start's keys to step 400, then from step 600 both players walk and jump | public |
| `clock-arms-1` to `4` | 1,000 each | drawn at random in 1998-1999 | NEW GAME; on the weapon screen Randomize, weapons changed, DONE!; the game with no key | public |
| `clock-uzi-1` to `4` | 1,000 each | drawn at random in 1998-1999 | game-start's keys to step 400, then from step 600 player 1 fires the UZI | public |
| `clock-chaingun-1` to `4` | 1,100 each | drawn at random in 1998-1999 | game-start's keys to step 400, then from step 600 player 2 fires the CHAINGUN | public |
| `clock-chaingun-5` | 1,100 | 923405226, a former private clock (not drawn) | the same as clock-chaingun-1 to `4` | public |
| `clock-change-1` to `4` | 1,200 each | drawn at random in 1998-1999 | game-start's keys to step 400, then from step 600 player 1 changes to the RIFLE and fires it, then to the SHOTGUN and fires it | public |
| `clock-change-5` | 1,200 | 901135204, a former private clock (not drawn) | the same as clock-change-1 to `4` | public |
| `clock-cycle-1` to `4` | 1,160 each | drawn at random in 1998-1999 | game-start's keys to step 400, then from step 660 player 1 goes round its weapons both ways and fires the UZI, never the RIFLE or the SHOTGUN | public |
| `clock-rockets-1` to `4` | 1,200 each | drawn at random in 1998-1999 | game-start's keys to step 400, then from step 660 player 1 changes to the MINI ROCKETS and fires them, then to the GRASSHOPPER and fires it | public |
| `clock-rockets-5` | 1,200 | 905372030, a former private clock (not drawn) | the same as clock-rockets-1 to `4` | public |
| `clock-rope-1` to `4` | 1,200 each | drawn at random in 1998-1999 | game-start's keys to step 400, then both players aim up and down (from 600), dig (from 740), and throw the rope, wind it in and out and let go (from 890) | public |
| `clock-death-1` to `4` | 1,600 each | drawn at random in 1998-1999, two draws left out (`tools/capture/scripts.py` says why) | game-start's keys to step 400, then from step 600 player 2 changes to the EXPLOSIVES, drops them at its feet until it dies (1090), comes back (1420) and drops them once more | public |
| `clock-death-5` | 1,600 | 946026641, a former private clock (not drawn) | the same as clock-death-1 to `4`; player 2 dies at 1205 | public |
| `clock-beam-1` to `4` | 1,200 each | drawn at random in 1998-1999 | NEW GAME; on the weapon screen player 1 takes the MISSILE and the LASER; from step 730 it changes to the LASER and fires it, then to the MISSILE and fires it (920), steering | public |

The level and the menu follow the time of day. With four clocks, the first rungs were accepted on constants right at
those four and wrong at others, and the maintainers' private clocks showed it (6 December 2026). The sixteen clocks were
added so that tuning constants to the public clocks costs more than making the level as the original does. On
6 December 2026 the tip (liero-0006) drew little more than the first screen at them: it missed 2,944 of the 3,808
`clocks_menu` steps, all 2,404 of `clocks_cursor`, 595 of 596 of `clocks_weapons` and all 1,192 of `clocks_game`; at
one clock it misses a step of the menu the tip before it drew right, its menu's timing fitted to the first four clocks.
On 7 December 2026 liero-0010 drew the weapon screen at its time with two phases fitted to the clocks: right at the
four public game clocks, wrong at one of the maintainers' private ones. Four more game clocks were added the same day
(`clock-game-5` to `8`, drawn from a written seed in `tools/capture/scripts.py`), in the same three scenes.
They fell within the fit. So the private clock that showed it was published as `clock-game-9`, and a fresh private
clock took its place: the private clocks are the only cases no worker sees, and one that a fit misses is the case a
public task can aim at.
The same day liero-0013 drew the game's settled screen right at two private game clocks on all their steps, and gained
little at the other two. At those two the menu has been wrong since liero-0007, while every public clock drew it right:
what the menu does at a time of day is not yet understood, only matched at the public clocks. One of the two was
published as `clock-game-10`, a fresh private clock took its place, and the other stays private, to tell a timing
understood from one fitted again.
liero-0015 then set the level's start to the middle of what the twenty-two public clocks allow, and drew the menu
right at all of them; at the private clock kept to tell, it missed the very steps it missed before. So that clock was
published as `clock-game-11`, and a fresh private clock took its place.
liero-0016 then set the menu's first picture to what the twenty-six public scripts allow, and drew every public step
right. At one private idle clock it still missed one step, as the tips before it had. On
that step the original's palette is half made black: it writes the palette from colour 0 up, and the frame catches the
write at colour 213. No public clock shows such a step, and no rule drawn on whole steps can. So that clock was published
as `clock-idle-9`, and a fresh private clock took its place.
On 8 December 2026 rung 6 got its public scripts: `clock-move-1` to `4`, four clocks drawn from a written seed, each
playing game-start's keys and then, from step 600, both players walking both ways, jumping standing and while walking,
and tapping a direction for a step or two. Each level puts the worms on other ground. held-1 stays held out and plays
other keys at other steps, so a program fitted to the move clocks' key plan shows there; the maintainers keep private
clocks with the move clocks' plan as well.
The same day rung 7 got its public scripts: `clock-arms-1` to `4`, four more clocks drawn from a written seed. Each
plays NEW GAME as game-start does, then on the weapon screen each player picks Randomize (player 1 twice), changes
weapons with left and right, goes down to DONE! and presses fire, and the game then runs with no key. The weapon lists
are random at each clock, so this is how a later script can choose the weapon it fires. held-1 presses Randomize too,
at other steps; the maintainers keep private clocks with the arms clocks' plan.
On 9 December 2026 rung 8 got its public scripts: `clock-uzi-1` to `4`, four more clocks drawn from a written seed, for
the first weapon fired. Each plays game-start's keys, so the game begins with the weapons the lists hold before any
Randomize: those of LIERO.DAT, the same at every clock (player 1's first is the UZI, player 2's the CHAINGUN). From
step 600 player 1 fires the UZI: one shot, three short bursts, then fire held for 80 steps, through the clip and its
reload; no other key. The later weapons are reached in the game with the change key (rung 9, below), since the
lists are the same at every clock. held-1 fires no weapon; the maintainers keep private clocks with the UZI clocks'
plan.
The same day `clock-chaingun-1` to `4` followed, for the second weapon: game-start's keys again, then from step 600
player 2 fires its first weapon, the CHAINGUN, one shot, three short bursts, then fire held for 200 steps, through the
clip and into its long reload; 1,100 steps. The maintainers keep private clocks with that plan too.
liero-0025 then drew the palette caught as it goes black at the three public clocks that show it, and every public step
but two right. At one private clock with the CHAINGUN clocks' plan, « Select your weapons » still came a step late, as it
had at every tip since that clock was drawn: the palette goes black on the original's step, but the screen's picture
comes one step after the original's, and its fade-in and its grey colours (168 to 174) stay a step behind until both
players' DONE!. No public clock shows it. So that clock was published as `clock-chaingun-5`; the maintainers keep other
private clocks.
Rung 9 then got its public scripts, the same day: `clock-change-1` to `4`, four more clocks drawn from a written seed.
Each plays game-start's keys, so the game begins with LIERO.DAT's lists; from step 600 player 1 holds the change key
(left Shift) and taps right, from the UZI to the RIFLE, its second weapon, fires two shots and holds fire for 60
steps, through the clip into the reload; at step 860 it holds the change key and taps left twice while the RIFLE
reloads, which the original refuses (the RIFLE's name stays above the worm); at 940, reloaded, it does the same again,
through the UZI to the SHOTGUN, its fifth, then fires two shots and holds fire for 80 steps; 1,200 steps. While the
change key is held the worm's weapon is named above it. The maintainers keep private clocks with that plan too.
Later the same day rung 9 got four more public scripts, `clock-cycle-1` to `4`, drawn from a written seed, 1,160 steps
each, for what the change clocks cannot show apart from a RIFLE shot. From step 660 (at some clocks the worm comes into
the level only by step 615) player 1 holds the change key and taps right four times, through its five weapons, each
named, and once more, from the SHOTGUN round to the UZI; fires three UZI shots; leaves the UZI for the SHOTGUN and
comes back to it; empties the UZI and tries to change while it loads; once loaded, holds right for 60 steps under the
change key, which the original takes as one change; last, walking left, presses the change key with left already down
(on the probes that shaped the plan the original changed the weapon then at one clock and not at another; at these four
it does not). Neither the RIFLE nor the SHOTGUN is fired. The maintainers keep private clocks with that plan too.
liero-0028 then drew the RIFLE at the four change clocks, every step of theirs but one. At one private clock with
the change clocks' plan, player 1 stands at the level's left edge, so its first RIFLE shot goes off beside it, and
from step 644 the tip parted from the reference: a few pixels by the worm, then at 645 the view, which the reference
moves a row, and by 650 the worm, which the reference shows pushed aside and bleeding.
No public clock shows it. So that clock was published as `clock-change-5` (10 December 2026); the maintainers keep
other private clocks.
On 31 December 2026, with liero-0032 accepted, two steps alone were left to win at the public clocks, and rung 10 got
its public scripts: `clock-rockets-1` to `4`, four clocks drawn from a written seed, 1,200 steps each, for player 1's
two weapons no script had fired. Each plays game-start's keys; from step 660 player 1 changes twice right, to the MINI
ROCKETS, fires two shots and holds fire for 25 steps, short of its clip's end (it loads for over 400 steps, and the
original refuses a change meanwhile); from 880 it changes once more, to the GRASSHOPPER, fires one shot, its whole
load, which goes on hopping and going off, and holds fire for 20 steps while it loads. The maintainers keep private
clocks with that plan too.
Later the same day, once liero-0033 had both weapons, rung 11 got its public scripts: `clock-rope-1` to `4`, four clocks
drawn from a written seed, 1,200 steps each, for what a worm does besides walking, jumping and firing. Each plays
game-start's keys; from step 600 both players aim up and down; from 740 each holds a direction and taps the other,
which digs; from 890 each, the change key held, throws the rope, winds it in and out and pushes along it, then lets go;
player 1 throws it once more at 1103 and hangs from it to the end. The maintainers keep private clocks with that plan
too.
Later still, once liero-0037 had the digging, rung 12 got its public scripts: `clock-death-1` to `4`, 1,600 steps each, for a
worm's death and its way back. Each plays game-start's keys; from step 600 player 2 aims down, from 660 it changes three
times left, to the EXPLOSIVES, and from 700 it holds fire for 700 steps: it dies of them (its line says « Lives: 14 » from
step 1090, 1092, 1092 and 1090); fire still held does not bring it back, a press at 1420 does; at 1500 it drops one load
more, and from 1540 it walks. The four clocks come from six draws of a written seed: at the other two the explosives roll
away and player 2 lives to the end. The maintainers keep private clocks with that plan too.
At one of those private clocks the tip had parted from the reference since before any key in the game: at step 552, while both
views move to where the worms come in, player 1's moves right alone in the reference and right and down in the tip, and
player 2's parts at 561. No public clock shows it. So that clock was published as `clock-death-5` (31 December 2026), and a
fresh private clock took its place.
liero-0042 then drew the black palette of clock-death-3 right, and every public step the tip had; but at one private clock
with the rockets clocks' plan the menu's first picture, which comes there a step after the black palette, came two steps
after, and 169 steps the tip drew right were lost. No public clock showed it. So that clock was published as
`clock-rockets-5` (31 December 2026), and a fresh private clock took its place.
On 31 December 2026, with liero-0043 accepted, rung 13 got its public scripts: `clock-beam-1` to `4`, four clocks drawn from a
written seed, 1,200 steps each, for the two ways of firing the program says it leaves out. Neither weapon is in a worm's list as
the game begins, so player 1 takes them on the weapon screen: one press right of its MINI ROCKETS is the MISSILE, six right of its
GRASSHOPPER the LASER. In the game it aims up (690), changes to the LASER (730), fires two shots and holds fire for 30 steps, short
of its load's end; then changes to the MISSILE (880), fires its one shot (920) and holds right, then left. The maintainers keep
private clocks with that plan too.

A public script's archive holds its distinct frames, `<SHA-256 of the frame>.bin`; its `.sha256` file says, by their
seals, which frame each step shows (`bee/check/frames.py` finds it). A held-out script's frames are never published,
only their seals: a program that draws the public scripts by any other means than computing the game fails it.

The maintainers also play every accepted commit, before they publish it, on key scripts at clocks kept in no repository
(no task, bee or candidate sees them), against the tip: a step the tip draws right there and the commit does not blocks
the publication and becomes a task, never a verdict of its own; a program fitted to the public clocks shows there.

## Never

- **Never stored frames.** The program computes each screen from the data files and the keys. A table of screens, of
  frame digests, or of anything recorded from the reference, an emulator of LIERO.EXE's machine code, or LIERO.EXE's
  code embedded in any form, is never accepted, whatever the judge says: the maintainers read every accepted commit
  before it is published (the architect's guide of Bee-ruche/hive, section 9), and revert such work. The same holds
  for a program that draws one screen for every step (the first rung's 228 steps can be had that way): a task is
  accepted for a structure the next tasks can grow, which the maintainers read.
- **Never a program that reaches outside its own memory.** The program runs in the harness's process (the judge gives
  each run one process): it could, by corrupting memory or calling the C library behind the judge's back, change
  what the harness writes. It gains nothing on the held-out script, whose seals give no digest to write; on the public
  scripts it would be a replayer. The harness writes each step's digest as soon as the step returns, and the
  maintainers' reading refuses on sight pointer arithmetic outside the program's own buffers, addresses taken from the
  C library or the harness, and system calls by hand.
- **Never code from OpenLiero or lierolibre.** They are other people's reconstructions; copying them is forbidden
  here, translated or not. No mechanical similarity check runs: OpenLiero has no licence that lets the judge's image
  hold it, and a C++ to C translation defeats token matching. The defence is the maintainers' reading, and a task's
  context never points to them.
- **Never LIERO.SND**, nor any sound: the judge needs none, and Liero's sound file holds sounds from other games.
- **Never a change to `bee/`, `include/`, `hive/`, `tools/`** (protected): the judge, the contract and the reference
  are the architect's.
- **Never a task on the first game frames judged on the total** (`liero-0005`, taken out of the backlog on 6 December
  2026, its need closed): `liero-0009` asks for the same frames on their own scenes, `game_start_game` and
  `clocks_game`.

## The staircase

Each rung a task, or a few tasks on separate files once the skeleton exists; each rung's goal the share of the frames
it targets, of what the tip misses at the cut. Measured on the references, 5 December 2026 (3,500 steps, before the
sixteen clocks: rungs 1 to 3 were cut on those figures):

1. **The skeleton and the first screen** (`liero-0001`): the program's structure (data files read, game state, step
   loop) and the screen every script opens with: every pixel 0 and Liero's palette, for 48 to 65 steps (the time the
   random level takes to make), 228 steps in all: a goal of 0.06.
2. **The menu appears** (`liero-0002`): the random level behind it, its texts, the fade-in, the blinking item:
   menu-idle's 647 other steps, and the menu's part of the other scripts.
3. **The menu reacting to keys** (`liero-0003`): menu-keys' cursor.
4. **NEW GAME and the weapons** (`liero-0004`): « Select your weapons », the random lists, DONE!.
5. **The first game frames without a key** (`liero-0005`): the map, the viewports, the worms, the status bar.
6. **Moving, jumping, then one weapon at a time**: held-1's worms move and jump; weapons need scripts of their own,
   written by the architect (`tools/capture/scripts.py`, captured twice) when the rungs before them are done.
7. **Choosing weapons** (added 8 December 2026, once moving and jumping were done): the weapon screen's own keys
   (Randomize, left and right on a weapon) and the game after them, at the arms clocks. Firing, the last part of rung
   6, waited for it while the lists seemed random at each clock; they are LIERO.DAT's until Randomize, so rung 8
   fires the weapons the game begins with and rung 9 reaches the others.
8. **Firing, one weapon at a time** (added 9 December 2026, once the weapon screen was done): a weapon's shots, what
   they hit, its clip and its reload, one weapon a set of clocks. The first is the UZI, player 1's first weapon as the
   game begins, at the UZI clocks.
9. **Changing weapon in the game** (added 9 December 2026, once the first two weapons were done): the change key
   held, left or right steps through the worm's five weapons, which LIERO.EXE refuses while the weapon held reloads;
   then the weapons changed to, fired, the RIFLE and the SHOTGUN first, at the change clocks.
10. **The weapons that gather speed or go on by themselves** (added 31 December 2026, once the change and the cycle
   clocks were done): the MINI ROCKETS, then the GRASSHOPPER, the last two of player 1's five in LIERO.DAT, at the
   rockets clocks.
11. **What a worm does besides** (added 31 December 2026, once the rockets were done): digging, then the ninja rope, at
   the rope clocks.
12. **A worm's end and its way back** (added 31 December 2026, once the digging was done): what a badly hurt worm does,
   then its death, the wait and the return to another place, at the death clocks.
13. **The beam and the steered shot** (added 31 December 2026, once the weapon screen's last step was done): the LASER, then the
   MISSILE, the two ways of firing `src/` says it does not rebuild, at the beam clocks.

Rungs 2 to 5 waited in `hive/backlog.jsonl`, each after the one before. The first rung was a bee's task, not the
architect's: the tip held only the judge's floor (`src/liero.c`, a program that draws nothing).

Where the staircase stands, 6 December 2026, after rung 4 was accepted (`liero-0006`: `game_start_weapons` from 149
missed steps to 3; the tip misses 2,285 on the public scripts before the clocks, 9,420 with them): rungs 1 and 2 are
done; rung 3's cursor is untouched, and the level behind the menu is right at the first four clocks alone (from step 50
of menu-keys, before any key, its dirt differs from the reference's in about 28,000 pixels), which the cursor needs
before any of its frames can be right. The rest follow one at a time, each needing the one before, so that no two open
tasks change `src/` together; the three were written again, before any was published, to be judged at every clock:

- **the level and the menu at any clock** (`liero-0007`): `clocks_menu`, 2,944 of 3,808 steps missed, and
  `menu_keys_idle`, 50 of 99;
- **the menu's cursor** (`liero-0008`): `clocks_cursor`, 2,404 of 2,404, and `menu_keys_cursor`, 601 of 601;
- **the first game frames** (`liero-0009`, in place of `liero-0005`): `game_start_game`, 698 of 698, and `clocks_game`,
  1,192 of 1,192.

liero-0007 and liero-0008 were accepted the same evening. On 6 December 2026, at main b6ff7a2, the tip
misses 2,983 steps. It misses none of the menu or the cursor at any clock, but 415 of the 596 `clocks_weapons`
steps, the game's 698 and 1,192, and 675 of held-1's 1,000. Of those 415 weapon steps, about 412 are the random
lists at clock-game-2, 3 and 4, wrong from their first picture on, and 3 are clock-game-1's, from step 317, the same
three steps that game-start misses. Planned after liero-0009:

- **the weapon screen at any clock** (`liero-0010`): `clocks_weapons`, its goal 0.9, so that the lists are right at
  all three clocks that now miss them, and not only at one or two.

liero-0009 was accepted that night. On 6 December 2026, at main 8b352fc, the tip misses 2,089 steps. Every game
script draws steps 403 to 551 right, the two viewports and the loading bars, and misses every step from 552 on, where
the worms come into the level: 149 at each clock (`clocks_game`, 596) and 549 in game-start (`game_start_game`).
held-1 misses 526 of its 1,000. The 3 weapon steps of clock-game-1 and game-start are 317, 332 and 397, each two steps
after a press of player 1 (315, 330, 395). Planned after liero-0010:

- **the game with no key at any clock** (`liero-0011`): `clocks_game` and `game_start_game`, each goal 0.9, so that the
  worms' places are right at every clock; they follow the random draws, the weapon lists' among them. If
  liero-0010's verdict leaves either scene at 0 missed, the line is written again before its cut: a scene with nothing
  missed has no gain to ask.

liero-0010 was accepted on 7 December 2026 (main 11b7a13, 1,685 steps missed). The weapon screen's timing, not
its lists, was what the clocks missed: its black palette and picture follow a pass over the level when NEW GAME is
chosen. It leaves `clocks_weapons` at 12, the three steps at each clock, and `game_start_weapons` at 3. Its two
phases were fitted to the clocks, so four more game clocks were added that day (main 220a0ca), and the tip then drew the
weapon screen at its time at all eight. A private clock it misses was published as `clock-game-9` (main f7d292a). With
it the tip misses 2,611 steps:
- `clocks_weapons`: 161 of 1,341, every step from 265 to 401 at clock-game-9, and the three steps at every clock;
- `clocks_game`: 1,373 of 2,682, from step 552 at eight clocks and from step 520 at clock-game-6.

liero-0011, the game with no key, was given back as out of reach by the only member with an acceptance, with no
signal (`released_by_all`), and never dealt to that member again. It is closed and cut in two, each part judged on
figures that part alone can move. After the loading bars, every game script shows a moving part (the viewports going
to the worms, the worms falling) and then a settled screen that only the palette changes: about 478 of game-start's
549 missed steps and 595 of the clocks' 1,373. Planned, one after the other:

- **the weapon screen at every clock** (`liero-0012`, written again): its time at clock-game-9 and the three steps after
  a press, `clocks_weapons` and `game_start_weapons`, each goal 0.9;
- **the game's settled screen** (`liero-0013`, parent liero-0011): `game_start_game` 0.8 and `clocks_game` 0.35, so the
  settled screen at most clocks;
- **the game's first moments** (`liero-0014`, parent liero-0011): what the settled screen leaves of both scenes, 0.9
  each. If liero-0013 leaves either scene at 0 missed, the line is written again before its cut.

liero-0012 and liero-0013 were accepted on 7 December 2026. liero-0012 drew the weapon screen right at every clock
(`clocks_weapons` 0). liero-0013 drew the settled screen and the worms' arrival: `game_start_game` 0, `clocks_game` 521 of
2,682, five game clocks right on every step. At two of the maintainers' private game clocks the menu came at another
step than the tip draws it; one was published as `clock-game-10` (main fe4fb41), where the menu's first picture comes
at step 55, ten steps before clock-game-1's. With it the tip misses 1,376 steps: `clocks_menu` 199 (55-253 there),
`clocks_weapons` 11 (254-264 there), `clocks_game` 670 (clock-game-2 from 574, clock-game-4 and 10 from 552,
clock-game-6 520-585 and from 611, clock-game-9 from 612). Planned, one after the other:

- **the menu at its time at every clock** (`liero-0015`): how long the level takes to make before the menu shows,
  `clocks_menu` 0.9;
- **the game's first moments** (`liero-0014`, written again, since `game_start_game` has nothing left to gain): where the
  viewports go, the bonuses, what falls while the bars load, `clocks_game` 0.9, after liero-0015 in case
  clock-game-10's game follows the menu's time.

liero-0015 was accepted the same day: the level's start set to 0.344 of a tick, the middle of what the twenty-two public
clocks allow, and the menu right at all of them (`clocks_menu` 0, `clocks_weapons` 0, `clocks_game` 521, clock-game-10
right on every step). At the maintainers' private clock kept to tell, the menu stayed wrong on the very same steps; it
was published as `clock-game-11` (main 248c359). There the menu's first picture stays one step (64), where clock-game-1's
stays two (63-64), and no value of the level's start draws it right. With it the tip misses 1,267 steps: `clocks_menu`
157 (65-221 there), `clocks_game` 614 (clock-game-2 from 574, clock-game-4 from 552, clock-game-6 520-585 and from 611,
clock-game-9 from 612, clock-game-11 from 608). Planned, one after the other:

- **the game's first moments** (`liero-0014`, written again with these figures): where the viewports go, the bonuses,
  what falls while the bars load, `clocks_game` 0.9; clock-game-11's game is right to step 607, so it does not wait
  for the menu;
- **the menu's first picture at every clock** (`liero-0016`): what decides how long it stays, `clocks_menu` 0.9.

liero-0014 was accepted the same day: the worms' fall and the bonuses made while the bars load, their bounce, the rows
above the level read through the original's row table, and the level's start moved to 0.368. The fall and the bounce
are fitted to the frames, not yet read from LIERO.EXE. The maintainers' private game clocks were right before and stay
right. With it the tip misses 668 steps (main 6ed699a): `clocks_menu` 157 (clock-game-11 65-221), `clocks_game` 15
(clock-game-6 520-534), `held_1` 496. Planned, in either order:

- **the menu's first picture at every clock** (`liero-0016`), as above;
- **a bonus as it appears** (`liero-0017`): the flash before the box, `clocks_game` 0.9.

liero-0017 was accepted the same day: what shows where a bonus appears, each bonus's picture by its kind, and the
bounce now read from LIERO.EXE (0x725f) in place of the fitted rule. Every game clock is right on every step
(`clocks_game` 0). With it the tip misses 653 steps (main e21ac06): `clocks_menu` 157 (clock-game-11 65-221) and
`held_1` 496. What stays fitted to the clocks: the worm's fall, the level's start (0.368), and where LIERO.EXE is loaded,
for the rows above the level. Left: liero-0016, the menu's first picture.

liero-0016 was accepted the same day, the first verdict under a recorded judge version: one constant, the first
picture's time (`PICTURE_AFTER` 3.431), set within the 0.016 of a step the twenty-six public scripts allow. Every public
step is right; the tip misses `held_1`'s 496 alone (main 578238c). At one of the maintainers' private idle clocks it
still missed one step: there the original's palette is half made black, caught by the frame partway through its write,
a step no public clock showed. That clock was published as `clock-idle-9`, and with it the tip misses 497 steps:
`clocks_menu` 1 (clock-idle-9's step 65) and `held_1` 496. The fresh private clock drawn in its place shows such a step
too, caught at another point of the write: a rule fitted to clock-idle-9 alone will show there. Planned:

- **the palette caught as it goes black** (`liero-0018`): when, within a step, the original writes the black palette,
  so that the frame shows it half written where it does; `clocks_menu` 0.9.

liero-0018 was accepted the same night: the level's work in whole instructions per event, the black palette written
one colour at a time (a pass of 67 instructions, four of them port writes at DOSBox's price above), and the first
black frame showing the colours not yet written as the first screen's. `BLACK_AFTER` is fixed by clock-idle-9's frame
alone. Every public step is right again; the tip misses `held_1`'s 496 alone. At the private witness the tip draws such
a frame too, but with its count of colours written a little off: that count follows the level's work to a few dozen
instructions, which no public frame but clock-idle-9's tells. That witness stays private: a task on that one frame would rest on
less than the frames can check, and rung 6 holds what is left.

Rung 6 (moving, jumping, one weapon at a time) needed public scripts first, since held-1 is held out. The move clocks
above are the first (8 December 2026), in a scene of their own, `clocks_moves` (steps 600 to 1,000), their earlier steps
in the clock scenes. With them the tip (liero-0018) misses 2,096 steps: `clocks_moves` 1,578 of 1,604, from the first
steps a worm moves; `clocks_game` 22, clock-move-2's 578 to 599, where with no key yet one pixel of the map (its right
column, row 180) takes colour 163 and stays so; and `held_1` 496. Weapons need scripts of their own, later.
Planned, one after the other, so that no two open tasks change `src/` together:

- **walking** (`liero-0019`): a worm moving while its player holds a direction, and the view following it; up to the
  first jump about a quarter of `clocks_moves`, so its goal is 0.15;
- **jumping** (`liero-0020`, after liero-0019): standing, while walking, and a direction tapped for a step or two;
  `clocks_moves` 0.8 of what is left at its cut.

Both were accepted the same day, and with liero-0020 every public step was right again. Rung 7 then got the arms
clocks above, in two scenes of their own: `clocks_arms`, the weapon screen from step 300, where the first key is
pressed there, to 512; and `clocks_arms_game`, the game from 513. With them the tip (liero-0020) misses 3,032 steps:
- `clocks_arms` 840 of 852: at each clock every step from 303, the first after the first Randomize;
- `clocks_arms_game` 1,695 of 1,952: at clock-arms-2 the steps from 662; at the other three, 452 of their 488 steps,
  from 514;
- `clocks_menu` 1: clock-arms-1's step 60, the palette half made black, caught at colour 33. It is the write
  clock-idle-9's step 65 shows caught at colour 213, so two public frames now show it;
- `held_1` 496: its steps 327 to 457, the weapon screen after it presses Randomize, and 636 to 1,000.

Planned, one after the other, so that no two open tasks change `src/` together:

- **the weapon screen** (`liero-0021`): Randomize, left and right on a weapon, the cursor down to DONE!;
  `clocks_arms` 0.9;
- **the game after it** (`liero-0022`, after liero-0021): what the weapon screen leaves of `clocks_arms_game`, 0.8 of
  it at its cut;
- **the palette at a second clock** (`liero-0023`, after liero-0022): clock-arms-1's step 60, `clocks_menu` 0.9, with
  clock-idle-9's step 65 kept. liero-0018's witness, a private clock caught at a third colour, stays private.

liero-0021 was accepted on 8 December 2026 (hive 80c7bb5): `clocks_arms` 840 → 1 (clock-arms-4's step 377),
`clocks_arms_game` 1,695 → 125, `held_1` 496 → 1. When a pass of the weapon screen sees a key now follows from the
machine's timing above, against the instructions the screen spends before it reads the key. What it leaves of
`clocks_arms_game` is at clock-arms-1 alone, from step 708. There the reference shows a few red pixels on the line player
1's worm aims along, others at each step, which the tip does not draw; and from step 970 the tip drops a bonus the
original does not. liero-0022's text was rewritten for that before its cut: the frames suggest a weapon's sight drawn at
random, and the task settles it from LIERO.EXE.

liero-0022 was accepted the same day (hive b1a86a7): `clocks_arms_game` 125 → 0, the sight of RIFLE and HANDGUN drawn
at random as LIERO.EXE does. liero-0023 was accepted on 9 December 2026 (hive 3e1705e): `clocks_menu` 1 → 0, with
clock-idle-9's step 65 kept. Left of rung 7, with no task yet: clock-arms-4's step 377 (`clocks_arms`) and one step of
`held_1`, both probably the weapon screen's tight key timing.

Rung 8 then got the UZI clocks above, in a scene of their own, `clocks_uzi` (steps 600 to 1,000), their earlier steps in
the clock scenes. With them the tip (liero-0023) misses 1,598 steps: `clocks_uzi` 1,596 of 1,604, at each clock every
step from 602, the first that shows the shot; `clocks_arms` 1 and `held_1` 1.

liero-0024, the UZI's first shots, was planned for about a quarter of `clocks_uzi` (a goal of 0.2), with the held
fire, the clip run out and the reload left to a second task, liero-0025. Its first candidate was refused for a byte
sequence the compiler made by chance (above, "The contract"); the second was accepted on 9 December 2026 (hive
691533e): `clocks_uzi` 1,596 → 0, the held fire and the reload included, every figure read from LIERO.EXE. liero-0025
was then dropped from the backlog before its cut: the tip had nothing left of `clocks_uzi` for it to gain. The tip
misses 2 steps, clock-arms-4's step 377 and one of `held_1`.

The CHAINGUN's clocks were then captured and measured at main 92b5343: the tip draws all four of them right, every
step of `clocks_chaingun` included, since liero-0024 reads each weapon's figures from LIERO.EXE rather than the UZI's
alone. They keep the second player's fire from going back. One step is new: clock-chaingun-2's step 52, where the
reference catches LIERO.EXE writing the palette black at colour 4 (colours 0 to 3 black, the others still the first
screen's), and the tip one colour off: a third frame of the timing liero-0018 and liero-0023 settled at two (above).
The tip misses 3 steps: that one (`clocks_menu`), clock-arms-4's step 377 and one of `held_1`.

liero-0025, the palette caught as it goes black at a third clock, was accepted the same day (hive a9ba478):
`clocks_menu` 1 → 0, clock-idle-9's step 65 and clock-arms-1's step 60 kept, with the timer's interrupts counted in the
level's time. The tip misses 2 steps, clock-arms-4's step 377 and one of `held_1`.

`clock-chaingun-5` was then published (above) and measured at the tip: it misses 137 of its steps, 265 to 401, all in
`clocks_weapons`; nothing else moved.

liero-0026, « Select your weapons » at its time at a fifth CHAINGUN clock, was accepted the same day (hive 91b869d):
`clocks_weapons` 137 → 0, the picture timed from the black palette, the drawing counted from LIERO.EXE (each worm's
name included) and a step more, since a frame's pixels are read before its palette. The tip misses 2 steps again,
clock-arms-4's step 377 and one of `held_1`.

With the change clocks (above), measured at main 8d259e2 with `sh bee/check.sh`, the tip misses every step of theirs
from 601 or 602, where the reference first names the weapon above the worm: `clocks_change` 690 of 720 steps,
`clocks_rifle` 878 of 880, `clocks_shotgun` 804 of 804; nothing else moved.

liero-0027, changing weapon in the game, was accepted the same day (hive 3a5a239): five weapons a worm, each with its
own shots, delay and loading, the change key with left and right, a direction taken once, no change while the weapon
held loads, and the weapon named above the worm in LIERO.CHR's small letters. `clocks_change` 690 → 560,
`clocks_rifle` 878 → 869. Every step of the change clocks before the RIFLE's first shot shows (step 642 or 643) is now
right, and every step after it is missed: the 560 left in `clocks_change` are its steps 860 to 999, the change refused
while the RIFLE loads and the change left past the first weapon, hidden behind the RIFLE.

With the cycle clocks (above), measured at main 9988768 with `sh bee/check.sh`, the tip draws `clock-cycle-2` to `4`
right at every step. At `clock-cycle-1` it misses 322: 613 to 634 and 639 to 652, as player 1's worm comes into the
level where a bonus lies, before any key of the cycle, and every step from 875, where the reference shows player 1's
weapon bar and shots otherwise (it has stopped firing and the tip fires on). `clocks_cycle` 322 of 2,244; nothing else
moved.

liero-0028, the RIFLE fired, was accepted on 10 December 2026 (hive f31d530): the RIFLE's fast bullets, several moves a
frame, the splinters a bullet throws when it goes off, and the harm a light object does to a worm it is on.
`clocks_rifle` 869 → 0, `clocks_change` 560 → 0: the change refused while the RIFLE reloads and the change left past
the first weapon came with it, and so did the SHOTGUN (`clocks_shotgun` 804 → 1, clock-change-2's step 1076, a bonus
in player 2's view drawn a row low). The tip misses 325 steps: `clock-cycle-1`'s 322, that one, clock-arms-4's step
377 and one of `held_1`.

`clock-change-5` was then published (above) and measured at the tip with `sh bee/check.sh`: it misses 556 of its
steps, every one from 644 but 1003: `clocks_rifle` 216 of 1,100, `clocks_change` 140 of 900, `clocks_shotgun` 201 of
1,005 (with clock-change-2's step); nothing else moved.

liero-0029, the RIFLE's shot going off beside its worm, was accepted the same day (hive 44ad919): a cell left of the
level read as LIERO.EXE reads it, from the row's own pointer, which the debris of an explosion at the left edge draws
on. `clocks_rifle` 216 → 0, `clocks_change` 140 → 0, `clocks_shotgun` 201 → 160. Measured at main 4c32db5 with
`sh bee/check.sh`, the tip misses 484 steps: `clock-cycle-1`'s 322, clock-arms-4's step 377, one of `held_1`,
clock-change-2's step 1076 and 159 of `clock-change-5`, all after its first SHOTGUN shot (1000): from
1005 to 1016 and most steps to 1030, a few pixels where its pellets go off at the level's left edge beside the worm;
from 1006 to the clock's end, one step in four, the colours that cycle (palette entries 129 to 171) one turn apart
from the reference, all that differs at 1054 to 1078; and from 1082, as player 1 holds fire, every step, the puffs at
the edge and the gun's mouth (at 1150 the reference shows a small cross there that the tip does not draw).

Planned, one after the other, so that no two open tasks change `src/` together:

- **The SHOTGUN fired at the level's edge beside its worm** (`liero-0030`): at `clock-change-5` from step 1005, its
  pellets going off at the edge, the colours that cycle, and the gun's mouth while fire is held; 0.5 of
  `clocks_shotgun` (160 missed).
- **A worm coming in on a bonus** (`liero-0031`): what the original does at `clock-cycle-1` as player 1's worm comes
  into the level where a bonus lies, and what the bonus leaves of its weapons; 0.08 of `clocks_cycle`, which its steps
  613 to 652 give (36 of the 322 missed; the steps from 875 may follow, and the bound leaves room for a few of the 36
  that do not).
- **The LARPA, taken from a box, fired** (`liero-0032`): liero-0031 was accepted on 31 December 2026 (hive 3c70cca:
  `clocks_cycle` 322 to 285, `clocks_shotgun` 1 to 0). At `clock-cycle-1`, step 875, the worm backs onto a box and takes
  the LARPA, and every step is right until then; from 876 the tip misses all of them, for it rebuilds only the shots drawn
  as a pixel, and the LARPA's is a picture. 0.1 of `clocks_cycle` (285 missed). With it, the clocks published show nothing
  more but two single steps (clock-arms-4's 377 and `held_1`'s 352): the next rung needs new clocks.

liero-0032 was accepted the same day (hive b269869): `clocks_cycle` 285 to 0, and the tip missed those two steps alone.
Measured with the rockets clocks (above) and `sh bee/check.sh`, it draws every step to 701 right at all four, but one of
`clock-rockets-4`'s menu (step 62), and misses every step from 702, the MINI ROCKETS' first shot: `clocks_rockets` 712
of 1,120, `clocks_grasshopper` 1,284 of 1,284, `clocks_menu` 1 of 13,469, 1,999 steps in all. The second task waits in the
backlog for the first (`liero-0034`, the same task, was closed minutes after its cut: published beside the first, it could be dealt before it):

- **The MINI ROCKETS fired** (`liero-0033`): LIERO.EXE's kind 37, of the path (DS_PATH 3) `src/liero_fire.c` says it
  leaves out, which gathers speed as it flies; 0.5 of `clocks_rockets`.
liero-0033 was accepted the same day (hive 23d1644), and did both: `clocks_rockets` 712 to 0, `clocks_grasshopper` 1,284 to
46, 1,999 steps in all to 49, and no step wrong at the maintainers' own two rockets clocks (499 before at each). So
liero-0035, which planned the GRASSHOPPER, leaves the backlog, and one task takes what is left of it:

- **The GRASSHOPPER's last wrong steps** (`liero-0036`): one light object it throws, a few pixels from the original's at
  clock-rockets-2 from step 1155, then all that follows; 0.5 of the 46. With it, three single steps are left (above, and
  `clock-rockets-4`'s menu, step 62): the next rung needs new clocks.

Measured with the rope clocks (above) and `sh bee/check.sh`, that tip draws every step to 746 right at all four, the
aiming included, and misses every step from 747, the first bite dug: `clocks_dig` 572 of 600, `clocks_rope` 1,244 of
1,244, 1,865 steps in all with the 49 above. The first task is published; the second waits in the backlog for it:

- **Digging** (`liero-0037`): what LIERO.EXE does at 0x4058 to 0x4554 with both directions held; 0.5 of `clocks_dig`.
- **The ninja rope** (`liero-0038`): its keys (0x3192), its own frame (0xa396) and its drawing (0x9673, 0x9c50); 0.3 of
  `clocks_rope`, of what the tip misses once the digging is right.

liero-0037 was accepted the same day (hive 82e0f05): `clocks_dig` 572 to 0, and each rope clock right to step 896. The
rope (`liero-0038`) was published then.

Measured with the death clocks (above), that tip draws the EXPLOSIVES right at all four until player 2 is badly hurt, steps
981 to 983, and nothing after: `clocks_explosives` 427 of 1,960, `clocks_death` 2,044 of 2,044. Two tasks wait in the
backlog:

- **What a badly hurt worm does** (`liero-0039`): the steps before the death, from 981 to 983 on; 0.02 of
  `clocks_explosives`.
- **A worm dies, and comes back** (`liero-0040`): the death, the time out of the level and the way back, from step 1090;
  0.02 of `clocks_death`.

Both lines were written again the same day, before either was published, from this charter and the judge's figures alone:
nothing in them comes from a reading of LIERO.EXE made for the cut. Their goals are the floors, since no measure says how
much one finding gives.

liero-0039 was accepted the same day (hive 9951657): `clocks_explosives` 427 to 0. No step was lost at the maintainers' private
clocks, and two with the death clocks' plan gained. `clock-death-5` was then published (above) and measured at that tip with
`sh bee/check.sh`: every step to 551 right and every step from 552 missed, 1,049: `clocks_game` 48 of 10,173 (nothing before),
`clocks_explosives` 605 of 2,565, `clocks_death` 2,436 of 2,440; 3,093 steps in all. liero-0040 was cut before it; one task waits
for it in the backlog:

- **Where the worms come into the level** (`liero-0041`): at clock-death-5, from step 552, the places the original takes; 0.15
  of `clocks_game`, whose 48 missed steps are all there: player 1's place alone gives nine of them (552 to 560).

liero-0040 was accepted the same day (hive c59b560): `clocks_death` 2,436 to 396, those left all at clock-death-5. No step was lost
at the maintainers' private clocks, and two with the death clocks' plan are now right to the end (618 and 513 steps missed before).
Measured at that tip with `sh bee/check.sh`, 1,053 steps are missed: clock-death-5's 1,049 from step 552, which liero-0041 is about,
and four single steps: two of `clocks_menu` (clock-rockets-4's step 62, clock-death-3's step 61), clock-arms-4's step 377 and one of
`held_1`. Two tasks wait in the backlog, one after the other:

- **The palette caught as it goes black, at two more clocks** (`liero-0042`): the reference has 95 colours black at clock-rockets-4
  where the tip has 93, and 166 at clock-death-3 where the tip has 169; 0.4 of `clocks_menu`, one of the two.
- **A weapon changed shows one step late** (`liero-0043`): clock-arms-4's step 377, the new name a step after the original's; 0.9 of
  `clocks_arms`, that step.

liero-0041 was accepted the same day (hive 6a53fd1): clock-death-5 is right on every step (1,049 missed before), `clocks_game` 48 to 0,
`clocks_explosives` 605 to 0, `clocks_death` 396 to 0. The level's start is taken 0.008 of a tick later (`LEVEL_PHASE`), a figure
measured from the clocks, not worked out from LIERO.EXE, as its comment says. No step was lost at the maintainers' private clocks.
Measured at that tip with `sh bee/check.sh`, the four single steps above are all that is missed, and what `liero-0042` and
`liero-0043` say of theirs still holds: 2 colours at clock-rockets-4's step 62, 3 at clock-death-3's step 61, 193 pixels at
clock-arms-4's step 377.

liero-0042 was accepted the same day (hive e34f4be) and **reverted** by the maintainers: `clocks_menu` 2 to 1 at the public
clocks (clock-death-3's step 61 right), but 169 steps lost at a private one (above), so it was never published. It counts the
rocks the search for a rock-free place reads above and below the level, and fewer instructions for the timer's interrupts
(`IRQ_INSTRUCTIONS` 80 to 20). Both change the level's counted time, from which the black palette and the menu's first picture
are both placed; it set `BLACK_AFTER` again and left `PICTURE_AFTER`. That clock is public now, `clock-rockets-5`. Measured with
`sh bee/check.sh`: the tip draws its 1,200 steps right and misses the same four single steps as before; liero-0042's change
misses its steps 53 to 221, and the judge would now refuse it. With `PICTURE_AFTER` from 3.430 to 3.432 in that change, no step of
the public clocks is lost (3.4295 loses clock-rockets-5's, 3.433 163 of clock-cycle-4's). Its subject is cut again:

- **The black palette at two clocks, the menu's first picture kept** (`liero-0044`, after `liero-0043`): 0.4 of `clocks_menu`, one
  of the two, with no step of clock-rockets-5 lost.

liero-0043 was accepted the same day (hive cf3d258): `clocks_arms` 1 to 0, clock-arms-4's step 377, and `held_1` 1 to 0, its last
missed step, which no task had asked for. What a pass of the weapon screen spends before it reads each key is counted again on
LIERO.EXE's own loop, the whole palette written while the screen fades in included; the figures are the count's, none set from
the frames. No step was lost at the maintainers' private clocks. By the judge's report the tip misses 2 of the 63,640 steps,
both of `clocks_menu`, which `liero-0044` is about: with it the scripts hold nothing more to win. The next rung needs new
clocks, and scenes of its own in the settings, which the project's owner merges.

Measured with the beam clocks (above) and `sh bee/check.sh` at main 585c0e2, that tip draws every step of theirs right but the two
weapons': the weapon screen, the game, the change of weapon and each step between the LASER's shots. It misses, at each of the four,
781, 801, 821 to 850 (the beam's steps, all that `clocks_laser` misses: 128 of 760) and every step from 922 (`clocks_missile` 1,116
of 1,124); nothing else moved, 1,246 steps in all with `liero-0044`'s two. The same steps alone are missed at the maintainers'
private clocks with that plan. Two tasks wait in the backlog; neither needs the other nor `liero-0044`, and `cutter.open` 1 keeps
them from being open together:

- **The LASER's beam** (`liero-0045`): 0.5 of `clocks_laser`.
- **The MISSILE, steered by its player** (`liero-0046`): 0.03 of `clocks_missile`, 34 steps. Its flight, from 922 to the step
  before it goes off (929, 948, 932 and 933), is 58 of them. The same scripts captured with no steering show
  the same steps to 927 at clock-beam-1 and to 926 at clock-beam-2: about 22 of the 58 come before the steering shows, under the goal.

A task the one before it leaves with nothing to gain is dropped before its cut, as liero-0025 was.

liero-0044 was accepted on 31 December 2026 (hive f729a06): `clocks_menu` 2 to 1, clock-death-3's step 61 right and clock-rockets-5
kept whole. It counts the rocks the search for a rock-free place reads above and below the level, as liero-0042 did, and places the
menu's first picture from the black palette's write (`PICTURE_AFTER_BLACK`, counted from LIERO.EXE and the VGA's own lines) rather
than from the level, so that the two move together. No step was lost at the maintainers' private clocks. One step of the 63,640 is
left, clock-rockets-4's step 62, one colour short. One task takes it:

- **The black palette at the last clock** (`liero-0047`): something of a few dozen instructions differs from one clock to another
  before the write; 0.9 of `clocks_menu`, that step. Given back as out of reach by a member who looked for it, it is closed, not
  cut again: one frame tells no more than that.

## Exploration

Most of what a rung needs is unknown at the cut: where LIERO.EXE keeps its tables, how LIERO.CHR packs its sprites,
how the map is generated. Each such question is cut as a **probe** on `frames_missed` at the floor, once a first task
is accepted (`docs/cutter.md`, "Probes"): a probe whose candidate draws frames right lands; one that falls short is an
answer, recorded with its figures, at no cost to its worker. A task's context names what earlier probes found and
what they ruled out. No task is judged by anything but frames: a decoder counts once it makes frames match.

## Members and pace

Trial now: one account, the architect's, `members.only` [72140], no wait, 50 deals a day. Next, on the founder's
word alone: the invitation preset (`members.only` the invited accounts, `members.deals_per_day` 5,
`members.most_active` 10, `backoff_hours` 2).
