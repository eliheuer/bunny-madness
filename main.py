# ============================================================
#
#   BBBB  U   U N   N N   N Y   Y    MADNESS!
#   B   B U   U NN  N NN  N  Y Y
#   BBBB  U   U N N N N N N   Y      a game by HOP and DAD
#   B   B U   U N  NN N  NN   Y
#   BBBB   UUU  N   N N   N   Y      made with python + pyxel
#
#   HOW TO PLAY:
#     ARROW KEYS ... run and climb
#     SPACE ........ jump
#     X ............ use your item
#     UP + X ....... aim it upwards (laser at the sky, ball high)
#     DOWN + X ..... aim it downwards (DROP the ball on somebody!)
#     Z ............ pick a different item
#     M ............ look at your map
#
#   The world lives in rooms.py  -  change the letters
#   there to change the world!
# ============================================================

import json
import math
import os
import random

import pyxel

from rooms import ROOMS, WORLD_W, WORLD_H

# ============================================================
#   TRY CHANGING THESE NUMBERS!  (this is the fun zone)
# ============================================================
BUNNY_COLOR = 14      # 14 is pink! try 8 (red) 10 (yellow) 11 (green) 12 (blue)
BUNNY_SPEED = 1.5     # how fast the bunny runs
JUMP_POWER = 4.3      # how high the bunny jumps
GRAVITY = 0.32        # how hard the world pulls you down
CLIMB_SPEED = 1.2     # how fast you climb vines
BALL_ZOOM = 2.4       # how hard you throw the ball
BALL_POP = 5.5        # how high you throw the ball
BALL_BOUNCE = 0.75    # how bouncy the ball is (try 1.01 hehehe)
UV_SIZE = 46          # how big the UV light glow is
WORM_SPEED = 0.4      # how fast worms wiggle
HEDGEHOG_SPEED = 0.7  # how fast hedgehogs trundle
BOSS_HITS = 3         # ball bonks needed to beat the EVIL BUNNY
BOSS_ROOM = (1, 4)    # where the EVIL BUNNY hides
BUBBLE_FLOAT = 0.35   # how fast bubbles float up
START_HEARTS = 3      # how many hearts you begin with
# ---- the four flame guardians! ----
MINIBOSSES = {
    (2, 0): {"name": "ROTTEN TOMATO", "kind": "tomato", "flame": "red",
             "hits": 2, "x": 176, "y": 104, "fx": 180, "fy": 110},
    (0, 0): {"name": "SNEAKY RAT", "kind": "rat", "flame": "yellow",
             "hits": 2, "x": 160, "y": 112, "fx": 160, "fy": 110},
    (0, 5): {"name": "THE CURSED THORN", "kind": "thorn", "flame": "green",
             "hits": 3, "x": 168, "y": 128, "fx": 170, "fy": 134},
    (2, 4): {"name": "BAT BAT", "kind": "bat", "flame": "blue",
             "hits": 3, "x": 120, "y": 56, "fx": 120, "fy": 134},
}
FLAME_ORDER = ["red", "yellow", "green", "blue", "pink"]
FLAME_COLORS = {"red": 8, "yellow": 10, "green": 11, "blue": 12, "pink": 14}
# ---- THE SECRET SECOND GAME! (only if you find EVERY carrot) ----
PARTY_DANCE = 400     # how long everybody dances before the big secret
HIDER_COLORS = [8, 9, 10, 11, 12, 2, 15, 3, 6, 13]   # hiding bunny colors
MOON_ROCKS = 4        # moon rocks spinning around the MOON BUNNY (zap them!)
MOON_HITS_UV = 3      # ball bonks while the MOON BUNNY is invisible
MOON_HITS_TOP = 2     # ball bonks on the HEAD while it wears its helmet
MOON_SPEED = 2.5      # how fast the MOON BUNNY charges at the very end
# ============================================================

TILE = 8
RW, RH = 30, 20          # room size in tiles
W, H = RW * TILE, RH * TILE

SOLID = "#tBH"           # tiles you bump into ('=' is jump-through!)
ITEM_TILES = "ULROW"
ITEM_NAMES = {"U": "UV LIGHT", "L": "LASER GUN", "R": "REMOTE",
              "O": "BOUNCY BALL", "W": "BUBBLE WAND"}
ITEM_HELLO = {
    "U": "THE UV LIGHT! PRESS X TO GLOW",
    "L": "THE LASER GUN! PRESS X TO ZAP",
    "R": "THE REMOTE! PRESS X NEAR DOORS",
    "O": "THE BOUNCY BALL! PRESS X TO THROW",
    "W": "THE BUBBLE WAND! PRESS X TO BLOW",
}
TOTAL_CARROTS = sum(row.count("C") for rows in ROOMS.values() for row in rows)

# every 'b' in rooms.py is a spot where a bunny hides in the SECOND GAME
HIDE_SPOTS = [(pos, tx, ty)
              for pos in sorted(ROOMS)
              for ty, row in enumerate(ROOMS[pos])
              for tx, c in enumerate(row) if c == "b"]
HIDE_INDEX = {key: i for i, key in enumerate(HIDE_SPOTS)}
TOTAL_BUNNIES = len(HIDE_SPOTS)

# Air with dirt on BOTH sides of it is a HOLE, not sky. Up on the grass we
# paint holes BLACK so you can see they go somewhere (not just more ground!).
HOLES = {}
for _pos, _rows in ROOMS.items():
    _dark = set()
    for _ty, _row in enumerate(_rows):
        _left, _right = _row.find("#"), _row.rfind("#")
        for _tx, _c in enumerate(_row):
            if _left < _tx < _right and _c not in "#t=lB":
                _dark.add((_tx, _ty))
    HOLES[_pos] = _dark


# ============================================================
#   THE PICTURES!  0 = see-through, e = pink, 7 = white...
#   (each letter is one tiny dot of color - draw your own!)
# ============================================================
def make_pictures():
    bunny_stand = [
        "00e00e00",
        "00e00e00",
        "00eeee00",
        "0ee1e1e0",
        "0eeeeeef",
        "7eeeeee0",
        "0eeeeee0",
        "00e00e00",
    ]
    bunny_walk = [
        "00e00e00",
        "00e00e00",
        "00eeee00",
        "0ee1e1e0",
        "0eeeeeef",
        "7eeeeee0",
        "0eeeeee0",
        "0e0000e0",
    ]
    bunny_jump = [
        "0e0000e0",
        "00e00e00",
        "00eeee00",
        "0ee1e1e0",
        "0eeeeeef",
        "7eeeeee0",
        "0eeeeee0",
        "00ee0e00",
    ]
    carrot = [
        "000b0b00",
        "0000b000",
        "00099900",
        "00999900",
        "00099900",
        "00099000",
        "00009000",
        "00000000",
    ]
    golden = [
        "000b0b00",
        "0000b000",
        "000aaa70",
        "00aaaa00",
        "000aaa00",
        "000aa000",
        "0000a000",
        "00000000",
    ]
    uv_lamp = [
        "000dd000",
        "00d00d00",
        "00222200",
        "022cc220",
        "02cccc20",
        "022cc220",
        "00222200",
        "00000000",
    ]
    laser = [
        "00000000",
        "00000000",
        "0ddddd80",
        "0ddddd80",
        "0dd00000",
        "0dd00000",
        "00000000",
        "00000000",
    ]
    remote = [
        "0000d000",
        "0000d000",
        "00dddd00",
        "00d8ad00",
        "00dddd00",
        "00dbad00",
        "00dddd00",
        "00000000",
    ]
    ball = [
        "00000000",
        "00888800",
        "08788880",
        "08888880",
        "08888880",
        "08888880",
        "00888800",
        "00000000",
    ]
    hedgehog = [
        "00d00d00",
        "0d44d4d0",
        "d444444f",
        "44444f1f",
        "4444ffff",
        "0444444f",
        "00404040",
        "00000000",
    ]
    worm = [
        "00000000",
        "00000000",
        "00000000",
        "00000000",
        "00000000",
        "0bb00bb1",
        "b33bb33b",
        "bbbbbbbb",
    ]
    fat_bunny = [
        "00e00e00",
        "00e00e00",
        "0eeeeee0",
        "ee1ee1e0",
        "eeeeeeee",
        "efeeeeef",
        "eeeeeeee",
        "0ee00ee0",
    ]
    evil_bunny = [
        "02000200",
        "02000200",
        "02222220",
        "02822820",
        "22222222",
        "22222222",
        "02222220",
        "02200220",
    ]
    wand = [
        "00000cc0",
        "0000c00c",
        "00000cc0",
        "000d0000",
        "00d00000",
        "0d000000",
        "d0000000",
        "00000000",
    ]
    tomato = [
        "000b0000",
        "00bbb000",
        "08888800",
        "88888880",
        "87187180",
        "88888880",
        "08888800",
        "00000000",
    ]
    thorn = [
        "00b00b00",
        "0b3bb3b0",
        "03b33b30",
        "003bb300",
        "00333300",
        "00033000",
        "00033000",
        "00333300",
    ]
    bat = [
        "20000002",
        "22000022",
        "22222222",
        "22822822",
        "22222222",
        "02222220",
        "00202020",
        "00000000",
    ]
    berry = [
        "000b0b00",
        "000bb000",
        "00888800",
        "08788880",
        "08888780",
        "00888800",
        "00088000",
        "00000000",
    ]
    rat = [
        "00000000",
        "00000000",
        "0000d0d0",
        "000ddddd",
        "e00dd1dd",
        "0e0ddddf",
        "00ddddd0",
        "00d00d00",
    ]
    moon_bunny = [                      # THE MOON BUNNY! (the last secret)
        "07000070",
        "0760076c",
        "00777700",
        "07c77c70",
        "77777777",
        "76777767",
        "07777770",
        "07700770",
    ]
    for i, pic in enumerate(
        [bunny_stand, bunny_walk, bunny_jump, carrot, golden, uv_lamp, laser, remote,
         ball, hedgehog, worm, fat_bunny, evil_bunny, wand, tomato, thorn, bat, berry,
         rat, moon_bunny]
    ):
        pyxel.images[0].set(i * 8, 0, pic)


# sprite spots on the picture sheet
SPR_STAND, SPR_WALK, SPR_JUMP = 0, 8, 16
SPR_CARROT, SPR_GOLD = 24, 32
SPR_HEDGE, SPR_WORM, SPR_FAT, SPR_EVIL = 72, 80, 88, 96
SPR_TOMATO, SPR_THORN, SPR_BAT, SPR_BERRY, SPR_RAT = 112, 120, 128, 136, 144
SPR_MOON = 152
SPR_ICON = {"U": 40, "L": 48, "R": 56, "O": 64, "W": 104}


# ============================================================
#   THE SOUNDS!
# ============================================================
def make_sounds():
    s = pyxel.sounds
    s[0].set("c2a2", "t", "4", "s", 6)                    # boing! (jump)
    s[1].set("e3a3", "s", "4", "n", 5)                    # crunch! (carrot)
    s[2].set("c3e3g3c4e4", "s", "5", "n", 7)              # ta-daaa! (new item)
    s[3].set("f3f2f1", "n", "4", "s", 4)                  # pew! (laser)
    s[4].set("f2", "t", "3", "n", 4)                      # boing (ball)
    s[5].set("c1c1", "n", "4", "f", 8)                    # rumble (door/blocks)
    s[6].set("a3e4", "t", "4", "n", 6)                    # click! (switch/UV)
    s[7].set("c3e3g3c4rc4g3e3c3rc3e3g3c4c4c4", "s", "5", "n", 8)  # you win!
    s[10].set("c2e2g2c3e3g3", "t", "5", "s", 5)                   # munch! GROW!
    s[11].set("e2c2", "n", "4", "s", 5)                           # OUCH!
    s[12].set("e3b3", "t", "3", "s", 4)                           # bubble blow
    s[13].set("b3", "n", "3", "n", 3)                             # pop!
    s[14].set("c1e1c1", "n", "5", "s", 9)                         # evil bunny roar
    s[15].set("g3c4e4g4", "s", "5", "n", 8)                       # FOUND YOU!
    # ----- THE CAVE SONG! -----
    # two parts that play together, over and over.
    # notes look like "c1" (low do) "e3" (high mi)... and "r" means rest (quiet).
    # change the notes and make your own song!
    s[8].set(  # part 1: the deep boomy part
        "c1 r r c1 r r g1 r  a1 r r a1 r r e1 r"
        "f1 r r f1 r r c2 r  g1 r r g1 r r b1 r",
        "t", "4", "f", 20,
    )
    s[9].set(  # part 2: the twinkly part
        "r r e3 r g3 r r r  r c4 r r a3 r e4 r"
        "r r f3 r a3 r c4 r  r d4 r r b3 r g3 r",
        "t", "3", "f", 20,
    )
    pyxel.musics[0].set([8], [9], [], [])
    # ----- THE PARTY MUSIC! (happy hardcore bunny techno) -----
    s[16].set(  # the boom boom bass
        "c1c1c2c1c1c1c2c1 a1a1a2a1a1a1a2a1"
        "f1f1f2f1f1f1f2f1 g1g1g2g1g1g2g2g2",
        "t", "6", "n", 8,
    )
    s[17].set(  # the happy rave lead
        "e3g3c4g3e3g3c4g3 e3a3c4a3e3a3c4a3"
        "f3a3c4a3f3a3c4a3 g3b3d4b3g3b3d4g4",
        "s", "4", "n", 8,
    )
    s[18].set("rc4" * 32, "n", "2", "f", 4)  # tss tss tss tss
    pyxel.musics[1].set([16], [17], [18], [])
    # ----- THE MOON BUNNY SONG! (spooky space boss music) -----
    s[19].set(  # the big scary stomp
        "c1 c1 g1 c1 c1 c1 g1 c1  a1 a1 e2 a1 a1 a1 e2 a1"
        "f1 f1 c2 f1 f1 f1 c2 f1  g1 g1 d2 g1 b1 b1 d2 b1",
        "t", "6", "n", 9,
    )
    s[20].set(  # the twinkly moon dust
        "c3 r e3 r g3 r e3 r  a2 r c3 r e3 r c3 r"
        "f2 r a2 r c3 r a2 r  g2 r b2 r d3 r f3 r",
        "s", "3", "v", 9,
    )
    pyxel.musics[2].set([19], [20], [], [])


