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

# --- phase 1: hold RIGHT from the start, walk through the tree ---
main.btn_right = lambda: True
for frame in range(400):
    u()
    if game.room == (1, 1):
        print(f"P1: through the tree + down the hole ({frame} frames)")
        break
else:
    raise SystemExit(f"P1 STUCK in {game.room} at ({int(game.x)//8},{int(game.y)//8})")

# --- phase 2: keep holding right -> fall down the shaft, end at locked vault door ---
for frame in range(600):
    u()
if game.room == (2, 2) and int(game.x) // 8 == 9:
    print("P2: fell to lower floor, walked to vault, stopped by LOCKED DOOR (correct!)")
else:
    raise SystemExit(f"P2 unexpected: {game.room} at ({int(game.x)//8},{int(game.y)//8})")

# --- phase 3: from the burrow, jump OVER the pit to reach the dark crossing ---
game.go_room((1, 1), 8.0, 17 * 8.0 + 1)
game.vy = 0.0
jump_now = {"go": False}
main.btnp_jump = lambda: jump_now["go"]
for frame in range(400):
    jump_now["go"] = 180 <= game.x <= 184 and game.room == (1, 1)
    u()
    if game.room == (2, 1):
        print(f"P3: jumped the pit, reached the dark crossing ({frame} frames)")
        break
else:
    raise SystemExit(f"P3 STUCK in {game.room} at ({int(game.x)//8},{int(game.y)//8})")

print("WALK TEST: ALL GOOD!")
