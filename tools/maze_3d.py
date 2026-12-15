"""Lay out a maze with ramps and bridges over the whole deck, for a ball on a stem. docs/maze.md explains it.

    python tools/maze_3d.py --seed 21 --bridges 2 --name bridges        # the catalog's 3D maze. It writes bridges.json

It needs only Python. The same seed always makes the same maze, so report the seed with your results.
A place is (i, j, level) on a 38.5 mm grid round the turntable's centre. Level 0 is the deck, and level 1 is up on a bridge. A ramp takes two steps in a
straight line. Two ways cross only where the upper one runs straight over the lower one at a right angle. The robots are at -X.
"""
import argparse
import json
import math
import random
from pathlib import Path

PITCH, REACH_OUT, KEEP = 38.5, 177.0, 60.0                      # the grid, how far out a lane may run, and the middle that stays solid for the camera mast
at = lambda n: (n[0] * PITCH, n[1] * PITCH)
ALL = {(i, j) for i in range(-4, 5) for j in range(-4, 5) if KEEP < math.hypot(*at((i, j))) <= REACH_OUT}
SLIDE = {n for n in ALL if n[0] <= -2 or (n[0] == -1 and abs(n[1]) >= 2)}     # where a YAM's hand can lead the part, from 250 mm risers
PUT = {n for n in ALL if n[0] <= -2}                                          # where it can put the part in
turned = lambda n, q: [(n[0], n[1]), (-n[1], n[0]), (-n[0], -n[1]), (n[1], -n[0])][q % 4]     # where a place goes when the deck makes q quarter turns


def plan(path):
    """The fewest deck turns that keep the robot's hand in reach: for each step of the path, how many quarter turns the deck has made. It ends at 0."""
    best = {q: (0, [q]) for q in range(4) if turned(path[0], q) in PUT}
    for a, b in zip(path, path[1:]):
        new = {}
        for q, (cost, how) in best.items():
            for r in range(4):
                if turned(a, r) in SLIDE and turned(b, r) in SLIDE:
                    c = cost + min((r - q) % 4, (q - r) % 4)
                    if r not in new or c < new[r][0]:
                        new[r] = (c, how + [r])
        best = new
    return best.get(0)                                          # (quarter turns in all, the deck's place at the start and during every step)


WAYS = ((1, 0), (-1, 0), (0, 1), (0, -1))
OUT = (-4, 0)                                                   # over the middle of the chute when the deck stands in its first position


def solve(rng, bridges, short, longest):
    """A random way that ends at OUT. It is searched backward from there. Each move is (from, to, kind), with kind flat or ramp."""
    used = {}                                                   # place -> {level: direction of travel, or None where no other way may cross}
    moves, left = [], [60000]

    def crossings():
        return sum(len(v) == 2 for v in used.values())

    def go(n, lv, d):
        left[0] -= 1
        if left[0] < 0:
            return False
        steps = sum(2 if k == "ramp" else 1 for *_, k in moves)
        if steps >= short and crossings() == bridges and lv == 0 and len(used[n]) == 1:
            path = whole_way(moves[::-1], True)
            p = plan([q[:2] for q in path])
            if p and p[0] >= 1:
                return True
        if steps > longest or (crossings() < bridges and steps > longest - 4):
            return False
        opts = [(w, k) for w in WAYS for k in ("flat", "ramp") if d is None or w != (-d[0], -d[1])]
        rng.shuffle(opts)
        if sum(k == "ramp" for *_, k in moves) >= 2 * bridges:
            opts = [o for o in opts if o[1] == "flat"]
        for w, kind in opts:
            if len(used[n]) == 2 and (w != d or kind == "ramp"):        # on a crossing it only runs straight on
                continue
            if kind == "flat":
                a = (n[0] + w[0], n[1] + w[1])
                if a not in ALL:
                    continue
                was = used.get(a)
                if was and d is None:
                    continue
                if was:                                         # another way is there: cross it at a right angle, on the other level
                    if len(was) == 2 or lv in was or crossings() >= bridges:
                        continue
                    (other,) = was.values()
                    if other is None or other[0] * w[0] + other[1] * w[1]:
                        continue
                mine = used[n]
                old = mine[lv]
                if d is not None and w != d:
                    mine[lv] = None                             # a corner, so nobody crosses here
                used.setdefault(a, {})[lv] = w
                moves.append(((*n, lv), (*a, lv), "flat"))
                if go(a, lv, w):
                    return True
                moves.pop(); del used[a][lv]; mine[lv] = old
                if not used[a]:
                    del used[a]
            else:
                a, b = (n[0] + w[0], n[1] + w[1]), (n[0] + 2 * w[0], n[1] + 2 * w[1])
                if d is None or a not in ALL or b not in ALL or a in used or b in used:
                    continue
                old = used[n][lv]
                used[n][lv] = None
                used[a], used[b] = {lv: None, 1 - lv: None}, {1 - lv: None}
                moves.append(((*n, lv), (*b, 1 - lv), "ramp"))
                ok = False
                # the ramp's middle holds two levels only so that nobody crosses it. It is not a bridge.
                used[a] = {lv: None}
                ok = go(b, 1 - lv, w)
                if ok:
                    return True
                moves.pop(); del used[a], used[b]; used[n][lv] = old
        return False

    used[OUT] = {0: None}
    if go(OUT, 0, None):
        return [(b, a, k) for a, b, k in moves[::-1]], used
    return None


