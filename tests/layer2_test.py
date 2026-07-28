"""THE SECRET SECOND GAME - can it be started, played and beaten?

  1. all the carrots -> party -> everybody runs down the hole
  2. hide and seek: every hiding bunny can be walked up to and found
  3. the MOON BUNNY boss: laser the rocks, UV the ghost, bonk the helmet
"""
import json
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

u, d = hooks["u"], hooks["d"]
game = u.__self__
tmpdir = tempfile.mkdtemp()
game.save_file = lambda slot: os.path.join(tmpdir, "save_" + str(slot) + ".json")

flags = {"left": False, "right": False, "up": False, "jump": False,
         "start": False}
main.btn_left = lambda: flags["left"]
main.btn_right = lambda: flags["right"]
main.btn_up = lambda: flags["up"]
main.btnp_jump = lambda: flags["jump"]
main.btnp_start = lambda: flags["start"]


def clear():
    for k in flags:
        flags[k] = False


def grounded():
    return game.rect_hits(game.x, game.y + 1) or game.on_platform(game.y)


def finished_the_game(all_carrots=True):
    """pretend we beat BUNNY MADNESS (with every carrot, if we want)"""
    game.state = "play"
    game.items = ["U", "L", "R", "O", "W"]
    game.sel = 0
    # we already picked up every carrot and every item on the way
    for pos, rows in main.ROOMS.items():
        for ty, row in enumerate(rows):
            for tx, c in enumerate(row):
                if c in main.ITEM_TILES or c in "C*":
                    game.taken.add((pos, tx, ty))
    game.flames = {"red", "yellow", "green", "blue", "pink"}
    game.fat_fed = True
    game.boss_beaten = True
    game.arcade_done = True
    game.max_hearts = game.hearts = 6
    game.carrots = main.TOTAL_CARROTS if all_carrots else main.TOTAL_CARROTS - 1
    game.doors_open.update([(0, 1), (2, 2)])
    game.mini_dead = set(main.MINIBOSSES)


# ---------- 1: no secret without every single carrot ----------
finished_the_game(all_carrots=False)
game.go_room((1, 0), 5 * 8.0, 14 * 8.0 + 1)
u()
assert game.state == "party", "the campfire should still throw a party!"
for _ in range(main.PARTY_DANCE + 300):
    u(); d()
assert not game.layer2, "no secret second game without ALL the carrots!"
flags["start"] = True
u()
clear()
assert game.state == "play", "SPACE should let you go hunt the last carrot"
print("L1: missing a carrot -> normal party, and you can keep playing")

# ---------- 2: all the carrots -> everybody runs down the hole ----------
finished_the_game()
game.fire_cool = 0
game.go_room((1, 0), 5 * 8.0, 14 * 8.0 + 1)
u()
assert game.state == "party", f"expected the party, got {game.state}"
# pressing R on the big night must NOT throw the game away!
real_btnp = pyxel.btnp
pyxel.btnp = lambda k: k == pyxel.KEY_R
for _ in range(5):
    u(); d()
pyxel.btnp = real_btnp
assert game.state == "party" and game.carrots == main.TOTAL_CARROTS, \
    "R must do nothing at the all-carrots party!"
for _ in range(main.PARTY_DANCE):
    u(); d()
assert not any(b["gone"] for b in game.party_bunnies), "too soon to leave!"
for _ in range(600):
    u(); d()
    if all(b["gone"] for b in game.party_bunnies):
        break
assert all(b["gone"] for b in game.party_bunnies), "nobody went down the hole!"
d()
flags["start"] = True
u()
clear()
assert game.layer2 and game.state == "play", "the second game did not start!"
assert game.room == (1, 0) and game.hearts == game.max_hearts
print(f"L2: the party ended with everybody hiding ({main.TOTAL_BUNNIES} of them)")

# ---------- 3: hide and seek - walk up to every single bunny ----------
# where to start walking from, and which way to go, for each hiding spot
TRIALS = {
    ((1, 1), 7, 17): (150.0, 137.0, "left"),
    ((0, 1), 3, 17): (140.0, 137.0, "left"),      # behind the metal door
    ((2, 1), 18, 12): (180.0, 97.0, "left"),      # out on the invisible bridge
    ((1, 2), 21, 5): (152.0, 41.0, "right"),      # up on the high root
    ((0, 2), 15, 15): (200.0, 137.0, "left"),     # on top of the rock
    ((2, 2), 28, 17): (160.0, 137.0, "right"),    # behind the vault door
    ((1, 3), 22, 16): (210.0, 137.0, "left"),     # the golden carrot cave
    ((2, 3), 14, 9): (140.0, 73.0, "left"),       # the bubble wand ledge
    ((0, 5), 27, 17): (170.0, 137.0, "right"),    # deep in the thorn pit
    ((2, 4), 21, 3): (161.0, 137.0, "up"),        # way up the bat cave vine
}
assert set(TRIALS) == set(main.HIDE_SPOTS), (
    "the hiding spots in rooms.py changed - update TRIALS!\n"
    f"  rooms.py: {sorted(main.HIDE_SPOTS)}\n  test:     {sorted(TRIALS)}")

