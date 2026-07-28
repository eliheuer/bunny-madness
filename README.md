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
| UP + X      | aim upwards (laser at the sky, ball high) |
| DOWN + X    | aim downwards - **DROP the ball straight down!** |
| Z           | swap items               |
| M           | map                      |
| UP          | play an arcade machine   |

You have **hearts**. Spiky and bouncy creatures knock one off - lose them
all and you faint back to your last telephone. Eat **strawberries** to get
more hearts forever!

Two ways to squish a critter: **zap it with the laser**, or eat a glowing
**mushroom** and land right on top of it while you are HUGE. (Bosses are
still ball-only - each one has its own trick!)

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

## The SECRET SECOND GAME (shhh!)

Light the campfire while carrying **every single carrot** (17 of 17) and the
party does not end the way you think. All the bunnies sneak off **down the
rabbit hole** and hide, and the world starts over as a game of hide and seek.

1. Find all **10 hiding bunnies**. Each room whispers "SHHH... SOMEBODY IS
   HIDING IN HERE!" when one is inside. They hide behind locked doors, on
   the invisible bridge, up the bat cave vine, in the deepest corners...
   Every one you find hops home and waits by the big tree.
2. When they are all home, go back to the tree - **the moon cracks open**
   and out comes the **MOON BUNNY**. She has three tricks:
   - spinning **moon rocks** guard her -> hold UP and press X to shoot your
     **laser** into the sky
   - she turns **invisible** -> switch on the **UV light** to see her (watch
     her shadow slide along the grass!), then bonk her with the ball
   - she puts on a **moon rock helmet** -> only a bonk on the **head from
     above** counts. Stand on the **tree roots** on the left (she cannot
     reach you up there), wait for her to charge underneath, then hold
     **DOWN and press X** to drop the ball right on her head. A blinking
     ring shows up on her helmet whenever you are high enough. Riding a
     **bubble** works too!
3. Beat her and the whole world parties again - **THE END!!!**

Fall down the hole in the middle of the fight? No problem, she remembers
where you got to. Touch the campfire any time afterwards to party again.

## How to change the game (the best part!)

- **The world** lives in `rooms.py` - rooms are drawings made of letters
  (the letter guide is at the top). Add carrots, worms, invisible bridges!
  Every **`b`** is a hiding spot for the secret second game - move them
  around, or add more letters `b` to hide MORE bunnies!
- **The rules** live at the top of `main.py` in the
  `TRY CHANGING THESE NUMBERS!` zone - boss hits, speeds, bounciness...
- **The pictures** live in `make_pictures()` - every letter is a dot of
  color. Redraw the bunny! Give the tomato a hat!
- **The music** lives in `make_sounds()` - the cave song AND the party
  techno are just note names like `c1 e3 g3`. Compose away!
- After changing rooms, let the robot bunnies check your work:
  `.venv/bin/python tests/escape_test.py`,
  `.venv/bin/python tests/endgame_test.py` and
  `.venv/bin/python tests/layer2_test.py` (that last one walks up to every
  hiding bunny - if you move a `b`, it will tell you to update its map)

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