def whole_way(moves, backward=False):
    """Every grid place on the way, as (i, j, height from 0 to 1)."""
    out = []
    for a, b, k in moves:
        if backward:
            a, b = b, a
        out.append(a)
        if k == "ramp":
            out.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.5))
    out.append(moves[-1][0] if backward else moves[-1][1])
    return [(int(i), int(j), z) for i, j, z in out]


def dead_ends(rng, moves, used, share):
    """Short lanes on the deck that lead nowhere."""
    taken, free, extra = set(used), sorted(ALL - set(used)), []
    ramps = {q for a, b, k in moves if k == "ramp" for q in (a[:2], b[:2], ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2))}
    roots = [q for q in sorted(used) if q not in ramps and len(used[q]) == 1 and 0 in used[q] and q != OUT and q != moves[0][0][:2]]
    rng.shuffle(roots)
    want = share * len(free)
    for q in roots:
        n, way = q, [q]
        for _ in range(rng.choice((1, 2, 2, 3))):
            near = [(n[0] + w[0], n[1] + w[1]) for w in WAYS]
            near = [a for a in near if a in ALL and a not in taken]
            if not near or want <= 0:
                break
            n = rng.choice(near); taken.add(n); way.append(n); want -= 1
        extra += [((*a, 0), (*b, 0), "flat") for a, b in zip(way, way[1:])]
    return extra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=21); ap.add_argument("--bridges", type=int, default=2); ap.add_argument("--short", type=int, default=16)
    ap.add_argument("--long", type=int, default=26); ap.add_argument("--dead", type=float, default=0.6); ap.add_argument("--name", default="bridges")
    ap.add_argument("--out", help="where to write the maze, as JSON. The default is <name>.json in this folder")
    a = ap.parse_args()
    rng, got = random.Random(a.seed), None
    for _ in range(400):
        got = solve(rng, a.bridges, a.short, a.long)
        if got:
            break
    assert got, "no maze found: try another seed or fewer bridges"
    moves, used = got
    way = whole_way(moves)
    turns, deck = plan([q[:2] for q in way])
    extra = dead_ends(rng, moves, used, a.dead)
    dirs = [(q[0] - p[0], q[1] - p[1]) for p, q in zip(way, way[1:])]
    facts = dict(steps=len(way) - 1, corners=sum(x != y for x, y in zip(dirs, dirs[1:])), bridges=sum(len(v) == 2 for v in used.values()), ramps=sum(k == "ramp" for *_, k in moves),
                 wrong_turns=len({e[0] for e in extra if e[0][:2] in used}), quarter_turns=turns)
    d = dict(name=a.name, pitch=PITCH, options=vars(a), moves=moves, dead=extra, way=way, deck=deck, crossings=[q for q, v in used.items() if len(v) == 2], facts=facts)
    out = Path(a.out) if a.out else Path(f"{a.name}.json")
    out.write_text(json.dumps(d))
    print(f"wrote {out}")
    print(facts); print("way:", way); print("deck:", deck); print("dead:", [(e[0][:2], e[1][:2]) for e in extra]); print("crossings:", d["crossings"])


if __name__ == "__main__":
    main()
