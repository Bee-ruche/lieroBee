"""Compares the harness's digests (<results>/h/<script>), sealed (SHA-256 again), with the reference
(<reference>/<script>.sha256: one seal per step), and prints the judge's figures: frames_missed and, for each scene,
frames_missed_<scene> (the figures a task's goal names: hive/charter.md, "What counts as progress").
usage: compare.py <reference folder> <results folder>"""
import hashlib
import os
import sys

# The same table as bee/judge/project.py's SCENES (the judge check holds them equal): for each script, the step each of
# its scenes starts at; a scene ends where the next starts, the last at the script's end.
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

reference, results = sys.argv[1:3]
total, scenes, unscened = 0, {}, []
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
    starts = [s for s, _ in SCENES.get(name, ())] + [len(ref) + 1]
    for (start, scene), end in zip(SCENES.get(name, ()), starts[1:]):  # a scene's figure sums over its scripts
        counts = scenes.setdefault(scene, [0, 0])
        counts[0] += end - start - sum(right[start - 1:end - 1])
        counts[1] += end - start
    if name not in SCENES:
        unscened.append(f"  {name}: in no scene (bee/judge/project.py's SCENES): the judge refuses to run")
print(f"frames_missed: {total}")
print("\n".join([f"  frames_missed_{s}: {m} of {n} steps" for s, (m, n) in scenes.items()] + unscened))
names = {n[:-7] for n in os.listdir(reference) if n.endswith(".sha256")}
sys.exit(0 if names == set(SCENES) else "the scripts and the scenes do not match: the judge refuses to run")
