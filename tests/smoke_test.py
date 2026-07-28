import sys
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pyxel

real_init = pyxel.init
pyxel.init = lambda w, h, **kw: real_init(w, h, **{**kw, "headless": True})
hooks = {}
pyxel.run = lambda u, d: hooks.update(u=u, d=d)

import main  # noqa: E402  (builds the Game and hands us update/draw)

u, d = hooks["u"], hooks["d"]
game = u.__self__

# title screen
for _ in range(20):
    u(); d()

# walk through every room and draw every kind of tile
# (drop the bunny into OPEN AIR in each room - never inside rock!)
def drop_spot(rows):
    for ty in range(3, 18):
        for tx in range(2, 28):
            if rows[ty][tx] == "." and rows[ty - 1][tx] == ".":
                return tx * 8.0, ty * 8.0
    return 60.0, 60.0

game.state = "play"
game.items = ["U", "L", "R", "O"]
game.uv_on = True
for room in list(main.ROOMS):
    game.room = room
    game.x, game.y = drop_spot(main.ROOMS[room])
    game.vy = 0.0
    game.big_t = 0
    for _ in range(20):
        u(); d()
print("rooms drawn OK")

# use every item in the lower hub
game.room = (1, 2)
game.x, game.y = 100.0, 130.0
for sel in range(4):
    game.sel = sel
    game.use_item()
    for _ in range(15):
        u(); d()
print("items used OK")

# throw the bouncy ball at the big red button - a real throw from the floor!
game.room = (1, 2)
game.gates_open.discard((1, 2))
game.x, game.y = 20.0, 137.0
game.facing = 1
game.sel = game.items.index("O")
game.ball = None
game.use_item()
for _ in range(150):
    u(); d()
    if (1, 2) in game.gates_open:
        break
assert (1, 2) in game.gates_open, "ball did not bonk the button!"
print("button OK")

# laser smashes the whole cracked wall
game.room = (1, 3)
game.x, game.y = 12 * 8.0, 16 * 8.0
game.facing = 1
game.sel = 1
game.use_item()
assert len(game.broken) == 6, f"expected 6 broken blocks, got {len(game.broken)}"
for _ in range(10):
    u(); d()
print("laser OK")

# ZAP! the laser frazzles critters too
game.go_room((1, 2), 60.0, 137.0)
game.facing = 1
game.sel = game.items.index("L")
worms = len(game.enemies)
assert worms, "the deeper-down room should have a worm!"
game.use_item()
assert len(game.enemies) < worms, "the laser should zap the worm!"
print("laser zaps critters OK")

# SQUASH! the mushroom-big bunny stomps critters flat
game.go_room((2, 2), 100.0, 100.0)
game.big_t = 300
u()
assert game.ph == 11, "the bunny should be HUGE"
hog = game.enemies[0]
game.x, game.y = hog[1] - 1.0, hog[2] - 11.0
game.vy = 2.0
game.inv_t = 0
hearts = game.hearts
u()
assert not game.enemies, "the big bunny should have squashed the hedgehog!"
assert game.hearts == hearts and game.vy < 0, "squashing should bounce, not hurt!"
game.big_t = 0
u()
print("big bunny stomp OK")

# grab the golden carrot (it's a present now, not the ending!)
game.room = (1, 3)
game.x, game.y = 23 * 8.0, 16 * 8.0
u()
assert game.gold and game.state == "play", "golden carrot should be carried!"
print("golden carrot OK")

# map screen
game.state = "map"
for _ in range(10):
    u(); d()
print("map OK")

# eat a mushroom, get HUGE, then shrink back with a pop
game.state = "play"
game.room = (0, 2)
game.x, game.y = 20 * 8.0, 17 * 8.0 + 1
game.big_t = 0
u(); u()
assert game.big_t > 0 and game.ph == 11, "mushroom did not make bunny big!"
game.big_t = 3
for _ in range(10):
    u(); d()
assert game.ph == 7, "bunny did not shrink back!"
print("mushroom OK")

# feed the hungry guard -> he munches and waddles away
game.go_room((0, 3), 26 * 8.0, 16 * 8.0 + 1)
assert game.fat is not None, "the guard should be home!"
real_left = main.btn_left
main.btn_left = lambda: True
for _ in range(700):
    u(); d()
    if game.fat_fed:
        break
main.btn_left = real_left
assert game.fat_fed, "the guard never got fed!"
print("hungry guard OK")

# the arcade machine plays BRICK BONK
game.state = "play"
game.go_room((0, 4), 14 * 8.0, 17 * 8.0 + 1)
real_up = main.btnp_up
main.btnp_up = lambda: True
u()
main.btnp_up = real_up
assert game.state == "breakout", f"expected breakout, got {game.state}"
for _ in range(30):
    u(); d()