# ============================================================
#   BUTTON HELPERS (keyboard or game pad, both work!)
# ============================================================
def btn_left():
    return pyxel.btn(pyxel.KEY_LEFT) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_LEFT)

def btn_right():
    return pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_RIGHT)

def btn_up():
    return pyxel.btn(pyxel.KEY_UP) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_UP)

def btn_down():
    return pyxel.btn(pyxel.KEY_DOWN) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_DOWN)

def btnp_jump():
    return pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_A)

def btnp_use():
    return pyxel.btnp(pyxel.KEY_X) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_B)

def btnp_swap():
    return pyxel.btnp(pyxel.KEY_Z) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_X)

def btnp_up():
    return pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_DPAD_UP)

def btnp_map():
    return (pyxel.btnp(pyxel.KEY_M) or pyxel.btnp(pyxel.KEY_TAB)
            or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_Y))

def btnp_start():
    return (pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.KEY_RETURN)
            or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_A))


class Game:
    def __init__(self):
        pyxel.init(W, H, title="BUNNY MADNESS", fps=30,
                   display_scale=4, quit_key=pyxel.KEY_NONE)
        make_pictures()
        make_sounds()
        self.slot = 1
        self.slot_sel = 0
        self.slot_previews = [None, None, None]
        self.erase_t = 0                 # how long X is held to erase a game
        self.state = "title"
        self.reset()
        pyxel.run(self.update, self.draw)

    # --------------------------------------------------------
    #   start a brand new game
    # --------------------------------------------------------
    def reset(self):
        self.room = (1, 0)
        for pos, rows in ROOMS.items():
            for ty, row in enumerate(rows):
                for tx, c in enumerate(row):
                    if c == "P":
                        self.room = pos
                        self.x = tx * TILE + 1.0
                        self.y = ty * TILE + 1.0
        self.pw, self.ph = 6, 7          # bunny's real squishy size
        self.vx = 0.0
        self.vy = 0.0
        self.facing = 1
        self.climbing = False
        self.vine_wait = 0
        self.coyote = 0                  # little grace time for jumps
        self.carrots = 0
        self.items = []                  # letters of items you found
        self.sel = 0                     # which item is in your paw
        self.uv_on = False
        self.ball = None
        self.beams = []
        self.parts = []                  # sparkles and confetti
        self.broken = set()              # blocks the laser broke
        self.taken = set()               # carrots + items picked up
        self.gates_open = set()          # rooms where the switch was hit
        self.doors_open = set()          # rooms where the remote worked
        self.visited = {self.room}
        self.msg = ""
        self.msg_t = 0
        self.hint_cool = {}              # so hints don't repeat too fast
        self.big_t = 0                   # how long you stay HUGE
        self.shrooms = {}                # mushrooms that got nibbled
        self.gold = False                # carrying the golden carrot?
        self.fat_fed = False             # did the hungry guard get fed?
        self.boss_beaten = False
        self.arcade_done = False
        self.inv_t = 0                   # ouch! safe for a moment
        self.kb_vx = 0.0                 # knocked-back wobble
        self.bubbles = []
        self.on_bubble = None
        self.enemies = []
        self.fat = None                  # the hungry guard bunny
        self.fat_mode = ""
        self.fat_t = 0
        self.boss = None                 # the EVIL BUNNY
        self.bk = None                   # the arcade game inside the game!
        self.hearts = START_HEARTS
        self.max_hearts = START_HEARTS
        self.respawn = (self.room, self.x, self.y)
        self.save_cool = 0
        self.flames = set()              # red yellow green blue... and pink!
        self.mini_dead = set()           # flame guardians already beaten
        self.mini = None                 # the guardian in this room
        self.flame_drop = None           # a flame waiting to be picked up
        self.fire_pos = (44, 115)
        # ---- the SECRET SECOND GAME ----
        self.layer2 = False              # are we playing hide and seek now?
        self.found = set()               # hiding bunnies we already found
        self.moon_beaten = False         # did we beat the MOON BUNNY?
        self.moon = None                 # the MOON BUNNY, if she is here
        self.moon_stage = None           # how far we got if we fell down the hole
        self.rocks = []                  # falling moon rocks!
        self.room_hiders = []            # hiding spots in THIS room
        self.fire_cool = 0               # so the party doesn't start twice
        self.party_t = 0
        self.party_bunnies = []
        self.true_end = False
        self.music = -1
        self.spawn_critters()
        self.play_music(0)          # start the cave song!

    def play_music(self, n):
        """0 = cave song, 1 = party techno, 2 = MOON BUNNY boss song"""
        if self.music != n:
            self.music = n
            pyxel.stop()
            pyxel.playm(n, loop=True)

    # --------------------------------------------------------
    #   looking at tiles
    # --------------------------------------------------------
    def raw(self, tx, ty, room=None):
        room = room or self.room
        if 0 <= tx < RW and 0 <= ty < RH:
            return ROOMS[room][ty][tx]
        return "#"

    def tile(self, tx, ty):
        """what is REALLY here right now (doors open, blocks broken...)"""
        c = self.raw(tx, ty)
        key = (self.room, tx, ty)
        if c == "B" and key in self.broken:
            return "."
        if c in "C*" + ITEM_TILES and key in self.taken:
            return "."
        if c == "G" and self.room in self.gates_open:
            return "."
        if c == "D" and self.room in self.doors_open:
            return "."
        return c

    def is_solid(self, tx, ty):
        c = self.tile(tx, ty)
        return c in SOLID or c in "DG"

    def rect_hits(self, x, y):
        """does the bunny box bump into any solid tile?"""
        x0, y0 = int(x) // TILE, int(y) // TILE
        x1, y1 = int(x + self.pw - 1) // TILE, int(y + self.ph - 1) // TILE
        for ty in range(max(y0, 0), min(y1, RH - 1) + 1):
            for tx in range(max(x0, 0), min(x1, RW - 1) + 1):
                if self.is_solid(tx, ty):
                    return True
        # outside the room? only solid if there is no room that way
        if x1 >= RW and (self.room[0] + 1, self.room[1]) not in ROOMS:
            return True
        if x0 < 0 and (self.room[0] - 1, self.room[1]) not in ROOMS:
            return True
        return False

    # --------------------------------------------------------
    #   UPDATE (the game thinks, 30 times every second)
    # --------------------------------------------------------
    def update(self):
        if self.state == "title":
            if btnp_start():
                self.slot_previews = [self.read_save(i + 1) for i in range(3)]
                self.slot_sel = 0
                self.state = "slots"
        elif self.state == "slots":
            if btnp_up():
                self.slot_sel = (self.slot_sel - 1) % 3
                self.erase_t = 0
            if pyxel.btnp(pyxel.KEY_DOWN) or \
                    pyxel.btnp(pyxel.GAMEPAD1_BUTTON_DPAD_DOWN):
                self.slot_sel = (self.slot_sel + 1) % 3
                self.erase_t = 0
            # hold X to erase a game and start fresh
            if (pyxel.btn(pyxel.KEY_X) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_B)) \
                    and self.slot_previews[self.slot_sel]:
                self.erase_t += 1
                if self.erase_t >= 45:
                    try:
                        os.remove(self.save_file(self.slot_sel + 1))
                    except OSError:
                        pass
                    self.slot_previews[self.slot_sel] = None
                    self.erase_t = 0
                    pyxel.play(3, 5)
            else:
                self.erase_t = 0
            if btnp_start():
                self.start_slot(self.slot_sel + 1)
        elif self.state == "map":
            if btnp_map() or btnp_start():
                self.state = "play"
        elif self.state == "breakout":
            self.update_breakout()
        elif self.state == "party":
            self.update_party()
        elif self.state == "play":
            self.update_play()

    def update_play(self):
        if btnp_map():
            self.state = "map"
            return
        if self.msg_t > 0:
            self.msg_t -= 1

        # ---- mushroom bigness ----
        if self.big_t > 0:
            self.big_t -= 1
            if self.big_t == 0:
                pyxel.play(3, 4)
                self.sparkle(self.x + 4, self.y + 5, 14)
        want_big = self.big_t > 0
        if want_big != (self.ph == 11):
            feet = self.y + self.ph
            mid = self.x + self.pw / 2
            self.pw, self.ph = (9, 11) if want_big else (6, 7)
            self.y = feet - self.ph
            self.x = mid - self.pw / 2
        if self.inv_t > 0:
            self.inv_t -= 1
        if self.save_cool > 0:
            self.save_cool -= 1
        if self.fire_cool > 0:
            self.fire_cool -= 1

        # ---- running ----
        vx = 0.0
        if btn_left():
            vx = -BUNNY_SPEED
            self.facing = -1
        if btn_right():
            vx = BUNNY_SPEED
            self.facing = 1
        self.vx = vx + self.kb_vx
        self.kb_vx *= 0.8

        # ---- vines ----
        ctx = int(self.x + self.pw / 2) // TILE
        cty = int(self.y + self.ph / 2) // TILE
        on_vine = self.raw(ctx, cty) == "v" and self.vine_wait == 0
        if on_vine and (btn_up() or btn_down()):
            self.climbing = True
        if not on_vine:
            self.climbing = False
        if self.vine_wait > 0:
            self.vine_wait -= 1

        grounded = (self.rect_hits(self.x, self.y + 1) or self.on_platform(self.y)
                    or self.on_bubble is not None)
        if grounded:
            self.coyote = 6
        elif self.coyote > 0:
            self.coyote -= 1

        # ---- jumping ----
        if btnp_jump() and (self.coyote > 0 or self.climbing):
            self.vy = -JUMP_POWER
            self.coyote = 0
            if self.climbing:
                self.climbing = False
                self.vine_wait = 8
            pyxel.play(3, 0)

        # ---- falling (or climbing) ----
        if self.climbing:
            self.vy = 0.0
            dy = (CLIMB_SPEED if btn_down() else 0) - (CLIMB_SPEED if btn_up() else 0)
            # snuggle onto the vine
            self.x += (ctx * TILE + 1 - self.x) * 0.3
        else:
            self.vy = min(self.vy + GRAVITY, 6.0)
            dy = self.vy

        # ---- move sideways ----
        old_y = self.y
        self.x += self.vx
        steps = 0
        while self.rect_hits(self.x, self.y) and steps < 12:
            self.x -= 1 if self.vx > 0 else -1
            steps = steps + 1

        # ---- move up and down ----
        self.y += dy
        if self.rect_hits(self.x, self.y):
            steps = 0
            while self.rect_hits(self.x, self.y) and steps < 12:
                self.y -= 1 if dy > 0 else -1
                steps += 1
            self.vy = 0.0
        elif dy > 0 and self.land_on_platform(old_y):
            self.vy = 0.0

        # ---- riding bubbles ----
        self.on_bubble = None
        if not self.climbing and self.vy >= 0:
            for bub in self.bubbles:
                top = bub[1] - 4
                if (abs(self.x + self.pw / 2 - bub[0]) < 7
                        and -1 <= self.y + self.ph - top <= 3):
                    self.y = top - self.ph
                    self.vy = 0.0
                    self.on_bubble = bub
                    break

        # ---- walking to another room ----
        cx, cy = self.room
        if self.x < 0.5 and btn_left() and (cx - 1, cy) in ROOMS:
            self.go_room((cx - 1, cy), W - self.pw - 1, self.y)
        elif self.x > W - self.pw - 0.5 and btn_right() and (cx + 1, cy) in ROOMS:
            self.go_room((cx + 1, cy), 1, self.y)
        elif self.y < 0 and (cx, cy - 1) in ROOMS:
            self.go_room((cx, cy - 1), self.x, H - self.ph - 1)
        elif self.y + self.ph >= H and (cx, cy + 1) in ROOMS:
            self.go_room((cx, cy + 1), self.x, 0)
        self.x = max(0.0, min(self.x, W - self.pw))
        self.y = max(0.0, min(self.y, H - self.ph))

        # ---- goodies ----
        self.pickup_check()
        if self.layer2:
            self.check_hiders()
        self.check_hints()

        # ---- the arcade machine ----
        if btnp_up() and self.tile_near("A"):
            self.enter_breakout()
            return

        # ---- the flame altar ----
        if self.tile_near("Y") and (1, 4) not in self.gates_open:
            if all(f in self.flames for f in ("red", "yellow", "green", "blue")):
                self.gates_open.add((1, 4))
                pyxel.play(2, 2)
                self.say("THE ALTAR BLAZES!! THE SEAL IS BROKEN!")
                for i in range(4):
                    self.sparkle(self.x + 3, self.y - 6, [8, 10, 11, 12][i], 6)
            elif "Y" not in self.hint_cool and self.msg_t == 0:
                self.hint_cool["Y"] = 300
                n = len(self.flames & {"red", "yellow", "green", "blue"})
                self.say("THE ALTAR NEEDS 4 FLAMES... YOU HAVE " + str(n) + "!")

        # ---- your item ----
        if btnp_swap() and self.items:
            self.sel = (self.sel + 1) % len(self.items)
        if btnp_use():
            self.use_item()

        self.update_ball()
        self.update_enemies()
        self.update_fat()
        self.update_boss()
        self.update_mini()
        self.update_moon()
        self.update_rocks()
        self.update_flames()
        self.update_bubbles()
        self.beams = [[a, b, c, d, t - 1] for a, b, c, d, t in self.beams if t > 0]
        self.update_parts()

    def on_platform(self, y):
        """standing right on top of a jump-through root?"""
        feet = int(y + self.ph)
        if feet % TILE != 0:
            return False
        ty = feet // TILE
        if ty < 0 or ty >= RH:
            return False
        for tx in range(int(self.x) // TILE, int(self.x + self.pw - 1) // TILE + 1):
            if 0 <= tx < RW and self.tile(tx, ty) == "=":
                return True
        return False

    def land_on_platform(self, old_y):
        """falling past the top of a root platform? then land on it!"""
        feet0 = old_y + self.ph
        feet1 = self.y + self.ph
        ty0, ty1 = int(feet0) // TILE, int(feet1) // TILE
        for ty in range(max(ty0, 0), min(ty1, RH - 1) + 1):
            top = ty * TILE
            if feet0 <= top + 0.01 and feet1 >= top:
                for tx in range(int(self.x) // TILE, int(self.x + self.pw - 1) // TILE + 1):
                    if 0 <= tx < RW and self.tile(tx, ty) == "=":
                        self.y = top - self.ph
                        return True
        return False

    def go_room(self, room, x, y):
        self.room = room
        self.x, self.y = float(x), float(y)
        self.visited.add(room)
        self.ball = None
        self.beams = []
        self.parts = []
        self.bubbles = []
        self.on_bubble = None
        self.spawn_critters()

    def spawn_critters(self):
        """wake up the creatures who live in this room"""
        self.enemies = []
        self.fat = None
        self.boss = None
        for ty, row in enumerate(ROOMS[self.room]):
            for tx, c in enumerate(row):
                if c in "Ew":
                    self.enemies.append([c, tx * 8.0, ty * 8.0, -1])
                elif c == "F" and not self.fat_fed:
                    self.fat = [tx * 8.0 - 8, ty * 8.0 - 8]
                    self.fat_mode = ""
        if self.room == BOSS_ROOM and not self.boss_beaten:
            self.boss = {"x": 176.0, "y": 120.0, "vx": 0.0, "vy": 0.0,
                         "hp": BOSS_HITS, "t": 45, "hurt": 0, "dead": 0}
            self.say("THE EVIL BUNNY!!! BONK HIM WITH YOUR BALL!")
        # a flame guardian's lair!
        self.mini = None
        self.flame_drop = None
        cfg = MINIBOSSES.get(self.room)
        if cfg:
            if self.room not in self.mini_dead:
                self.mini = {"cfg": cfg, "x": float(cfg["x"]), "y": float(cfg["y"]),
                             "vx": 0.5, "vy": 0.0, "hp": cfg["hits"], "t": 30,
                             "hurt": 0, "phase": 0, "dive": False}
                if "O" in self.items:
                    self.say("LOOK OUT! " + cfg["name"] + "!")
                else:
                    self.say(cfg["name"] + "! COME BACK WITH SOMETHING TO THROW!")
            elif cfg["flame"] not in self.flames:
                self.flame_drop = [float(cfg["fx"]), float(cfg["fy"]), cfg["flame"]]
        if self.room == BOSS_ROOM and self.boss_beaten and "pink" not in self.flames:
            self.flame_drop = [150.0, 134.0, "pink"]
        # ---- the secret second game: who is hiding in here? ----
        self.rocks = []
        self.moon = None
        self.room_hiders = [k for k in HIDE_SPOTS if k[0] == self.room]
        if self.layer2:
            if any(k not in self.found for k in self.room_hiders):
                self.say("SHHH... SOMEBODY IS HIDING IN HERE!")
            if (self.room == (1, 0) and not self.moon_beaten
                    and len(self.found) >= TOTAL_BUNNIES):
                # THE MOON CRACKS OPEN!!!
                self.moon = {"x": 188.0, "y": 6.0, "vx": -0.9, "vy": 0.0,
                             "phase": 0, "hp": MOON_ROCKS, "hurt": 0, "t": 90,
                             "spin": 0.0, "dead": 0, "clang": 0, "tip": 0,
                             "shield": list(range(MOON_ROCKS))}
                self.respawn = ((1, 0), 88.0, 112.0)
                if self.moon_stage:
                    # oops, we fell down the hole - carry on where we left off!
                    ph, hp, shield = self.moon_stage
                    self.moon.update({"phase": ph, "hp": hp,
                                      "shield": list(shield),
                                      "y": 88.0 if ph == 3 else 40.0})
                    self.say("SHE IS STILL WAITING FOR YOU!")
                else:
                    self.say("LOOK AT THE MOON! IT IS CRACKING OPEN!!")
                pyxel.play(2, 14)
        self.play_music(2 if self.moon else 0)

    # --------------------------------------------------------
    #   picking things up
    # --------------------------------------------------------
    def pickup_check(self):
        x0, y0 = int(self.x) // TILE, int(self.y) // TILE
        x1, y1 = int(self.x + self.pw - 1) // TILE, int(self.y + self.ph - 1) // TILE
        for ty in range(max(y0, 0), min(y1, RH - 1) + 1):
            for tx in range(max(x0, 0), min(x1, RW - 1) + 1):
                c = self.raw(tx, ty)
                key = (self.room, tx, ty)
                if key in self.taken:
                    continue
                if c == "C":
                    self.taken.add(key)
                    self.carrots += 1
                    pyxel.play(3, 1)
                    self.sparkle(tx * TILE + 4, ty * TILE + 4, 9)
                elif c in ITEM_TILES:
                    self.taken.add(key)
                    self.items.append(c)
                    self.sel = len(self.items) - 1
                    pyxel.play(2, 2)
                    self.say("YOU FOUND " + ITEM_HELLO[c] + "!")
                    self.sparkle(tx * TILE + 4, ty * TILE + 4, 7)
                elif c == "*":
                    self.taken.add(key)
                    self.gold = True
                    pyxel.play(2, 2)
                    self.say("THE GOLDEN CARROT! SOMEBODY MUST BE HUNGRY...")
                    self.sparkle(tx * TILE + 4, ty * TILE + 4, 10, 14)
                elif c == "o" and pyxel.frame_count - self.shrooms.get(key, -9999) > 900:
                    self.shrooms[key] = pyxel.frame_count
                    self.big_t = 300
                    pyxel.play(2, 10)
                    self.say("MUSHROOM POWER! YOU ARE HUGE!")
                    self.sparkle(tx * TILE + 4, ty * TILE + 4, 12)
                elif c == "T":
                    if self.save_cool == 0:
                        self.save_cool = 150
                        self.respawn = (self.room, tx * TILE + 1.0, ty * TILE + 1.0)
                        self.hearts = self.max_hearts
                        self.save_game()
                        pyxel.play(3, 6)
                        self.say("RING RING! GAME SAVED!")
                        self.sparkle(tx * TILE + 4, ty * TILE + 4, 7)
                elif c == "Q":
                    self.taken.add(key)
                    self.max_hearts = min(self.max_hearts + 1, 6)
                    self.hearts = self.max_hearts
                    pyxel.play(2, 2)
                    self.say("A STRAWBERRY! MORE HEART POWER!")
                    self.sparkle(tx * TILE + 4, ty * TILE + 4, 8)
                elif c == "K" and "pink" in self.flames and self.fire_cool == 0:
                    if not self.layer2:
                        self.start_party()
                        return
                    if self.moon_beaten:   # come back and party any time!
                        self.start_party(true_end=True)
                        return

    def check_hiders(self):
        """the secret second game: did we bump into a hiding bunny?"""
        for key in self.room_hiders:
            if key in self.found:
                continue
            _, tx, ty = key
            if (abs(self.x + 3 - tx * TILE - 4) < 10
                    and abs(self.y + 4 - ty * TILE - 4) < 10):
                self.found.add(key)
                n = len(self.found)
                pyxel.play(2, 15)
                self.sparkle(tx * TILE + 4, ty * TILE + 4,
                             HIDER_COLORS[HIDE_INDEX[key] % len(HIDER_COLORS)], 12)
                if n >= TOTAL_BUNNIES:
                    self.say("THAT IS EVERYBODY!! NOW GO BACK TO THE BIG TREE!")
                else:
                    self.say("FOUND ONE! IT HOPPED HOME! " + str(n)
                             + " OF " + str(TOTAL_BUNNIES))
                self.save_game()   # never lose a bunny you already found!

    def say(self, text):
        self.msg = text
        self.msg_t = 110

    def check_hints(self):
        """when the bunny touches a puzzle thing, think a helpful thought"""
        for c in list(self.hint_cool):
            self.hint_cool[c] -= 1
            if self.hint_cool[c] <= 0:
                del self.hint_cool[c]
        if self.msg_t > 0:
            return
        x0, y0 = int(self.x - 2) // TILE, int(self.y - 2) // TILE
        x1 = int(self.x + self.pw + 1) // TILE
        y1 = int(self.y + self.ph + 1) // TILE
        for ty in range(max(y0, 0), min(y1, RH - 1) + 1):
            for tx in range(max(x0, 0), min(x1, RW - 1) + 1):
                c = self.tile(tx, ty)
                hint = None
                if c == "D":
                    hint = ("A METAL DOOR! PRESS X WITH THE REMOTE!"
                            if "R" in self.items else
                            "A LOCKED DOOR... FIND THE REMOTE CONTROL!")
                elif c == "G":
                    if any("S" in r for r in ROOMS[self.room]):
                        hint = ("THROW YOUR BALL AT THE RED BUTTON!"
                                if "O" in self.items else
                                "GATE BARS... THAT RED BUTTON MUST OPEN THEM!")
                    elif any("A" in r for r in ROOMS[self.room]):
                        hint = "THE ARCADE MACHINE MUST OPEN THIS GATE!"
                    else:
                        hint = "SEALED BY ALTAR MAGIC... LIGHT THE 4 FLAMES!"
                elif c == "A":
                    hint = "AN OLD ARCADE MACHINE! PRESS UP TO PLAY!"
                elif c == "K" and "pink" not in self.flames:
                    hint = "A COZY CAMPFIRE... IF ONLY IT WERE LIT!"
                elif c == "B":
                    hint = ("CRACKED ROCKS! ZAP THEM WITH X!"
                            if "L" in self.items else
                            "CRACKED ROCKS... TOO TOUGH FOR BUNNY PAWS!")
                elif c == "H" and not (self.uv_on and "U" in self.items):
                    hint = "BONK! SOMETHING INVISIBLE IS HERE..."
                if hint and c not in self.hint_cool:
                    self.hint_cool[c] = 300
                    self.say(hint)
                    return

    def sparkle(self, x, y, col, n=8):
        for i in range(n):
            a = i * math.tau / n
            self.parts.append([x, y, math.cos(a) * 1.5, math.sin(a) * 1.5 - 0.5, 18, col])

    # --------------------------------------------------------
    #   using your items
    # --------------------------------------------------------
    def use_item(self):
        if not self.items:
            return
        item = self.items[self.sel]
        if item == "U":
            self.uv_on = not self.uv_on
            pyxel.play(3, 6)
        elif item == "L":
            self.fire_laser()
        elif item == "R":
            was_open = self.room in self.doors_open
            has_door = any("D" in row for row in ROOMS[self.room])
            if was_open:
                self.doors_open.discard(self.room)
            else:
                self.doors_open.add(self.room)
            pyxel.play(3, 5)
            if has_door:
                self.say("KA-CHUNK!")
        elif item == "O":
            if self.ball is None:
                if btn_down():
                    # DOWN + X = DROP the ball straight down on somebody!
                    self.ball = [self.x + 2, self.y + 5, 0.0, 1.2, 0]
                else:
                    up = 1.4 if btn_up() else 1.0
                    self.ball = [self.x + 2, self.y,
                                 self.facing * BALL_ZOOM / up, -BALL_POP * up, 0]
                pyxel.play(3, 4)
        elif item == "W":
            if len(self.bubbles) < 3:
                self.bubbles.append([self.x + 3 + self.facing * 7, self.y + 3.0, 0])
                pyxel.play(3, 12)

    def fire_laser(self):
        pyxel.play(3, 3)
        if btn_up():
            dx, dy = 0, -1
        elif btn_down():
            dx, dy = 0, 1
        else:
            dx, dy = self.facing, 0
        tx = int(self.x + self.pw / 2) // TILE
        ty = int(self.y + self.ph / 2) // TILE
        x1 = tx * TILE + 4
        y1 = ty * TILE + 4
        for step in range(40):
            tx += dx
            ty += dy
            if not (0 <= tx < RW and 0 <= ty < RH):
                break
            if self.zap_moon_rock(tx * TILE + 4, ty * TILE + 4):
                break
            self.zap_critter(tx * TILE + 4, ty * TILE + 4)
            c = self.tile(tx, ty)
            if c == "B":
                self.smash_blocks(tx, ty)
                break
            if c in SOLID or c in "DG":
                self.sparkle(tx * TILE + 4, ty * TILE + 4, 10, 5)
                break
        self.beams.append([x1, y1, tx * TILE + 4, ty * TILE + 4, 8])

    def zap_critter(self, px, py):
        """ZAP! the laser beam frazzles every critter it touches"""
        for e in list(self.enemies):
            if abs(px - e[1] - 4) < 8 and abs(py - e[2] - 4) < 8:
                self.enemies.remove(e)
                self.sparkle(e[1] + 4, e[2] + 4, 10, 8)
                pyxel.play(3, 13)
                self.say("ZAP!!")

    def smash_blocks(self, tx, ty):
        """break this cracked block AND all its cracked friends!"""
        todo = [(tx, ty)]
        while todo:
            bx, by = todo.pop()
            key = (self.room, bx, by)
            if key in self.broken or self.raw(bx, by) != "B":
                continue
            self.broken.add(key)
            self.sparkle(bx * TILE + 4, by * TILE + 4, 13, 6)
            todo += [(bx + 1, by), (bx - 1, by), (bx, by + 1), (bx, by - 1)]
        pyxel.play(3, 5)

    # --------------------------------------------------------
    #   the bouncy ball
    # --------------------------------------------------------
    def ball_solid(self, px, py):
        tx, ty = int(px) // TILE, int(py) // TILE
        if not (0 <= tx < RW and 0 <= ty < RH):
            return True
        return self.is_solid(tx, ty)

    def update_ball(self):
        if self.ball is None:
            return
        b = self.ball
        b[4] += 1
        b[3] = min(b[3] + GRAVITY, 6.0)
        # sideways
        b[0] += b[2]
        if self.ball_solid(b[0] + (2 if b[2] > 0 else -2), b[1]):
            b[0] -= b[2]
            b[2] = -b[2] * BALL_BOUNCE
        # up and down
        b[1] += b[3]
        if self.ball_solid(b[0], b[1] + (2 if b[3] > 0 else -2)):
            b[1] -= b[3]
            if abs(b[3]) > 1:
                pyxel.play(3, 4)
            b[3] = -b[3] * BALL_BOUNCE
            b[2] *= 0.98
        # did it bonk the big red button? (getting close counts!)
        if self.room not in self.gates_open:
            btx, bty = int(b[0]) // TILE, int(b[1]) // TILE
            for sy in range(bty - 1, bty + 2):
                for sx in range(btx - 1, btx + 2):
                    if self.raw(sx, sy) == "S":
                        dx = b[0] - (sx * TILE + 4)
                        dy = b[1] - (sy * TILE + 4)
                        if dx * dx + dy * dy < 150:
                            self.gates_open.add(self.room)
                            pyxel.play(2, 6)
                            self.say("CLICK! SOMETHING OPENED...")
                            self.sparkle(sx * TILE + 4, sy * TILE + 4, 11, 12)
        # bunny catches the ball
        if b[4] > 15 and abs(b[0] - self.x - 3) < 6 and abs(b[1] - self.y - 4) < 6:
            self.ball = None
            return
        if b[4] > 600 or b[1] > H + 8:
            self.ball = None

    def update_parts(self):
        keep = []
        for p in self.parts:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += 0.05
            p[4] -= 1
            if p[4] > 0:
                keep.append(p)
        self.parts = keep

    # --------------------------------------------------------
    #   saving and loading (touch a telephone to save!)
    # --------------------------------------------------------
    def save_file(self, slot):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "save_" + str(slot) + ".json")

    def save_game(self):
        r, x, y = self.respawn
        data = {
            "taken": [[list(k[0]), k[1], k[2]] for k in self.taken],
            "broken": [[list(k[0]), k[1], k[2]] for k in self.broken],
            "gates": [list(k) for k in self.gates_open],
            "doors": [list(k) for k in self.doors_open],
            "visited": [list(k) for k in self.visited],
            "mini_dead": [list(k) for k in self.mini_dead],
            "found": [[list(k[0]), k[1], k[2]] for k in self.found],
            "items": self.items, "sel": self.sel, "carrots": self.carrots,
            "gold": self.gold, "flames": sorted(self.flames),
            "fat_fed": self.fat_fed, "boss_beaten": self.boss_beaten,
            "arcade_done": self.arcade_done,
            "layer2": self.layer2, "moon_beaten": self.moon_beaten,
            "hearts": self.hearts, "max_hearts": self.max_hearts,
            "respawn": [list(r), x, y],
        }
        try:
            with open(self.save_file(self.slot), "w") as f:
                json.dump(data, f)
        except OSError:
            pass   # (on the web version, saves only last while you play)

    def read_save(self, slot):
        try:
            with open(self.save_file(slot)) as f:
                return json.load(f)
        except (OSError, ValueError):
            return None

    def start_slot(self, slot):
        data = self.read_save(slot)
        self.reset()
        self.slot = slot
        if data:
            self.taken = {(tuple(k[0]), k[1], k[2]) for k in data["taken"]}
            self.broken = {(tuple(k[0]), k[1], k[2]) for k in data["broken"]}
            self.gates_open = {tuple(k) for k in data["gates"]}
            self.doors_open = {tuple(k) for k in data["doors"]}
            self.visited = {tuple(k) for k in data["visited"]}
            self.mini_dead = {tuple(k) for k in data["mini_dead"]}
            self.items = data["items"]
            self.sel = min(data["sel"], len(self.items) - 1) if self.items else 0
            self.carrots = data["carrots"]
            self.gold = data["gold"]
            self.flames = set(data["flames"])
            self.fat_fed = data["fat_fed"]
            self.boss_beaten = data["boss_beaten"]
            self.arcade_done = data["arcade_done"]
            self.hearts = data["hearts"]
            self.max_hearts = data["max_hearts"]
            # (older saves were made before the secret second game existed)
            self.found = {(tuple(k[0]), k[1], k[2]) for k in data.get("found", [])}
            self.layer2 = data.get("layer2", False)
            self.moon_beaten = data.get("moon_beaten", False)
            r, x, y = data["respawn"]
            self.respawn = (tuple(r), x, y)
            self.go_room(tuple(r), x, y)
        self.state = "play"

    # --------------------------------------------------------
    #   creatures!
    # --------------------------------------------------------
    def tile_near(self, char):
        x0, y0 = int(self.x - 2) // TILE, int(self.y - 2) // TILE
        x1 = int(self.x + self.pw + 1) // TILE
        y1 = int(self.y + self.ph + 1) // TILE
        for ty in range(max(y0, 0), min(y1, RH - 1) + 1):
            for tx in range(max(x0, 0), min(x1, RW - 1) + 1):
                if self.raw(tx, ty) == char:
                    return True
        return False

    def bump_player(self, from_x):
        """ouch! bounce the bunny away and lose a heart"""
        if self.inv_t > 0:
            return
        self.inv_t = 60
        self.vy = -2.5
        self.kb_vx = 3.0 if self.x + self.pw / 2 > from_x else -3.0
        pyxel.play(3, 11)
        self.hearts -= 1
        if self.hearts <= 0:
            r, x, y = self.respawn
            self.hearts = self.max_hearts
            self.go_room(r, x, y)
            self.inv_t = 90
            self.kb_vx = 0.0
            self.vy = 0.0
            self.say("YOU FAINTED! WHEW... SAFE AGAIN!")

    def update_enemies(self):
        for e in list(self.enemies):
            kind, ex, ey, d = e
            speed = HEDGEHOG_SPEED if kind == "E" else WORM_SPEED
            nx = ex + d * speed
            front = nx + 7 if d > 0 else nx
            ftx, fty = int(front) // TILE, int(ey + 4) // TILE
            turn = nx < 2 or nx > W - 10
            if not turn and self.is_solid(ftx, fty):
                turn = True
            if not turn:
                below = self.tile(ftx, int(ey + 9) // TILE)
                if below not in SOLID and below not in "DG=":
                    turn = True
            if not turn and self.fat and self.fat_mode == "" and \
                    self.fat[0] - 8 < nx < self.fat[0] + 24:
                turn = True
            if turn:
                e[3] = -d
            else:
                e[1] = nx
            # bonk it with the ball!
            if self.ball and abs(self.ball[0] - e[1] - 4) < 8 and \
                    abs(self.ball[1] - e[2] - 4) < 8:
                self.enemies.remove(e)
                self.sparkle(e[1] + 4, e[2] + 4, 11)
                pyxel.play(3, 13)
                self.ball[3] = -2.5
                continue
            # ouch! ...unless you are HUGE and land right on top of it
            if (e[1] < self.x + self.pw and e[1] + 8 > self.x
                    and e[2] < self.y + self.ph and e[2] + 8 > self.y):
                if self.big_t > 0 and self.vy > 0 and self.y + self.ph < e[2] + 7:
                    self.enemies.remove(e)
                    self.sparkle(e[1] + 4, e[2] + 4, 11)
                    pyxel.play(3, 13)
                    self.vy = -JUMP_POWER * 0.7      # boing! bounce back up
                    self.say("SQUASH!! BIG BUNNY STOMP!")
                else:
                    self.bump_player(e[1] + 4)

    def update_fat(self):
        if self.fat is None:
            return
        fx, fy = self.fat[0], self.fat[1]
        if self.fat_mode == "":
            # he is a very solid bunny
            if (fx < self.x + self.pw and fx + 24 > self.x
                    and fy < self.y + self.ph and fy + 24 > self.y):
                if self.gold:
                    self.gold = False
                    self.fat_fed = True   # he never forgets a good meal
                    self.fat_mode = "eating"
                    self.fat_t = 150
                    self.say("MUNCH MUNCH MUNCH... OHHH SO YUMMY!!")
                elif self.x + self.pw / 2 < fx + 12:
                    self.x = fx - self.pw
                else:
                    self.x = fx + 24.0
            elif "F" not in self.hint_cool and self.msg_t == 0 and \
                    abs(self.x - fx) < 44:
                self.hint_cool["F"] = 300
                self.say("SO HUNGRY... BRING ME SOMETHING GOLDEN AND YUMMY!")
        elif self.fat_mode == "eating":
            self.fat_t -= 1
            if self.fat_t % 25 == 0:
                pyxel.play(3, 1)
                self.sparkle(fx + 12, fy + 16, 9, 4)
            if self.fat_t <= 0:
                self.fat_mode = "leaving"
                self.say("THANK YOU LITTLE BUNNY! COME THROUGH!")
        elif self.fat_mode == "leaving":
            self.fat[0] -= 0.5
            if self.fat[0] < -20:
                self.sparkle(12, fy + 12, 7)
                self.fat = None
                self.fat_fed = True

    def update_boss(self):
        b = self.boss
        if b is None:
            return
        if b["dead"] > 0:
            b["dead"] -= 1
            if b["dead"] % 4 == 0:
                self.parts.append([b["x"] + 12.0, b["y"] + 12.0,
                                   math.sin(b["dead"]) * 2, -1.5, 25, 14])
            if b["dead"] == 0:
                self.boss = None
                self.boss_beaten = True
                self.flame_drop = [b["x"] + 12.0, 134.0, "pink"]
                pyxel.play(2, 7)
                self.say("HE DROPPED SOMETHING PINK AND FLICKERY...")
            return
        if b["hurt"] > 0:
            b["hurt"] -= 1
        b["t"] -= 1
        if b["y"] >= 120 and b["t"] <= 0:
            angry = BOSS_HITS - b["hp"]
            b["vy"] = -4.5 - angry * 0.4
            b["vx"] = (1.1 + angry * 0.4) * (1 if self.x > b["x"] else -1)
            b["t"] = 55 - angry * 10
            pyxel.play(3, 14)
        b["vy"] = min(b["vy"] + GRAVITY, 6)
        b["x"] = max(32.0, min(b["x"] + b["vx"], W - 32.0))
        b["y"] += b["vy"]
        if b["y"] >= 120:
            b["y"], b["vy"] = 120.0, 0.0
            b["vx"] *= 0.5
        # bonk him with the ball!
        if self.ball and b["hurt"] == 0 and \
                b["x"] - 2 < self.ball[0] < b["x"] + 26 and \
                b["y"] - 2 < self.ball[1] < b["y"] + 26:
            b["hp"] -= 1
            b["hurt"] = 45
            self.ball[2] = -self.ball[2]
            self.ball[3] = -3.0
            self.sparkle(b["x"] + 12, b["y"] + 12, 8)
            pyxel.play(2, 14)
            if b["hp"] <= 0:
                b["dead"] = 100
                self.say("THE EVIL BUNNY GIVES UP! HOORAY!!")
            else:
                self.say("BONK! " + str(b["hp"]) + " MORE!")
        # watch out for him!
        elif (b["x"] < self.x + self.pw and b["x"] + 24 > self.x
              and b["y"] < self.y + self.ph and b["y"] + 24 > self.y):
            self.bump_player(b["x"] + 12)

    def update_mini(self):
        """the four flame guardians, each with their own tricks!"""
        m = self.mini
        if m is None:
            return
        cfg = m["cfg"]
        kind = cfg["kind"]
        size = 8 if kind == "rat" else 16
        if m["hurt"] > 0:
            m["hurt"] -= 1
        m["t"] -= 1
        spiky = False
        if kind in ("tomato", "rat"):
            ground = 120.0 - size
            m["vy"] = min(m["vy"] + GRAVITY, 6)
            m["y"] += m["vy"]
            m["x"] = max(8.0, min(m["x"] + m["vx"], W - size - 8))
            if m["y"] >= ground:
                m["y"], m["vy"] = ground, 0.0
                m["vx"] *= 0.5
                if m["t"] <= 0:
                    if kind == "rat":
                        toward = 1 if self.x > m["x"] else -1
                        near = abs(self.x - m["x"]) < 70
                        m["vx"] = (-toward if near else toward) * 2.2
                        m["vy"] = -3.6
                        m["t"] = 32
                    else:
                        m["vx"] = 1.4 if self.x > m["x"] else -1.4
                        m["vy"] = -4.6
                        m["t"] = 50
                        pyxel.play(3, 4)
        elif kind == "thorn":
            m["phase"] = (m["phase"] + 1) % 130
            spiky = m["phase"] < 50
            m["x"] += m["vx"]
            if m["x"] < 110 or m["x"] > W - 34:
                m["vx"] = -m["vx"]
        elif kind == "bat":
            if m["t"] <= 0:
                m["dive"] = not m["dive"]
                m["t"] = 80
                pyxel.play(3, 14)
            base = 108.0 if m["dive"] else 46.0
            m["y"] += (base + math.sin(pyxel.frame_count / 14) * 10 - m["y"]) * 0.08
            m["x"] += max(-1.0, min((self.x - m["x"]) * 0.02, 1.0))
            m["x"] = max(24.0, min(m["x"], W - 40))
        # bonk the guardian with the ball!
        if self.ball and m["hurt"] == 0 and not spiky and \
                m["x"] - 2 < self.ball[0] < m["x"] + size + 2 and \
                m["y"] - 2 < self.ball[1] < m["y"] + size + 2:
            m["hp"] -= 1
            m["hurt"] = 40
            self.ball[2] = -self.ball[2]
            self.ball[3] = -3.0
            self.sparkle(m["x"] + size / 2, m["y"] + size / 2,
                         FLAME_COLORS[cfg["flame"]])
            pyxel.play(2, 14)
            if m["hp"] <= 0:
                self.mini = None
                self.mini_dead.add(self.room)
                self.flame_drop = [float(cfg["fx"]), float(cfg["fy"]), cfg["flame"]]
                if kind == "rat":
                    self.say("SQUEAK SQUEAK! OKAY OKAY, TAKE IT!")
                else:
                    self.say(cfg["name"] + " IS BEATEN!!")
                return
            self.say("BONK! " + str(m["hp"]) + " MORE!")
        # too spiky! too bouncy! watch out!
        elif (m["x"] < self.x + self.pw and m["x"] + size > self.x
              and m["y"] < self.y + self.ph and m["y"] + size > self.y):
            self.bump_player(m["x"] + size / 2)

    # --------------------------------------------------------
    #   THE MOON BUNNY!!  (the very last secret boss)
    #
    #   1. she hides behind spinning MOON ROCKS -> ZAP them (LASER GUN)
    #   2. she turns INVISIBLE -> switch on the UV LIGHT, then BONK her
    #   3. she puts on a HELMET -> bonk her on the HEAD from up above
    #      (blow a bubble, ride it up, and drop the ball on her!)
    # --------------------------------------------------------
    def moon_rock_pos(self, i):
        """where is moon rock number i right now?"""
        m = self.moon
        a = m["spin"] + i * math.tau / max(1, MOON_ROCKS)
        return m["x"] + 16 + math.cos(a) * 26, m["y"] + 16 + math.sin(a) * 26

    def zap_moon_rock(self, px, py):
        """did the laser beam hit one of the spinning moon rocks?"""
        m = self.moon
        if m is None or m["phase"] != 1:
            return False
        for i in list(m["shield"]):
            rx, ry = self.moon_rock_pos(i)
            if (px - rx) ** 2 + (py - ry) ** 2 < 90:
                m["shield"].remove(i)
                self.sparkle(rx, ry, 13, 10)
                pyxel.play(2, 6)
                if m["shield"]:
                    self.say("CRACK! " + str(len(m["shield"]))
                             + " MOON ROCKS TO GO!")
                else:
                    m["phase"] = 2
                    m["hp"] = MOON_HITS_UV
                    m["hurt"] = 45
                    m["t"] = 70
                    pyxel.play(2, 14)
                    self.say("POOF!! SHE VANISHED! TURN ON YOUR UV LIGHT!")
                return True
        return False

    def moon_seen(self):
        """when she is invisible, only the UV light can show her!"""
        m = self.moon
        return (m["phase"] != 2 or m["hurt"] > 0
                or (self.uv_on and "U" in self.items))

    def update_moon(self):
        m = self.moon
        if m is None:
            return
        t = pyxel.frame_count
        if m["dead"] > 0:                 # awww, she is a nice bunny after all
            m["dead"] -= 1
            m["y"] = min(m["y"] + 0.6, 88.0)
            if m["dead"] % 3 == 0:
                self.parts.append([m["x"] + 16.0, m["y"] + 16.0,
                                   math.sin(m["dead"]) * 2.2, -1.6, 26,
                                   [7, 6, 12][m["dead"] % 3]])
            if m["dead"] == 0:
                self.moon = None
                self.moon_stage = None
                self.moon_beaten = True
                self.start_party(true_end=True)
            return
        if m["hurt"] > 0:
            m["hurt"] -= 1
        if m["clang"] > 0:
            m["clang"] -= 1
        m["spin"] += 0.045
        m["t"] -= 1
        # a little tip if you get stuck on a phase for a while
        m["tip"] += 1
        if m["tip"] == 220 and m["phase"] == 1:
            self.say("HOLD UP AND PRESS X - SHOOT YOUR LASER AT THE SKY!")
        elif m["tip"] == 200 and m["phase"] == 3:
            self.say("STAND ON THE TREE ROOTS AND WAIT FOR HER TO RUN UNDER!")
        elif m["tip"] == 400 and m["phase"] == 3:
            self.say("HOLD DOWN AND PRESS X TO DROP THE BALL ON HER HEAD!")
        elif m["tip"] == 700 and m["phase"] == 3:
            self.say("OR BLOW A BUBBLE AND RIDE IT UP OVER HER!")
        # remember how far we got (in case we fall down the hole!)
        if m["phase"] > 0:
            self.moon_stage = (m["phase"], m["hp"], list(m["shield"]))
        if m["phase"] == 0:               # she climbs out of the cracked moon
            m["y"] += 0.5
            if m["y"] >= 30:
                m["phase"] = 1
                m["t"] = 70
                self.say("THE MOON BUNNY! ZAP HER MOON ROCKS WITH THE LASER!")
            return
        if m["phase"] in (1, 2):          # floating in the sky, tossing rocks
            m["x"] += m["vx"]
            if m["x"] < 8 or m["x"] > W - 40:
                m["vx"] = -m["vx"]
            # she always drifts back over your head, so you never have to
            # chase her across the rabbit hole
            chase = 0.03 if m["phase"] == 2 else 0.02
            m["x"] += max(-0.9, min((self.x - m["x"] - 13) * chase, 0.9))
            home = 32.0 if m["phase"] == 1 else 62.0
            m["y"] += (home + math.sin(t / 24) * 9 - m["y"]) * 0.06
            if m["t"] <= 0:
                m["t"] = 75 if m["phase"] == 1 else 95
                aim = (self.x - m["x"] - 13) * 0.02
                self.rocks.append([m["x"] + 16.0, m["y"] + 26.0, 0.0,
                                   max(-1.2, min(aim, 1.2))])
                pyxel.play(3, 14)
        else:                             # HELMET ON! she charges and charges
            m["y"] = min(m["y"] + 2.0, 88.0)
            if m["y"] >= 88.0 and m["t"] <= 0:
                m["x"] += m["vx"]
                if m["x"] < 6 or m["x"] > W - 38:
                    m["vx"] = -m["vx"]
                    m["t"] = 30            # a little puff... then ZOOM again
                    pyxel.play(3, 5)
                    self.sparkle(m["x"] + 16, 116, 13, 5)
        self.bonk_moon()
        if (m["x"] + 5 < self.x + self.pw and m["x"] + 27 > self.x
                and m["y"] + 4 < self.y + self.ph and m["y"] + 30 > self.y):
            self.bump_player(m["x"] + 16)

    def bonk_moon(self):
        """throw the bouncy ball at her - but only the RIGHT way works!"""
        m = self.moon
        b = self.ball
        if b is None or m["hurt"] > 0 or m["phase"] == 0:
            return
        if not (m["x"] - 2 < b[0] < m["x"] + 34
                and m["y"] - 2 < b[1] < m["y"] + 34):
            return
        clank = None
        if m["phase"] == 1:
            clank = "CLANG! THE MOON ROCKS ARE TOO HARD! USE YOUR LASER!"
        elif m["phase"] == 3 and not (b[3] > 0 and b[1] < m["y"] + 18):
            clank = "CLANG! GET ABOVE HER - THEN HOLD DOWN AND PRESS X!"
        if clank:
            b[2] = -b[2]
            b[3] = -3.0
            self.sparkle(b[0], b[1], 13, 5)
            pyxel.play(3, 5)
            if m["clang"] == 0:
                m["clang"] = 90
                self.say(clank)
            return
        m["hp"] -= 1
        m["hurt"] = 45
        b[2] = -b[2]
        b[3] = -3.5
        self.sparkle(m["x"] + 16, m["y"] + 16, 7, 12)
        pyxel.play(2, 14)
        if m["hp"] > 0:
            if m["phase"] == 2:       # OOF! she reels back up into the sky
                m["y"] = max(18.0, m["y"] - 22.0)
                m["vx"] = -m["vx"]
            self.say("BONK! " + str(m["hp"]) + " MORE!")
        elif m["phase"] == 2:
            m["phase"] = 3
            m["hp"] = MOON_HITS_TOP
            m["hurt"] = 50
            m["t"] = 40
            m["tip"] = 0
            m["vx"] = MOON_SPEED if self.x < m["x"] else -MOON_SPEED
            self.say("A HELMET! GET ABOVE HER - HOLD DOWN AND PRESS X!")
        else:
            m["dead"] = 110
            m["vx"] = 0.0
            pyxel.play(2, 7)
            self.say("THE MOON BUNNY GIVES UP! SHE ONLY WANTED TO PLAY!")

    def update_rocks(self):
        """the moon rocks she throws come whistling down"""
        keep = []
        for r in self.rocks:
            r[2] = min(r[2] + GRAVITY * 0.9, 5.0)
            r[1] += r[2]
            r[0] += r[3]
            if r[1] >= 117:
                self.sparkle(r[0], 117, 13, 7)
                pyxel.play(3, 5)
                continue
            if abs(r[0] - self.x - 3) < 7 and abs(r[1] - self.y - 4) < 7:
                self.bump_player(r[0])
            keep.append(r)
        self.rocks = keep

    def draw_moon(self):
        m = self.moon
        if m is None:
            return
        t = pyxel.frame_count
        # her shadow slides along the grass - handy when she is invisible!
        if m["phase"] in (1, 2):
            pyxel.elli(m["x"] + 6, 116, 22, 5, 0)
        if self.moon_seen() and (m["hurt"] // 3) % 2 == 0:
            pyxel.circb(m["x"] + 16, m["y"] + 16, 20 + (t // 6) % 3,
                        12 if m["phase"] == 2 else 6)
            pyxel.blt(m["x"] + 12, m["y"] + 12, 0, SPR_MOON, 0,
                      8 if self.x > m["x"] else -8, 8, 0, scale=4)
            if m["phase"] == 3:                    # the moon rock helmet!
                pyxel.rect(m["x"] + 5, m["y"] + 3, 22, 6, 13)
                pyxel.rectb(m["x"] + 5, m["y"] + 3, 22, 6, 6)
                pyxel.pset(m["x"] + 9, m["y"] + 5, 7)
                # standing up above her? here is your target - DROP IT HERE!
                if self.y + self.ph <= m["y"] + 4:
                    pyxel.circb(m["x"] + 16, m["y"] + 6, 9 + (t // 4) % 3, 10)
        for i in m["shield"]:                      # the spinning moon rocks
            rx, ry = self.moon_rock_pos(i)
            pyxel.circ(rx, ry, 4, 13)
            pyxel.circb(rx, ry, 4, 6)
            pyxel.pset(rx - 1, ry - 1, 7)
        for r in self.rocks:
            pyxel.circ(r[0], r[1], 3, 13)
            pyxel.pset(r[0] - 1, r[1] - 1, 6)
        if m["dead"] == 0 and m["phase"] >= 2:     # how many bonks to go?
            for i in range(m["hp"]):
                pyxel.circ(202 + i * 10, 42, 3, 13)
                pyxel.pset(201 + i * 10, 41, 7)

    def draw_home_bunnies(self):
        """every bunny you found is waiting for you by the big tree"""
        t = pyxel.frame_count
        spots = [12, 26, 58, 72, 86, 100, 140, 156, 172, 200, 216, 190]
        for i in range(len(self.found)):
            bx = spots[i % len(spots)] + (i // len(spots)) * 5
            hop = abs(math.sin(t / 9 + i * 1.3)) * 5
            pyxel.pal(14, HIDER_COLORS[i % len(HIDER_COLORS)])
            pyxel.blt(bx, 112 - hop, 0,
                      SPR_WALK if (t // 5 + i) % 2 else SPR_STAND, 0,
                      8 if bx < 120 else -8, 8, 0)
            pyxel.pal()

    def update_flames(self):
        f = self.flame_drop
        if f and abs(self.x + 3 - f[0]) < 9 and abs(self.y + 4 - f[1]) < 11:
            self.flames.add(f[2])
            self.flame_drop = None
            pyxel.play(2, 2)
            self.sparkle(f[0], f[1], FLAME_COLORS[f[2]], 12)
            if f[2] == "pink":
                self.say("THE PINK FLAME! TAKE IT HOME TO THE BIG TREE!")
            else:
                n = len(self.flames & {"red", "yellow", "green", "blue"})
                self.say("THE " + f[2].upper() + " FLAME! " + str(n) + " OF 4!")

    def start_party(self, true_end=False):
        self.state = "party"
        self.party_t = 0
        self.true_end = true_end
        self.parts = []
        self.rocks = []
        self.moon = None
        for ty, row in enumerate(ROOMS[(1, 0)]):
            if "K" in row:
                self.fire_pos = (row.index("K") * TILE + 4, ty * TILE + 3)
        # everybody came to dance! (x on the grass, and their color)
        spots = [8, 24, 60, 76, 92, 110, 128, 146, 166, 186, 206]
        cols = [8, 9, 10, 11, 12, 2, 15, 3, 6, 13, 7]
        self.party_bunnies = [{"x": float(x), "y": 112.0, "col": c, "go": 0,
                               "gone": False} for x, c in zip(spots, cols)]
        # the campfire is home now - you never have to walk all the way
        # back from the caves again, whatever happens
        self.respawn = ((1, 0), 60.0, 112.0)
        self.save_game()
        self.play_music(1)

    def update_party(self):
        self.party_t += 1
        # at the ALL-CARROTS party there is NO restart button - this is the
        # night the secret happens, and nobody should undo it by accident!
        secret_night = self.carrots >= TOTAL_CARROTS and not self.true_end
        if pyxel.btnp(pyxel.KEY_R) and not secret_night:
            self.reset()
            self.state = "title"
            return
        if pyxel.frame_count % (7 if self.true_end else 14) == 0:
            fx = random.uniform(20, 220)
            fy = random.uniform(12, 66)
            col = random.choice([8, 9, 10, 11, 12, 14, 7])
            for i in range(14):
                a = i * math.tau / 14
                self.parts.append([fx, fy, math.cos(a) * 1.8,
                                   math.sin(a) * 1.8, 22, col])
        self.update_parts()
        if self.true_end:
            if self.party_t > 150 and btnp_start():
                self.leave_party()
            return
        if self.carrots < TOTAL_CARROTS:
            # no secret this time... but you can go back and keep looking!
            if self.party_t > 150 and btnp_start():
                self.leave_party()
            return
        # ---- THE SECRET! one by one they all sneak off down the hole ----
        if self.party_t == PARTY_DANCE:
            for i, b in enumerate(self.party_bunnies):
                b["go"] = PARTY_DANCE + 40 + i * 14
        if self.party_t > PARTY_DANCE:
            for b in self.party_bunnies:
                if b["gone"] or self.party_t < b["go"]:
                    continue
                if abs(b["x"] - 117) > 2.5:
                    b["x"] += 2.5 if b["x"] < 117 else -2.5
                else:
                    b["y"] += 2.5          # down the rabbit hole they go!
                    if b["y"] > 156:
                        b["gone"] = True
            if all(b["gone"] for b in self.party_bunnies) and btnp_start():
                self.start_layer2()

    def leave_party(self):
        """back to the world - the campfire keeps burning without you"""
        self.state = "play"
        self.fire_cool = 120
        self.go_room((1, 0), 60.0, 112.0)
        if not self.layer2:
            self.say("KEEP LOOKING! EVERY CARROT HIDES A SECRET...")

    def start_layer2(self):
        """THE SECOND GAME! everybody hid and now you must find them"""
        self.layer2 = True
        self.found = set()
        self.state = "play"
        self.fire_cool = 120
        self.hearts = self.max_hearts
        self.respawn = ((1, 0), 88.0, 112.0)
        self.go_room((1, 0), 88.0, 112.0)
        self.say("HIDE AND SEEK! GO FIND ALL " + str(TOTAL_BUNNIES) + " BUNNIES!")
        self.save_game()

    def update_bubbles(self):
        keep = []
        for bub in self.bubbles:
            bub[2] += 3 if bub is self.on_bubble else 1
            bub[1] -= BUBBLE_FLOAT
            bub[0] += math.sin(bub[2] / 9) * 0.3
            tx, ty = int(bub[0]) // TILE, int(bub[1] - 4) // TILE
            popped = bub[2] > 240 or bub[1] < 2 or (
                0 <= ty < RH and 0 <= tx < RW and self.is_solid(tx, ty))
            if popped:
                self.sparkle(bub[0], bub[1], 12, 5)
                pyxel.play(3, 13)
                if self.on_bubble is bub:
                    self.on_bubble = None
            else:
                keep.append(bub)
        self.bubbles = keep

    # --------------------------------------------------------
    #   BRICK BONK! (the arcade game inside the game)
    # --------------------------------------------------------
    def enter_breakout(self):
        self.state = "breakout"
        if self.bk is None or not any(br[2] for br in self.bk["bricks"]):
            bricks = []
            for row in range(4):
                for col in range(8):
                    bricks.append([9 + col * 28, 26 + row * 11, True,
                                   [2, 12, 11, 10][row]])
            self.bk = {"px": 104.0, "bx": 120.0, "by": 126.0,
                       "vx": 1.6, "vy": -2.2, "bricks": bricks}

    def update_breakout(self):
        if btnp_map():
            self.state = "play"
            return
        bk = self.bk
        if btn_left():
            bk["px"] = max(4, bk["px"] - 3)
        if btn_right():
            bk["px"] = min(W - 36, bk["px"] + 3)
        bk["bx"] += bk["vx"]
        bk["by"] += bk["vy"]
        if bk["bx"] < 4 or bk["bx"] > W - 4:
            bk["vx"] = -bk["vx"]
            bk["bx"] += bk["vx"]
            pyxel.play(3, 4)
        if bk["by"] < 16:
            bk["vy"] = abs(bk["vy"])
            pyxel.play(3, 4)
        # the log paddle (with a brave bunny riding it!)
        if bk["vy"] > 0 and 138 <= bk["by"] <= 143 and \
                bk["px"] - 3 <= bk["bx"] <= bk["px"] + 35:
            bk["vy"] = -abs(bk["vy"])
            bk["vx"] = (bk["bx"] - bk["px"] - 16) / 7
            pyxel.play(3, 4)
        # bonk the glowing bricks!
        for br in bk["bricks"]:
            if br[2] and br[0] <= bk["bx"] <= br[0] + 26 and \
                    br[1] <= bk["by"] <= br[1] + 9:
                br[2] = False
                bk["vy"] = -bk["vy"]
                pyxel.play(3, 6)
                break
        if bk["by"] > H + 6:   # whoops! here comes another ball
            bk["bx"], bk["by"] = bk["px"] + 16, 126.0
            bk["vx"], bk["vy"] = 1.6, -2.2
        if not any(br[2] for br in bk["bricks"]):
            self.arcade_done = True
            self.gates_open.add(self.room)
            pyxel.play(2, 2)
            self.say("YOU WIN! SOMETHING CLUNKED OPEN...")
            self.state = "play"

    def draw_breakout(self):
        pyxel.cls(0)
        pyxel.rectb(2, 14, W - 4, H - 16, 1)
        for ox, oy, col in ((1, 1, 2), (0, 0, 12)):
            pyxel.text(98 + ox, 4 + oy, "BRICK BONK!", col)
        bk = self.bk
        for bx, by, alive, col in bk["bricks"]:
            if alive:
                pyxel.rect(bx, by, 26, 9, col)
                pyxel.rectb(bx, by, 26, 9, 1)
        pyxel.rect(bk["px"], 140, 32, 4, 4)
        pyxel.blt(bk["px"] + 12, 132, 0, SPR_STAND, 0, 8, 8, 0)
        pyxel.circ(bk["bx"], bk["by"], 2, 8)
        pyxel.pset(bk["bx"] - 1, bk["by"] - 1, 7)
        pyxel.text(4, 4, "M = QUIT", 5)

    def draw_critters(self):
        t = pyxel.frame_count
        for kind, ex, ey, d in self.enemies:
            spr = SPR_HEDGE if kind == "E" else SPR_WORM
            wig = (t // 6 + int(ex)) % 2 if kind == "w" else 0
            pyxel.blt(ex, ey - wig, 0, spr, 0, 8 if d > 0 else -8, 8, 0)
        if self.fat:
            fx, fy = self.fat[0], self.fat[1]
            bob = 0
            if self.fat_mode == "eating":
                bob = (t // 3) % 2
            if self.fat_mode == "leaving":
                bob = ((t // 4) % 2) * 2
            w = -8 if self.fat_mode == "leaving" else 8
            pyxel.blt(fx + 8, fy + 8 - bob, 0, SPR_FAT, 0, w, 8, 0, scale=3)
        b = self.boss
        if b:
            if b["hurt"] % 2 == 0 or b["dead"] > 0:
                w = 8 if self.x > b["x"] else -8
                pyxel.blt(b["x"] + 8, b["y"] + 8, 0, SPR_EVIL, 0, w, 8, 0, scale=3)
            for i in range(b["hp"]):
                pyxel.circ(202 + i * 12, 10, 3, 8)
                pyxel.pset(201 + i * 12, 9, 14)
        for bub in self.bubbles:
            if bub[2] < 180 or (t // 3) % 2:
                pyxel.circb(bub[0], bub[1], 4, 12)
                pyxel.pset(bub[0] - 2, bub[1] - 2, 7)
        m = self.mini
        if m:
            cfg = m["cfg"]
            kind = cfg["kind"]
            if m["hurt"] % 2 == 0:
                if kind == "rat":
                    pyxel.blt(m["x"], m["y"], 0, SPR_RAT, 0,
                              8 if self.x > m["x"] else -8, 8, 0)
                else:
                    spr = {"tomato": SPR_TOMATO, "thorn": SPR_THORN,
                           "bat": SPR_BAT}[kind]
                    w = 8 if self.x > m["x"] else -8
                    if kind == "bat" and (t // 6) % 2:
                        w = -w                               # flap flap!
                    pyxel.blt(m["x"] + 4, m["y"] + 4, 0, spr, 0, w, 8, 0, scale=2)
                if kind == "thorn":
                    if m["phase"] < 50:                      # SPIKY! stay back!
                        for sx in (-2, 6, 14):
                            pyxel.pset(m["x"] + sx + 2, m["y"] - 2, 3)
                            pyxel.pset(m["x"] + sx, m["y"] + 6, 3)
                    else:                                    # soft! bonk it NOW!
                        pyxel.circb(m["x"] + 8, m["y"] + 8,
                                    12 + (t // 4) % 3, 11)
            for i in range(m["hp"]):
                self.draw_heart(202 + i * 10, 6, True)
        f = self.flame_drop
        if f:
            bob = math.sin(t / 9) * 2
            self.draw_flame(f[0], f[1] + bob, FLAME_COLORS[f[2]], big=True)
            pyxel.circb(f[0], f[1] + bob - 2, 8 + (t // 5) % 3, FLAME_COLORS[f[2]])
        self.draw_moon()

    # --------------------------------------------------------
    #   DRAW (the game paints the screen, 30 times a second)
    # --------------------------------------------------------
    def draw(self):
        if self.state == "title":
            self.draw_title()
        elif self.state == "map":
            self.draw_map()
        elif self.state == "breakout":
            self.draw_breakout()
        elif self.state == "slots":
            self.draw_slots()
        elif self.state == "party":
            self.draw_party()
        else:
            self.draw_play()

    def draw_play(self):
        outside = self.room[1] == 0
        pyxel.cls(1 if outside else 0)
        if outside:
            self.draw_night_sky()
        self.draw_room()
        self.draw_fireflies()
        if self.layer2 and self.room == (1, 0):
            self.draw_home_bunnies()
        for x1, y1, x2, y2, t in self.beams:
            pyxel.line(x1, y1, x2, y2, 10 if t % 2 else 8)
            pyxel.circ(x2, y2, 2, 10)
        self.draw_critters()
        if self.ball:
            pyxel.circ(self.ball[0], self.ball[1], 2, 8)
            pyxel.pset(self.ball[0] - 1, self.ball[1] - 1, 7)
        for x, y, _, _, t, col in self.parts:
            pyxel.pset(x, y, col if t % 3 else 7)
        if self.uv_on and "U" in self.items:
            cx, cy = self.x + 3, self.y + 4
            r = UV_SIZE + math.sin(pyxel.frame_count / 5) * 2
            pyxel.circb(cx, cy, r, 2)
            pyxel.circb(cx, cy, r - 3, 1)
            pyxel.circb(cx, cy, 9, 2)
        self.draw_bunny()
        self.draw_hud()

    def draw_night_sky(self):
        for i in range(24):
            sx = (i * 43 + 11) % W
            sy = (i * 29 + 5) % 100
            if (pyxel.frame_count // 9 + i) % 7:
                pyxel.pset(sx, sy, 7 if i % 3 else 6)
        pyxel.circ(204, 22, 9, 7)
        pyxel.circ(199, 19, 8, 1)
        if self.moon is not None or self.moon_beaten:   # somebody came out!
            pyxel.line(205, 14, 209, 22, 1)
            pyxel.line(209, 22, 204, 30, 1)

    def near_bunny(self, tx, ty):
        dx = tx * TILE + 4 - (self.x + 3)
        dy = ty * TILE + 4 - (self.y + 4)
        return dx * dx + dy * dy < UV_SIZE * UV_SIZE

    def draw_room(self):
        t = pyxel.frame_count
        uv = self.uv_on and "U" in self.items
        # ---- up in the daylight rooms, holes are BLACK holes! ----
        if self.room[1] == 0:
            for hx, hy in HOLES[self.room]:
                pyxel.rect(hx * TILE, hy * TILE, 8, 8, 0)
        for ty in range(RH):
            for tx in range(RW):
                c = self.tile(tx, ty)
                px, py = tx * TILE, ty * TILE
                if c == "#":
                    pyxel.rect(px, py, 8, 8, 1)
                    if (tx * 7 + ty * 13) % 5 == 0:
                        pyxel.pset(px + (tx * 3) % 6 + 1, py + (ty * 5) % 6 + 1, 5)
                    if (tx * 11 + ty * 3) % 7 == 0:
                        pyxel.pset(px + (tx * 5) % 7, py + (ty * 7) % 7, 0)
                    if self.raw(tx, ty - 1) not in "#t=":
                        pyxel.line(px, py, px + 7, py, 3)
                        if (tx * 13 + ty) % 4 == 0:
                            pyxel.pset(px + (tx * 3) % 8, py, 11)
                elif c == "=":
                    pyxel.rect(px, py + 2, 8, 3, 4)
                    pyxel.pset(px, py + 3, 9)
                    pyxel.pset(px + 7, py + 3, 9)
                elif c == "t":
                    pyxel.rect(px, py, 8, 8, 4)
                    pyxel.line(px + 2, py, px + 2, py + 7, 2)
                    pyxel.pset(px + 5, py + (ty * 3) % 8, 2)
                elif c == "l":
                    pyxel.rect(px, py, 8, 8, 3)
                    if (tx * 5 + ty * 11) % 4 == 0:
                        pyxel.pset(px + (tx * 7) % 8, py + (ty * 5) % 8, 11)
                elif c == "v":
                    pyxel.line(px + 3, py, px + 3, py + 7, 3)
                    if ty % 2:
                        pyxel.pset(px + 4, py + 2, 11)
                    else:
                        pyxel.pset(px + 2, py + 5, 11)
                elif c == ",":
                    pyxel.pset(px + 2, py + 6, 3)
                    pyxel.pset(px + 4, py + 5, 11)
                    pyxel.pset(px + 6, py + 6, 3)
                    pyxel.line(px + 2, py + 7, px + 6, py + 7, 3)
                elif c == "o":
                    nibbled = (pyxel.frame_count
                               - self.shrooms.get((self.room, tx, ty), -9999) <= 900)
                    if nibbled:
                        pyxel.pset(px + 3, py + 7, 3)   # it will grow back...
                        pyxel.pset(px + 5, py + 7, 12)
                    else:
                        pyxel.rect(px + 3, py + 5, 2, 3, 15)
                        pyxel.circ(px + 4, py + 3, 2, 2)
                        pyxel.pset(px + 3, py + 2, 12)
                        if (t // 8) % 3 == 0:
                            pyxel.circb(px + 4, py + 3, 4, 1)
                elif c == "H":
                    if uv and self.near_bunny(tx, ty):
                        pyxel.rectb(px, py, 8, 8, 2)
                        if (t // 4 + tx) % 2:
                            pyxel.pset(px + 3, py + 3, 12)
                            pyxel.pset(px + 5, py + 5, 12)
                elif c == "m":
                    if uv and self.near_bunny(tx, ty):
                        pyxel.circb(px + 4, py + 4, 3, 2)
                        pyxel.pset(px + 4, py + 4, 12 if (t // 6) % 2 else 7)
                elif c == "B":
                    pyxel.rect(px, py, 8, 8, 13)
                    pyxel.line(px + 2, py + 1, px + 5, py + 6, 0)
                    pyxel.pset(px + 6, py + 2, 0)
                    pyxel.pset(px + 1, py + 5, 0)
                elif c == "D":
                    pyxel.rect(px + 1, py, 6, 8, 4)
                    pyxel.rectb(px + 1, py, 6, 8, 9)
                    pyxel.pset(px + 5, py + 4, 10)
                elif c == "G":
                    for gx in (px + 1, px + 4, px + 7):
                        pyxel.line(gx, py, gx, py + 7, 6)
                elif c == "S":
                    hit = self.room in self.gates_open
                    pyxel.rect(px, py, 8, 2, 13)
                    if hit:
                        pyxel.circ(px + 4, py + 3, 2, 11)
                        pyxel.pset(px + 3, py + 2, 7)
                    else:
                        pyxel.circ(px + 4, py + 4, 3, 8)
                        pyxel.circ(px + 3, py + 3, 1, 14)
                        pyxel.circb(px + 4, py + 4, 5 + (t // 5) % 4,
                                    8 if (t // 8) % 2 else 2)
                elif c == "C":
                    bob = math.sin(t / 9 + tx + ty) * 1.5
                    pyxel.blt(px, py + bob, 0, SPR_CARROT, 0, 8, 8, 0)
                elif c == "*":
                    bob = math.sin(t / 9) * 1.5
                    pyxel.circb(px + 4, py + 4 + bob, 6 + (t // 5) % 3, 9)
                    pyxel.blt(px, py + bob, 0, SPR_GOLD, 0, 8, 8, 0)
                elif c in ITEM_TILES:
                    bob = math.sin(t / 9 + tx) * 1.5
                    pyxel.circb(px + 4, py + 4 + bob, 6 + (t // 6) % 2, 1)
                    pyxel.blt(px, py + bob, 0, SPR_ICON[c], 0, 8, 8, 0)
                elif c == "Y":
                    lit = (1, 4) in self.gates_open
                    pyxel.rect(px - 6, py + 6, 20, 2, 13)
                    pyxel.rect(px + 2, py + 3, 4, 3, 13)
                    for i, name in enumerate(["red", "yellow", "green", "blue"]):
                        bx = px - 5 + i * 6
                        pyxel.rect(bx, py + 4, 3, 2, 5)
                        if name in self.flames or lit:
                            self.draw_flame(bx + 1, py + 2, FLAME_COLORS[name])
                elif c == "K":
                    pyxel.line(px, py + 6, px + 6, py + 7, 4)
                    pyxel.line(px + 1, py + 7, px + 7, py + 5, 4)
                    pyxel.pset(px + 3, py + 5, 4)
                elif c == "T":
                    pyxel.rect(px + 1, py + 2, 6, 6, 8)
                    pyxel.rect(px, py, 8, 2, 2)
                    pyxel.pset(px + 2, py + 4, 7)
                    pyxel.pset(px + 5, py + 4, 7)
                    pyxel.pset(px + 3, py + 6, 0)
                    pyxel.pset(px + 4, py + 6, 0)
                    if self.save_cool > 120 or (t // 20) % 4 == 0:
                        pyxel.text(px + 8, py - 4, "!", 10)
                elif c == "Q":
                    bob = math.sin(t / 9 + tx * 2) * 1.5
                    pyxel.blt(px, py + bob, 0, SPR_BERRY, 0, 8, 8, 0)
                    pyxel.circb(px + 4, py + 4 + bob, 6 + (t // 6) % 2, 8)
                elif c == "A":
                    pyxel.rect(px, py - 6, 8, 14, 5)
                    pyxel.rect(px + 1, py - 4, 6, 5, 0)
                    if self.arcade_done:
                        pyxel.pset(px + 3, py - 2, 11)
                        pyxel.pset(px + 4, py - 2, 11)
                    else:
                        pyxel.pset(px + 2 + (t // 5) % 3, py - 3, 11)
                        pyxel.pset(px + 5 - (t // 7) % 3, py - 2, 8)
                    pyxel.pset(px + 2, py + 3, 8)
                    pyxel.pset(px + 5, py + 3, 10)
                elif c == "b":
                    # a bunny hiding in the SECOND GAME... can you spot it?
                    key = (self.room, tx, ty)
                    if self.layer2 and key not in self.found:
                        peek = 1 if (t // 7 + tx) % 12 == 0 else 0
                        pyxel.pal(14, HIDER_COLORS[HIDE_INDEX[key]
                                                   % len(HIDER_COLORS)])
                        pyxel.blt(px, py - peek, 0,
                                  SPR_WALK if peek else SPR_STAND, 0, 8, 8, 0)
                        pyxel.pal()
                        if (t // 6 + tx * 3) % 24 == 0:
                            pyxel.pset(px + 6, py - 2, 7)    # a tiny twinkle!
                # doors that are open leave a little hinge behind
                if self.raw(tx, ty) == "D" and c == ".":
                    pyxel.rect(px + 1, py, 6, 2, 4)
        # ---- crumbly dug-out edges around the mouth of every hole ----
        if self.room[1] == 0:
            holes = HOLES[self.room]
            for hx, hy in holes:
                if (hx, hy - 1) in holes:
                    continue                        # not the mouth
                px, py = hx * TILE, hy * TILE
                if (hx - 1, hy) not in holes:
                    pyxel.line(px - 2, py, px - 1, py, 0)
                    pyxel.pset(px - 1, py + 1, 0)
                    pyxel.pset(px - 3, py - 1, 4)
                if (hx + 1, hy) not in holes:
                    pyxel.line(px + 8, py, px + 9, py, 0)
                    pyxel.pset(px + 8, py + 1, 0)
                    pyxel.pset(px + 10, py - 1, 4)

    def draw_fireflies(self):
        cx, cy = self.room
        seed = cx * 57 + cy * 131
        t = pyxel.frame_count
        for i in range(6):
            fx = (seed * 31 + i * 97) % 200 + 20 + math.sin(t / 47 + i * 1.7) * 7
            fy = (seed * 17 + i * 61) % 100 + 25 + math.sin(t / 38 + i * 2.3) * 5
            if (t // 7 + i) % 5:
                pyxel.pset(fx, fy, 10 if i % 2 else 9)

    def draw_bunny(self):
        if self.inv_t > 0 and (pyxel.frame_count // 3) % 2:
            return
        if not self.rect_hits(self.x, self.y + 1) and not self.on_platform(self.y):
            spr = SPR_JUMP
        elif self.vx != 0 or self.climbing:
            spr = SPR_WALK if (pyxel.frame_count // 4) % 2 else SPR_STAND
        else:
            spr = SPR_STAND
        w = 8 if self.facing > 0 else -8
        if self.big_t > 0 and not (self.big_t < 45 and (pyxel.frame_count // 3) % 2):
            pyxel.blt(self.x + 1, self.y - 1, 0, spr, 0, w, 8, 0, scale=2)
        else:
            pyxel.blt(self.x - 1, self.y - 1, 0, spr, 0, w, 8, 0)

    def draw_hud(self):
        # carrots up top
        pyxel.blt(2, 1, 0, SPR_CARROT, 0, 8, 8, 0)
        pyxel.text(12, 3, "x " + str(self.carrots), 7)
        if self.gold:
            pyxel.blt(34, 1, 0, SPR_GOLD, 0, 8, 8, 0)
        for i in range(self.max_hearts):
            self.draw_heart(58 + i * 9, 3, i < self.hearts)
        if self.layer2:      # hide and seek! how many did you find?
            pyxel.pal(14, 12)
            pyxel.blt(146, 1, 0, SPR_STAND, 0, 8, 8, 0)
            pyxel.pal()
            pyxel.text(156, 3, str(len(self.found)) + " OF "
                       + str(TOTAL_BUNNIES), 7)
        else:
            for i, name in enumerate(FLAME_ORDER):
                if name in self.flames:
                    self.draw_flame(152 + i * 10, 8, FLAME_COLORS[name])
        # items down below
        for i, item in enumerate(self.items):
            bx = 3 + i * 14
            if i == self.sel:
                pyxel.rectb(bx - 1, 147, 12, 12, 7)
            pyxel.blt(bx + 1, 149, 0, SPR_ICON[item], 0, 8, 8, 0)
        if self.items:
            name = ITEM_NAMES[self.items[self.sel]]
            if self.items[self.sel] == "U" and self.uv_on:
                name += " (ON!)"
            pyxel.text(3 + len(self.items) * 14 + 4, 152, name, 10)
        # message banner
        if self.msg_t > 0:
            tw = len(self.msg) * 4
            pyxel.rect(120 - tw / 2 - 4, 54, tw + 8, 12, 1)
            pyxel.rectb(120 - tw / 2 - 4, 54, tw + 8, 12, 14)
            pyxel.text(120 - tw / 2, 58, self.msg, 7 if self.msg_t % 8 < 6 else 10)

    # --------------------------------------------------------
    #   the map screen
    # --------------------------------------------------------
    def draw_map(self):
        pyxel.cls(0)
        pyxel.text(104, 8, "HIDE AND SEEK!" if self.layer2 else "YOUR MAP", 7)
        cw, ch, hpad, vpad = 26, 18, 6, 4
        x0 = (W - (WORLD_W * cw + (WORLD_W - 1) * hpad)) // 2
        y0 = 20
        for (cx, cy) in ROOMS:
            rx = x0 + cx * (cw + hpad)
            ry = y0 + cy * (ch + vpad)
            if (cx, cy) not in self.visited:
                # a mystery next door...!
                if any((cx + dx, cy + dy) in self.visited
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    pyxel.rectb(rx, ry, cw, ch, 2)
                    pyxel.text(rx + cw // 2 - 1, ry + ch // 2 - 2, "?", 5)
                continue
            pyxel.rect(rx, ry, cw, ch, 1)
            pyxel.rectb(rx, ry, cw, ch, 5)
            if (cx, cy) == self.room:
                if (pyxel.frame_count // 8) % 2:
                    pyxel.rectb(rx, ry, cw, ch, 14)
                pyxel.blt(rx + cw // 2 - 4, ry + ch // 2 - 4, 0, SPR_STAND, 0, 8, 8, 0)
        pyxel.blt(6, 146, 0, SPR_CARROT, 0, 8, 8, 0)
        pyxel.text(16, 148, "x " + str(self.carrots), 7)
        for i, item in enumerate(self.items):
            pyxel.blt(60 + i * 12, 146, 0, SPR_ICON[item], 0, 8, 8, 0)
        if self.layer2:
            pyxel.pal(14, 12)
            pyxel.blt(122, 146, 0, SPR_STAND, 0, 8, 8, 0)
            pyxel.pal()
            pyxel.text(132, 148,
                       str(len(self.found)) + "/" + str(TOTAL_BUNNIES), 7)
        pyxel.text(160, 148, "M = GO BACK", 5)

    # --------------------------------------------------------
    #   title and win screens
    # --------------------------------------------------------
    def draw_title(self):
        pyxel.cls(0)
        self.draw_night_sky()
        t = pyxel.frame_count
        hop = abs(math.sin(t / 12)) * 14
        pyxel.blt(116, 94 - hop, 0, SPR_STAND, 0, 8, 8, 0, scale=4)
        pyxel.rect(0, 124, W, 2, 3)
        for ox, oy, col in ((1, 1, 2), (0, 0, 14)):
            pyxel.text(102 + ox, 40 + oy, "B U N N Y", col)
            pyxel.text(94 + ox, 52 + oy, "M A D N E S S", col)
        if (t // 15) % 2:
            pyxel.text(78, 136, "PRESS SPACE TO HOP IN!", 7)
        pyxel.text(84, 150, "BY HOP AND DAD", 5)

    def draw_flame(self, x, y, col, big=False):
        t = pyxel.frame_count
        fl = (t // 3 + int(x)) % 3
        if big:
            pyxel.circ(x, y - 1, 4, col)
            pyxel.circ(x, y - 5 + fl, 2, col)
            pyxel.circ(x, y, 2, 7)
        else:
            pyxel.circ(x, y, 2, col)
            pyxel.pset(x, y - 3 + fl, col)
            pyxel.pset(x, y - 1, 7)

    def draw_heart(self, x, y, full):
        col = 8 if full else 5
        pyxel.pset(x, y, col)
        pyxel.pset(x + 2, y, col)
        pyxel.line(x - 1, y + 1, x + 3, y + 1, col)
        pyxel.line(x, y + 2, x + 2, y + 2, col)
        pyxel.pset(x + 1, y + 3, col)
        if full:
            pyxel.pset(x, y + 1, 14)

    def draw_slots(self):
        pyxel.cls(0)
        self.draw_night_sky()
        pyxel.text(94, 14, "CHOOSE A GAME", 7)
        for i in range(3):
            data = self.slot_previews[i]
            by = 34 + i * 36
            sel = i == self.slot_sel
            pyxel.rect(40, by, 160, 28, 1)
            pyxel.rectb(40, by, 160, 28, 14 if sel else 5)
            pyxel.text(48, by + 4, "GAME " + str(i + 1), 14 if sel else 7)
            if data:
                pyxel.blt(48, by + 13, 0, SPR_CARROT, 0, 8, 8, 0)
                pyxel.text(58, by + 15, "x" + str(data["carrots"]), 7)
                for h in range(data["max_hearts"]):
                    self.draw_heart(86 + h * 9, by + 16, h < data["hearts"])
                if data.get("layer2"):     # playing the secret second game!
                    pyxel.pal(14, 12)
                    pyxel.blt(140, by + 13, 0, SPR_STAND, 0, 8, 8, 0)
                    pyxel.pal()
                    pyxel.text(150, by + 15, "x" + str(len(data["found"]))
                               + "/" + str(TOTAL_BUNNIES), 7)
                else:
                    for fi, name in enumerate(FLAME_ORDER):
                        if name in data["flames"]:
                            self.draw_flame(142 + fi * 10, by + 19,
                                            FLAME_COLORS[name])
            else:
                pyxel.text(48, by + 15, "NEW GAME", 5)
            if sel and data and self.erase_t > 0:
                pyxel.rect(41, by + 25, int(158 * self.erase_t / 45), 2, 8)
        if self.slot_previews[self.slot_sel]:
            pyxel.text(80, 138, "HOLD X TO ERASE THIS GAME", 5)
        if (pyxel.frame_count // 15) % 2:
            pyxel.text(72, 148, "SPACE = HOP IN THIS ONE!", 7)

    def draw_party(self):
        pyxel.cls(0)
        self.draw_night_sky()
        self.draw_room()
        t = pyxel.frame_count
        fx, fy = self.fire_pos
        # THE PINK CAMPFIRE!
        self.draw_flame(fx, fy - 2, 14, big=True)
        pyxel.circb(fx, fy, 9 + (t // 4) % 4, 14)
        pyxel.circb(fx, fy, 14 + (t // 6) % 5, 2)
        # all the bunny friends came to dance!
        running = any(b["go"] for b in self.party_bunnies)
        for i, b in enumerate(self.party_bunnies):
            if b["gone"]:
                continue
            off = b["go"] and self.party_t >= b["go"]
            hop = (abs(math.sin(t / 4 + i)) * 3 if off
                   else abs(math.sin(t / 8 + i * 1.3)) * (5 + (i % 3) * 4))
            spr = SPR_WALK if (t // 5 + i) % 2 else SPR_STAND
            face = (b["x"] < 117) if off else (b["x"] < fx)
            pyxel.pal(14, b["col"])
            pyxel.blt(b["x"], b["y"] - hop, 0, spr, 0, 8 if face else -8, 8, 0)
            pyxel.pal()
            if b["col"] == 7:   # the white bunny brought a bow!
                pyxel.pset(b["x"] + 4, b["y"] - 2 - hop, 14)
        # and YOU, the hero, dancing by your fire!
        hop = abs(math.sin(t / 8)) * 9
        pyxel.blt(fx + 10, 112 - hop, 0,
                  SPR_WALK if (t // 5) % 2 else SPR_STAND, 0, -8, 8, 0)
        if self.true_end:   # THE MOON BUNNY CAME TO THE PARTY TOO!!
            hop = abs(math.sin(t / 10)) * 6
            pyxel.circb(152, 104 - hop, 20 + (t // 6) % 3, 6)
            pyxel.blt(148, 100 - hop, 0, SPR_MOON, 0, -8, 8, 0, scale=4)
        # hugs and hearts!
        alive = [b for b in self.party_bunnies if not b["gone"]]
        if alive and (t // 50) % 2:
            b = alive[(t // 50) % len(alive)]
            self.draw_heart(b["x"] + 8, 96 - (t % 50) // 8, True)
        # fireworks!
        for x, y, _, _, tt, col in self.parts:
            pyxel.pset(x, y, col if tt % 3 else 7)
        title = "THE END!!!" if self.true_end else "BUNNY PARTY!!!"
        for ox, oy, col in ((1, 1, 2), (0, 0, [8, 9, 10, 11, 12, 14][(t // 6) % 6])):
            pyxel.text(120 - len(title) * 2 + ox, 28 + oy, title, col)
        self.draw_party_words(t, running)

    def draw_party_words(self, t, running):
        """what the party tells you to do next"""
        score = "CARROTS: " + str(self.carrots) + " OF " + str(TOTAL_CARROTS)
        if self.true_end:
            score += "   BUNNIES: " + str(TOTAL_BUNNIES) + " OF " \
                     + str(TOTAL_BUNNIES)
            hint = "YOU FOUND EVERYTHING!  SPACE = KEEP PLAYING   R = AGAIN"
        elif self.carrots < TOTAL_CARROTS:
            hint = "SPACE = KEEP PLAYING   R = PLAY AGAIN"
            for i, line in enumerate(("PSST... A CARROT IS STILL HIDING!",
                                      "FIND EVERY ONE FOR A BIG SECRET...")):
                pyxel.text(120 - len(line) * 2 + 1, 41 + i * 9, line, 0)
                pyxel.text(120 - len(line) * 2, 40 + i * 9, line, 13)
        elif not running:
            hint = "EVERY SINGLE CARROT!! SOMETHING IS ABOUT TO HAPPEN..."
        elif all(b["gone"] for b in self.party_bunnies):
            hint = "PRESS SPACE TO FOLLOW THEM DOWN THE HOLE!"
        else:
            hint = ""
            for ox, oy, col in ((1, 1, 0), (0, 0, 10)):
                pyxel.text(52 + ox, 44 + oy,
                           "HEY!! WHERE IS EVERYBODY GOING?!", col)
        pyxel.text(120 - len(score) * 2, 150, score, 7)
        if hint and (t // 15) % 2:
            pyxel.text(120 - len(hint) * 2 + 1, 141, hint, 0)
            pyxel.text(120 - len(hint) * 2, 140, hint, 10)


Game()