for key in main.HIDE_SPOTS:
    room, tx, ty = key
    sx, sy, way = TRIALS[key]
    game.hearts = game.max_hearts
    game.go_room(room, sx, sy)
    game.vy = 0.0
    last_hop = -99
    stuck = False
    mark = game.x
    for frame in range(1200):
        flags["left"] = way == "left"
        flags["right"] = way == "right"
        flags["up"] = way == "up"
        # every 10 frames: did we get anywhere? if not, something is in the way
        if frame % 10 == 0:
            stuck = abs(game.x - mark) < 2.0
            mark = game.x
        # walk... and only hop when we have to (so we don't fly past anybody)
        flags["jump"] = (way != "up" and grounded() and stuck
                         and frame - last_hop > 16)
        if flags["jump"]:
            last_hop = frame
        u(); d()
        if key in game.found:
            break
    clear()
    assert key in game.found, (
        f"could not find the bunny at {room} ({tx},{ty}) - "
        f"gave up in {game.room} at ({int(game.x)//8},{int(game.y)//8})")
print(f"L3: all {main.TOTAL_BUNNIES} hiding bunnies can be walked up to and found")

# the save remembers who you found (and old saves still load!)
game.save_game()
data = game.read_save(game.slot)
assert len(data["found"]) == main.TOTAL_BUNNIES and data["layer2"]
old = {k: v for k, v in data.items()
       if k not in ("found", "layer2", "moon_beaten")}
with open(game.save_file(game.slot), "w") as f:
    json.dump(old, f)
game.start_slot(game.slot)
assert not game.layer2 and game.found == set(), "old saves must still work!"
print("L4: saves keep your bunnies, and pre-secret saves still load")

# ---------- 5: THE MOON BUNNY! ----------
finished_the_game()
game.layer2 = True
game.moon_beaten = False
game.found = set(main.HIDE_SPOTS)
game.go_room((1, 0), 88.0, 112.0)
assert game.moon is not None, "the moon should crack open!"
for _ in range(200):
    u(); d()
assert game.moon["phase"] == 1, "she should be hiding behind her moon rocks"

# the bouncy ball just clangs off the moon rocks
game.ball = [game.moon["x"] + 16.0, game.moon["y"] + 16.0, 0.0, 0.0, 30]
u()
assert len(game.moon["shield"]) == main.MOON_ROCKS, "the ball must NOT hurt her!"

# ZAP! stand under her and shoot the laser straight up
main.btn_up = lambda: True
game.sel = game.items.index("L")
for _ in range(2000):
    m = game.moon
    if m["phase"] != 1:
        break
    game.x = max(2.0, min(m["x"] + 13.0, main.W - 8.0))
    game.y, game.vy = 112.0, 0.0
    game.hearts = game.max_hearts
    game.use_item()
    u(); d()
main.btn_up = lambda: flags["up"]
assert game.moon["phase"] == 2, "the laser never broke her moon rocks!"
print("L5: phase 1 - the laser smashed every moon rock")

# she is invisible now - you cannot see her without the UV light
while game.moon["hurt"] > 0:      # (she flashes for a moment when hit)
    u(); d()
game.uv_on = False
assert not game.moon_seen(), "she must be invisible with the UV light off!"
game.uv_on = True
assert game.moon_seen(), "the UV light must show her!"
for _ in range(2000):
    m = game.moon
    if m is None or m["phase"] != 2:
        break
    if m["hurt"] == 0:
        game.ball = [m["x"] + 16.0, m["y"] + 16.0, 0.5, 0.0, 30]
    game.hearts = game.max_hearts
    u(); d()
assert game.moon and game.moon["phase"] == 3, "she never put her helmet on!"
print("L6: phase 2 - UV light + bouncy ball beat the invisible bunny")

# helmet time: only a bonk from ABOVE counts
m = game.moon
m["hurt"] = 0
hp = m["hp"]
game.ball = [m["x"] + 16.0, m["y"] + 20.0, 0.0, -2.0, 30]   # from below: CLANG
u()
assert game.moon["hp"] == hp, "a bonk from below must bounce off her helmet!"

# ...and a real kid can do it: stand on the tree roots, hold DOWN, press X
game.sel = game.items.index("O")
game.ball = None
real_down = main.btn_down
main.btn_down = lambda: True
for frame in range(2500):
    m = game.moon
    if m is None or m["dead"] > 0:
        break
    game.x, game.y, game.vy = 30.0, 81.0, 0.0     # up on the roots
    game.hearts = game.max_hearts
    if game.ball is None and abs(m["x"] + 16 - game.x) < 20:
        game.use_item()                           # DROP IT!
    u(); d()
main.btn_down = real_down
assert game.moon is None or game.moon["dead"] > 0, \
    "dropping the ball from the roots should beat her!"
print(f"L7a: DOWN+X drops the ball on her head ({round(frame / 30, 1)}s)")
assert game.moon is None or game.moon["dead"] > 0, "she never gave up!"
for _ in range(200):
    u(); d()
    if game.state == "party":
        break
assert game.state == "party" and game.true_end, "no TRUE ENDING party!"
assert game.moon_beaten, "the moon bunny should be beaten for good"
for _ in range(200):
    u(); d()
print("L7: phase 3 - bonked on the head from above -> THE END!!")

# you can walk away from the ending party and come back to it later
flags["start"] = True
u()
clear()
assert game.state == "play", "SPACE should put you back in the world"
game.fire_cool = 0
game.go_room((1, 0), 5 * 8.0, 14 * 8.0 + 1)
u()
assert game.state == "party" and game.true_end, "the campfire should replay it!"
print("L8: the ending party can be watched again from the campfire")
print("LAYER 2 TEST: THE SECOND GAME CAN BE BEATEN!")
