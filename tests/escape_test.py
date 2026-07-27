import sys
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pyxel

real_init = pyxel.init
pyxel.init = lambda w, h, **kw: real_init(w, h, **{**kw, "headless": True})
hooks = {}
pyxel.run = lambda u, d: hooks.update(u=u, d=d)

import main  # noqa: E402

u = hooks["u"]
game = u.__self__
game.state = "play"

flags = {"left": False, "right": False, "up": False, "jump": False}
main.btn_left = lambda: flags["left"]
main.btn_right = lambda: flags["right"]
main.btn_up = lambda: flags["up"]
main.btnp_jump = lambda: flags["jump"]

def grounded():
    return game.rect_hits(game.x, game.y + 1) or game.on_platform(game.y)

def reset_bunny(room, x, y):
    game.go_room(room, float(x), float(y))
    game.vy = 0.0
    game.climbing = False
    for k in flags:
        flags[k] = False

# ---------- test 0: the intended path to the bouncy ball still works ----------
reset_bunny((2, 1), 8, 137)
flags["right"] = True
zones = [(70, 79), (84, 92), (96, 111), (114, 124)]
last_hop = -99
game.items = []
for frame in range(600):
    in_zone = any(a <= game.x <= b for a, b in zones)
    flags["jump"] = in_zone and grounded() and frame - last_hop > 15
    if flags["jump"]:
        last_hop = frame
    u()
    if "O" in game.items:
        print(f"T0: steps -> invisible bridge -> BOUNCY BALL grabbed ({frame} frames)")
        break
else:
    raise SystemExit(f"T0 FAILED at ({int(game.x)//8},{int(game.y)//8})")

# ---------- panic bot: hold a direction, hop like crazy ----------
def panic_escape(name, room, x, y, hold, done, budget=900):
    reset_bunny(room, x, y)
    for k in hold:
        flags[k] = True
    last_hop = -99
    for frame in range(budget):
        flags["jump"] = (grounded() or game.climbing) and frame - last_hop > 16
        if flags["jump"]:
            last_hop = frame
        u()
        if done():
            print(f"{name}: escaped! ({frame} frames)")
            return
    raise SystemExit(
        f"{name} STILL STUCK in {game.room} at ({int(game.x)//8},{int(game.y)//8})")

# 1: the big pit under the invisible bridge (was the trap!)
panic_escape("T1 bridge pit", (2, 1), 144, 137, ["left"],
             lambda: game.x < 76 and grounded())

# 2: the carrot ledge in the right corner -> back over the ball pedestal
panic_escape("T2 corner ledge", (2, 1), 210, 121, ["left"],
             lambda: game.x < 76 and grounded())

# 3: the small pit between the two steps
panic_escape("T3 small pit", (2, 1), 98, 137, ["left"],
             lambda: game.x < 76 and grounded())

# 4: the vine shaft pit in the burrow floor
panic_escape("T4 burrow shaft", (1, 1), 195, 137, ["left", "up"],
             lambda: game.room == (1, 1) and game.x < 186 and grounded())

# 5: fell all the way to the deepest dark -> climb the vine two rooms up
reset_bunny((1, 3), 62, 137)
flags["up"] = True
last_hop = -99
for frame in range(1200):
    up_top = game.room == (1, 2) and game.y < 125
    flags["left"] = up_top
    flags["jump"] = up_top and game.climbing and frame - last_hop > 16
    if flags["jump"]:
        last_hop = frame
    u()
    if game.room == (1, 2) and game.x < 58 and grounded():
        print(f"T5 deep climb: climbed vine from the deepest dark ({frame} frames)")
        break
else:
    raise SystemExit(
        f"T5 STILL STUCK in {game.room} at ({int(game.x)//8},{int(game.y)//8})")

print("ESCAPE AUDIT: NOBODY GETS STUCK!")
