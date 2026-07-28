import sys
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rooms import ROOMS, WORLD_W, WORLD_H

LEGAL = set(".#=tlv,oC*ULROHBDGSmPWFAEwYKTQb")
ok = True

for pos, rows in ROOMS.items():
    if len(rows) != 20:
        print(f"ROOM {pos}: has {len(rows)} rows, needs 20"); ok = False
    for i, row in enumerate(rows):
        if len(row) != 30:
            print(f"ROOM {pos} row {i}: {len(row)} chars (needs 30): {row!r}"); ok = False
        bad = set(row) - LEGAL
        if bad:
            print(f"ROOM {pos} row {i}: bad chars {bad}"); ok = False

SOLID = set("#=tHB")  # D/G start solid too but those are meant as doors

def open_at(rows, tx, ty):
    c = rows[ty][tx]
    return c not in set("#=t")

# Check that side-by-side rooms agree about openings on their shared edge
for (cx, cy), rows in ROOMS.items():
    right = ROOMS.get((cx + 1, cy))
    if right:
        for ty in range(20):
            a, b = open_at(rows, 29, ty), open_at(right, 0, ty)
            if a != b:
                print(f"EDGE MISMATCH {(cx,cy)}<->{(cx+1,cy)} row {ty}: {rows[ty][29]!r} vs {right[ty][0]!r}"); ok = False
    below = ROOMS.get((cx, cy + 1))
    if below:
        for tx in range(30):
            a, b = open_at(rows, tx, 19), open_at(below, tx, 0)
            if a != b:
                print(f"EDGE MISMATCH {(cx,cy)}<->{(cx,cy+1)} col {tx}: {rows[19][tx]!r} vs {below[0][tx]!r}"); ok = False

# Count the goodies
counts = {}
for pos, rows in ROOMS.items():
    for row in rows:
        for c in row:
            if c in "C*ULROSPWFAEwYKTQb":
                counts[c] = counts.get(c, 0) + 1
print("goodies:", counts)
if counts.get("P", 0) != 1:
    print("Need exactly one P!"); ok = False
for item in "ULROW*SFAYK":
    if counts.get(item, 0) != 1:
        print(f"Need exactly one {item}!"); ok = False

print("ALL GOOD!" if ok else "PROBLEMS FOUND")