for br in game.bk["bricks"]:
    br[2] = False
u()
assert game.state == "play" and (0, 4) in game.gates_open, "arcade must open gate!"
print("arcade OK")

# blow a bubble and watch it float
game.go_room((2, 3), 100.0, 137.0)
game.items = ["W"]
game.sel = 0
game.use_item()
assert len(game.bubbles) == 1, "no bubble came out!"
by0 = game.bubbles[0][1]
for _ in range(20):
    u(); d()
assert game.bubbles and game.bubbles[0][1] < by0, "bubble should float up!"
print("bubble OK")

# keep test saves out of the real game folder
import tempfile
tmpdir = tempfile.mkdtemp()
game.save_file = lambda slot: os.path.join(tmpdir, "save_" + str(slot) + ".json")

# the four flame guardians!
for lair, cfg in main.MINIBOSSES.items():
    game.state = "play"
    drop_y = 105.0 if lair[1] == 0 else 137.0
    game.respawn = (lair, 30.0, drop_y)
    game.go_room(lair, 30.0, drop_y)
    assert game.mini is not None, f"guardian missing in {lair}"
    for _ in range(4000):
        m = game.mini
        if m and m["hurt"] == 0:
            game.ball = [m["x"] + 4.0, m["y"] + 4.0, 0.5, 0.0, 30]
        u(); d()
        if game.flame_drop:
            break
    assert game.flame_drop, f"{cfg['name']} never dropped the flame!"
    game.x, game.y = game.flame_drop[0] - 3, game.flame_drop[1] - 4
    u()
    assert cfg["flame"] in game.flames, f"could not grab the {cfg['flame']} flame"
print("flame guardians OK")

# the altar lights up and breaks the seal
game.go_room((0, 4), 28 * 8.0, 17 * 8.0 + 1)
u()
assert (1, 4) in game.gates_open, "the altar did not break the seal!"
print("altar OK")

# the EVIL BUNNY drops the PINK FLAME
game.go_room(main.BOSS_ROOM, 40.0, 137.0)
game.respawn = (main.BOSS_ROOM, 40.0, 137.0)
assert game.boss is not None, "the boss should be waiting!"
for _ in range(2000):
    if game.boss and game.boss["hurt"] == 0 and game.boss["dead"] == 0:
        game.ball = [game.boss["x"] + 12.0, game.boss["y"] + 12.0, 1.0, 0.0, 30]
    u(); d()
    if game.flame_drop:
        break
assert game.flame_drop and game.flame_drop[2] == "pink", "no pink flame!"
game.x, game.y = game.flame_drop[0] - 3, game.flame_drop[1] - 4
u()
assert "pink" in game.flames, "could not grab the pink flame"
print("evil bunny OK")

# hearts: lose your last heart, faint back to safety
game.go_room((1, 1), 60.0, 137.0)
game.respawn = ((1, 1), 82.0, 137.0)
game.hearts = 1
game.inv_t = 0
game.bump_player(game.x - 4)
assert game.hearts == game.max_hearts and game.room == (1, 1), "faint failed!"
print("hearts OK")

# phones save the game, slots load it back
game.go_room((1, 2), 21 * 8.0, 17 * 8.0 + 1)
game.save_cool = 0
u()
assert game.read_save(game.slot), "the phone did not save!"
carrots_before = game.carrots
game.start_slot(game.slot)
assert game.carrots == carrots_before and game.state == "play", "load failed!"
assert "pink" in game.flames, "flames were not saved!"
print("save/load OK")

# light the campfire -> BUNNY PARTY!!!
game.go_room((1, 0), 5 * 8.0, 14 * 8.0 + 1)
u()
assert game.state == "party", f"expected party, got {game.state}"
for _ in range(80):
    u(); d()
print("party OK")

# the choose-a-game screen draws
game.state = "slots"
game.slot_previews = [game.read_save(i + 1) for i in range(3)]
for _ in range(10):
    u(); d()
print("slots screen OK")

# hold X to erase a save slot and start fresh
game.slot_sel = game.slot - 1
assert game.slot_previews[game.slot_sel], "expected a save to erase!"
real_btn = pyxel.btn
pyxel.btn = lambda k: k == pyxel.KEY_X
for _ in range(50):
    u(); d()
pyxel.btn = real_btn
assert game.slot_previews[game.slot_sel] is None, "slot did not erase!"
assert game.read_save(game.slot) is None, "save file is still there!"
print("erase slot OK")
print("SMOKE TEST: ALL GOOD!")
