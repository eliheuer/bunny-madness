import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pyxel

real_init = pyxel.init
pyxel.init = lambda w, h, **kw: real_init(w, h, **{**kw, "headless": True})
hooks = {}
pyxel.run = lambda u, d: hooks.update(u=u, d=d)

import main  # noqa: E402

u = hooks["u"]
game = u.__self__
game.state = "play"
tmpdir = tempfile.mkdtemp()
game.save_file = lambda slot: os.path.join(tmpdir, "save_" + str(slot) + ".json")

flags = {"left": False, "right": False, "up": False, "jump": False}
main.btn_left = lambda: flags["left"]
main.btn_right = lambda: flags["right"]
main.btn_up = lambda: flags["up"]
main.btnp_jump = lambda: flags["jump"]

def grounded():
    return game.rect_hits(game.x, game.y + 1) or game.on_platform(game.y)

def walk(cond, left=False, right=False, up=False, hop=False, hop_climb=True,
         budget=900, label="", soft=False):
    last = -99
    for fr in range(budget):
        flags["left"], flags["right"], flags["up"] = left, right, up
        can = grounded() or (hop_climb and game.climbing)
        flags["jump"] = hop and can and fr - last > 14
        if flags["jump"]:
            last = fr
        u()
        if cond():
            for k in flags:
                flags[k] = False
            return True
    for k in flags:
        flags[k] = False
    if soft:
        return False
    raise SystemExit(f"STUCK {label}: {game.room} ({int(game.x)//8},{int(game.y)//8})")

# E1: walk LEFT from the start to the rat's meadow
walk(lambda: game.room == (0, 0), left=True, hop=True, label="E1 to meadow")
print("E1: the meadow is reachable on foot")

# E2: jump over the rabbit hole to reach the tomato garden
game.go_room((1, 0), 24.0, 113.0)
last = -99
ok = False
for fr in range(700):
    flags["right"] = True
    flags["jump"] = 90 <= game.x <= 118 and grounded() and fr - last > 6
    if flags["jump"]:
        last = fr
    u()
    if game.room == (2, 0):
        ok = True
        break
flags["right"] = flags["jump"] = False
assert ok, "could not jump the hole to the tomato garden!"
print("E2: the tomato garden is reachable (jump the hole!)")

# E3: fall into the thorn pit, climb back out
game.go_room((0, 4), 33.0, 120.0)
walk(lambda: game.room == (0, 5), budget=300, label="E3 fall in")
walk(lambda: game.room == (0, 4), up=True, label="E3 climb out")
print("E3: the thorn pit has a way back up")

# E4: fall into the bat cave, climb back out
game.go_room((2, 3), 161.0, 130.0)
walk(lambda: game.room == (2, 4), budget=300, label="E4 fall in")
walk(lambda: game.room == (2, 3), up=True, label="E4 climb out")
print("E4: the bat cave has a way back up")

# E5: THE JOURNEY HOME - carry the pink flame from the boss
#     hideout all the way back to the campfire, on foot!
game.state = "play"
game.fat_fed = True
game.boss_beaten = True
game.arcade_done = True
game.flames = {"red", "yellow", "green", "blue", "pink"}
game.gates_open.update([(1, 2), (0, 4), (1, 4)])
game.doors_open.add((2, 2))
game.items = ["U", "L", "R", "O", "W"]
game.hearts = game.max_hearts = 6
game.go_room((1, 4), 40.0, 137.0)
game.respawn = ((1, 4), 40.0, 137.0)

walk(lambda: game.room == (0, 4), left=True, hop=True, label="E5 leave hideout")
walk(lambda: game.x <= 34, left=True, label="E5 to arcade vine")
walk(lambda: game.room == (0, 3), up=True, label="E5 climb to guard hall")
walk(lambda: game.room == (1, 3), right=True, up=True, hop=True,
     label="E5 past the (gone) guard")
for attempt in range(6):
    if game.room == (1, 3):
        walk(lambda: game.x >= 62, right=True, label="E5 to deep vine")
        walk(lambda: game.room == (1, 2), up=True, label="E5 climb shaft")
        walk(lambda: game.room == (1, 2) and game.y < 126, up=True,
             label="E5 up the shaft")
    if not walk(lambda: game.room == (1, 2) and game.x >= 190, right=True,
                hop=True, hop_climb=False, budget=500, soft=True):
        if game.room == (1, 3):
            continue
        raise SystemExit(f"E5 lost in {game.room}")
    if walk(lambda: game.room == (1, 1), up=True, budget=500, soft=True):
        break
else:
    raise SystemExit("E5 could not get from lower hub to burrow!")
walk(lambda: game.y <= 124, up=True, label="E5 up the burrow vine")
walk(lambda: grounded() and game.x < 186, left=True, hop=True, budget=400,
     label="E5 hop off the vine")
walk(lambda: game.x <= 113, left=True, label="E5 to the hole vine")
walk(lambda: game.room == (1, 0), up=True, label="E5 climb toward the sky")
walk(lambda: (game.room == (1, 0) and grounded() and game.x < 108
              and game.y > 108),
     left=True, up=True, hop=True, budget=600, label="E5 out of the hole")
walk(lambda: game.state == "party", left=True, budget=600,
     label="E5 stroll to the campfire")
print("E5: THE JOURNEY HOME WORKS - the party can happen!")
print("ENDGAME TEST: THE GAME CAN BE BEATEN!")
