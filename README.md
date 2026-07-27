# BUNNY MADNESS

A secret-filled cave adventure by **Hop** and **Dad**, inspired by Animal Well.

You are a pink bunny. Explore the rabbit hole under the big tree, find the
five lost tools, beat the four flame guardians, light the altar, defeat the
EVIL BUNNY, and bring the PINK FLAME home for the greatest bunny party ever.

## How to start

```
./play
```

Pick one of the **3 save slots** on the CHOOSE A GAME screen.
Touch a **telephone** in the caves to save your game (ring ring!).

## How to play

| Button      | What it does             |
|-------------|--------------------------|
| Arrow keys  | run, and climb vines     |
| SPACE       | jump                     |
| X           | use the item in your paw |
| Z           | swap items               |
| M           | map                      |
| UP          | play an arcade machine   |

You have **hearts**. Spiky and bouncy creatures knock one off - lose them
all and you faint back to your last telephone. Eat **strawberries** to get
more hearts forever!

## The quest

1. Find the **UV LIGHT**, **BOUNCY BALL**, **REMOTE**, **LASER GUN**,
   and the very secret **BUBBLE WAND** (blow bubbles, jump on them!).
2. Feed somebody very big and very hungry a golden snack.
3. Beat **BRICK BONK** on the old arcade machine.
4. Beat the four flame guardians with your bouncy ball:
   - **ROTTEN TOMATO** in the tomato garden (walk right from the tree!)
   - **SNEAKY RAT** in the meadow (walk left! it plays tag!)
   - **THE CURSED THORN** in the deepest roots (only soft when not spiky!)
   - **BAT BAT** in the cave under the secret garden (he swoops!)
5. Bring the RED, YELLOW, GREEN and BLUE flames to the **altar**.
6. Beat the **EVIL BUNNY** (3 bonks!) and take his **PINK FLAME**.
7. Carry it all the way home and light the **campfire by the big tree**...
   fireworks! techno! dancing! ALL THE BUNNIES!

## How to change the game (the best part!)

- **The world** lives in `rooms.py` - rooms are drawings made of letters
  (the letter guide is at the top). Add carrots, worms, invisible bridges!
- **The rules** live at the top of `main.py` in the
  `TRY CHANGING THESE NUMBERS!` zone - boss hits, speeds, bounciness...
- **The pictures** live in `make_pictures()` - every letter is a dot of
  color. Redraw the bunny! Give the tomato a hat!
- **The music** lives in `make_sounds()` - the cave song AND the party
  techno are just note names like `c1 e3 g3`. Compose away!
- After changing rooms, let the robot bunnies check your work:
  `.venv/bin/python tests/escape_test.py` and
  `.venv/bin/python tests/endgame_test.py`

Break it? No problem. Ask Dad (or Claude) to help fix it.

## Play in your browser

Play it at [elih.net/games/bunny-madness](https://elih.net/games/bunny-madness/) -
or build the web version yourself:

```
pip install pyxel
mkdir -p build/bunny_madness && cp main.py rooms.py build/bunny_madness/
cd build && pyxel package bunny_madness bunny_madness/main.py
pyxel app2html bunny_madness.pyxapp   # makes bunny_madness.html
```

(Prebuilt copies live in `web/`. Browser saves only last while you play.)

## License

Free software under the GPL-3.0-or-later - see [LICENSE](LICENSE).
Made with [Pyxel](https://github.com/kitao/pyxel).
