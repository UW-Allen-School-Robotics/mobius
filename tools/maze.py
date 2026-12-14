"""Make mazes of any complexity for the maze quadrant. The maze is a groove round a part, and a pin in the hole follows it. See docs/maze.md.

    python maze.py --level forks --seed 3                      # one maze, drawn as text with its numbers
    python maze.py --level forks --count 20 --json             # twenty different mazes of the same complexity
    python maze.py --turns 5 --lifts 2 --dead-ends 6 --cols 14 --rows 6
    python maze.py --check                                     # makes hundreds of mazes and checks every one

It needs only Python. maze_part.py turns the same maze into a STEP and an STL.

How to read a maze: its grid is wrapped round the part. cols cells go round it, and rows cells go up it. The pin starts below the bottom row and
leaves above the top row. Lowering the part moves the pin up the grid. Lifting the part moves the pin down. Turning it moves the pin sideways.

What sets the complexity:
    turns       how many times the route runs sideways
    lifts       how many times the robot has to lift the part again
    dead_ends   how many wrong ways there are, and reach, the longest they run. fill=True fills the whole grid with them.
    grasps      the most times the robot may take hold. Set it to 1, and one turn of the wrist can do the whole maze.
    cols, rows  how fine the grid is
The seed picks one maze out of all those with the same numbers, so a lab can test on mazes that a robot has never seen.
"""
import argparse
import json
import math
import random

LEVELS = {                                                             # names, not numbers, so a level can be added between two others
    "slot": dict(turns=0),
    "step": dict(turns=1),
    "stairs": dict(turns=3),
    "back up": dict(turns=4, lifts=1),
    "forks": dict(turns=4, lifts=1, dead_ends=5),
    "full maze": dict(turns=6, lifts=2, fill=True, cols=14, rows=6),
}
BASE = dict(cols=12, rows=5, turns=3, lifts=0, dead_ends=0, reach=3, longest_run=4, fill=False, grasps=None)
PART = dict(across=32.4, tall=42.0, pin=3.0, play=1.2, wall=1.6, wrist=240.0,            # the grooved barrel and the pin, in mm, and how far one grasp can turn
            hole=33.6, stands=2.6, depth=3.0, neck=26.0, whole=60.0)                    # the hole, how far the pin stands into it, the groove's depth, and the handle


def size(cols, rows, part=PART):
    """The cell sizes in mm, round and up, and the groove's width."""
    return math.pi * part["across"] / cols, part["tall"] / rows, part["pin"] + part["play"]


def surface(part=PART):
    """How wide an upright groove is at the part's surface. It narrows toward the middle, and the pin's end needs the full width there."""
    return (part["pin"] + part["play"]) * part["across"] / (part["across"] - 2 * part["stands"])


def fits(cols, rows, part=PART):
    """Is there a wall at least part['wall'] thick between neighbouring grooves?"""
    a, b, groove = size(cols, rows, part)
    return a - surface(part) >= part["wall"] and b - groove >= part["wall"]


def route(rng, cols, rows, turns, lifts, longest_run):
    """One way through with exactly so many sideways runs and lifts, which never crosses itself. Cells are (row, column)."""
    if lifts and turns < 2 * lifts:
        raise ValueError("each lift needs two turns: one before it and one after it")
    if turns == 0 and lifts == 0:
        c = rng.randrange(cols)
        return [(r, c) for r in range(rows)]
    for _ in range(200000):
        down = set(rng.sample(range(1, turns), lifts)) if lifts else set()          # a lift is never first or last
        if any(i + 1 in down for i in down):
            continue
        r = 0
        steps, good = [], True
        for i in range(turns + 1):                                     # the climbs and lifts between the sideways runs
            if i == turns:
                v = rows - 1 - r
                good = v >= 0
            elif i in down:
                v = -rng.randint(1, r) if r else 0
                good = v < 0
            else:
                v = rng.randint(0 if i == 0 else 1, rows - 1 - r) if r < rows - 1 or i == 0 else 0
                good = i == 0 or v > 0
            if not good:
                break
            r += v
            steps.append(v)
        if not good:
            continue
        r, c = 0, rng.randrange(cols)
        path = [(r, c)]
        for i, v in enumerate(steps):
            for _ in range(abs(v)):
                r += 1 if v > 0 else -1
                path.append((r, c))
            if i < turns:
                d = rng.choice((-1, 1))
                for _ in range(rng.randint(1, longest_run)):
                    c = (c + d) % cols
                    path.append((r, c))
        if len(set(path)) == len(path):
            return path
    raise ValueError(f"no maze has {turns} turns and {lifts} lifts on a {cols} by {rows} grid")


def around(cell, cols, rows):
    r, c = cell
    return [(r + dr, (c + dc) % cols) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= r + dr < rows]


def make(level=None, seed=0, **want):
    """A maze as a dict: its settings, cells, links between cells, route and numbers. ../sheet/lever_panels.py reads cols, rows, links and route,
    so tell MÖBIUS before renaming them. A change to how mazes are made also changes what each seed gives."""
    s = BASE | (LEVELS[level] if level else {}) | {k: v for k, v in want.items() if v is not None}
    cols, rows = s["cols"], s["rows"]
    if not fits(cols, rows):
        raise ValueError(f"{cols} by {rows} cells are too small: {', '.join(f'{v:.1f}' for v in size(cols, rows)[:2])} mm round and up, and a groove and its wall need {surface() + PART['wall']:.1f} and {PART['pin'] + PART['play'] + PART['wall']:.1f} mm")
    rng = random.Random(f"{json.dumps(s, sort_keys=True)}/{seed}")
    for _ in range(2000):
        path = route(rng, cols, rows, s["turns"], s["lifts"], s["longest_run"])
        if s["grasps"] and numbers(dict(cols=cols, rows=rows, route=path, links=list(zip(path, path[1:])), cells=path))["grasps"] > s["grasps"]:
            continue
        links, used = [tuple(p) for p in zip(path, path[1:])], set(path)
        ends = 0
        goal = 10 ** 6 if s["fill"] else s["dead_ends"]
        while ends < goal:                                             # grow one wrong way at a time, from the route or from another wrong way
            # a wrong way never starts at another one's tip, because that would only make it longer
            degree = {}
            for a, b in links:
                degree[a], degree[b] = degree.get(a, 0) + 1, degree.get(b, 0) + 1
            on = set(path)
            start = [c for c in sorted(used) if (c in on or degree.get(c, 0) > 1) and any(n not in used for n in around(c, cols, rows))]
            if not start and s["fill"]:
                start = [c for c in sorted(used) if any(n not in used for n in around(c, cols, rows))]
            if not start:
                break
            cell = rng.choice(start)
            for _ in range(rng.randint(1, s["reach"]) if not s["fill"] else cols * rows):
                free = [n for n in around(cell, cols, rows) if n not in used]
                if not free:
                    break
                n = rng.choice(free)
                links.append((cell, n))
                used.add(n)
                cell = n
            ends += 1
        m = dict(settings=s, level=level, seed=seed, cols=cols, rows=rows, cells=sorted(used), links=links, route=path)
        m["numbers"] = numbers(m)
        if s["fill"] or m["numbers"]["dead_ends"] == s["dead_ends"]:
            return m
    raise ValueError(f"no room for {s['dead_ends']} dead ends" + (f" and {s['grasps']} grasps" if s["grasps"] else "") + f" on a {cols} by {rows} grid")


def family(level=None, count=10, seed=0, **want):
    """So many different mazes with the same settings. Two mazes count as the same if one is the other turned round the part."""
    seen, out = set(), []
    for k in range(seed, seed + 50 * count + 50):
        m = make(level, k, **want)
        c0 = m["route"][0][1]
        key = frozenset(frozenset((r, (c - c0) % m["cols"]) for r, c in link) for link in m["links"])
        if key not in seen:
            seen.add(key)
            out.append(m)
        if len(out) == count:
            return out
    raise ValueError(f"only {len(out)} different mazes have these settings")


def moves(m, part=PART):
    """What the robot does, as (move, amount): lower or lift in mm, and turn in degrees. A positive turn moves the pin to a higher column."""
    cols, up = m["cols"], part["tall"] / m["rows"]
    out = [["lower", up / 2]]
    for (r0, c0), (r1, c1) in zip(m["route"], m["route"][1:]):
        d = (c1 - c0 + cols // 2) % cols - cols // 2
        what, much = ("turn", d * 360 / cols) if r0 == r1 else ("lower" if r1 > r0 else "lift", up)
        if out[-1][0] == what and (what != "turn" or out[-1][1] * much > 0):
            out[-1][1] += much
        else:
            out.append([what, much])
    if out[-1][0] == "lower":
        out[-1][1] += up / 2
    else:
        out.append(["lower", up / 2])
    return [(a, round(b, 1)) for a, b in out]


def numbers(m, part=PART):
    """The maze's complexity, measured from the maze itself and not copied from its settings."""
    todo, degree, on = moves(m, part), {}, set(m["route"])
    for a, b in m["links"]:
        degree[a], degree[b] = degree.get(a, 0) + 1, degree.get(b, 0) + 1
    twist = [b for a, b in todo if a == "turn"]
    at, low, high, grasps = 0.0, 0.0, 0.0, 1
    for t in twist:                                                    # a new grasp whenever the wrist has run out of travel
        at += t
        low, high = min(low, at), max(high, at)
        if high - low > part["wrist"]:
            grasps, at, low, high = grasps + 1, t, min(0.0, t), max(0.0, t)
    forks = [c for c in m["route"] if degree.get(c, 0) > 2 or (c in (m["route"][0], m["route"][-1]) and degree.get(c, 0) > 1)]
    return dict(moves=len(todo), turns=len(twist), lifts=sum(a == "lift" for a, _ in todo), turning=round(sum(abs(t) for t in twist)), grasps=grasps,
                forks=len(forks), dead_ends=sum(degree.get(c, 0) == 1 and c not in (m["route"][0], m["route"][-1]) for c in m["cells"]), cells=len(m["cells"]), filled=round(len(m["cells"]) / (m["cols"] * m["rows"]), 2))


def solve(m):
    """Find the way through without looking at the route, and count how many ways there are."""
    near = {}
    for a, b in m["links"]:
        near.setdefault(a, []).append(b)
        near.setdefault(b, []).append(a)
    start, goal, found = m["route"][0], m["route"][-1], []
    stack = [(start, [start])]
    while stack:
        cell, path = stack.pop()
        if cell == goal:
            found.append(path)
            continue
        stack += [(n, path + [n]) for n in near.get(cell, []) if n not in path]
    return found


def text(m):
    """The maze unrolled, with the route marked."""
    on, link = {c: i for i, c in enumerate(m["route"])}, {frozenset(e) for e in m["links"]}
    rows = []
    for r in reversed(range(m["rows"])):
        line, below = "", ""
        for c in range(m["cols"]):
            line += ("o" if (r, c) in on else "·" if (r, c) in set(m["cells"]) else " ") + ("--" if frozenset(((r, c), (r, (c + 1) % m["cols"]))) in link else "  ")
            below += ("|" if frozenset(((r, c), (r - 1, c))) in link else " ") + "  "
        rows += [line] + ([below] if r else [])
    mark = lambda c, t: " " * (3 * c) + t
    return "\n".join([mark(m["route"][-1][1], "out")] + rows + [mark(m["route"][0][1], "in")])


def check():
    """Make many mazes at every level, and across the settings, and check each one."""
    made = 0
    for name in LEVELS:
        got = family(name, 1 if name == "slot" else 40 if name != "step" else 12)
        for m in got:
            test(m)
            made += 1
        n = got[0]["numbers"]
        print(f"{name:10s} {len(got):3d} different mazes, each with {n['moves']} moves, {n['turns']} turns and {n['lifts']} lifts; dead ends {min(g['numbers']['dead_ends'] for g in got)} to {max(g['numbers']['dead_ends'] for g in got)}, turning {min(g['numbers']['turning'] for g in got)}° to {max(g['numbers']['turning'] for g in got)}°, grasps {min(g['numbers']['grasps'] for g in got)} to {max(g['numbers']['grasps'] for g in got)}")
    skipped = 0
    for cols in (8, 12, 15):
        for rows in (4, 5, 7):
            for turns in range(0, 8):
                for lifts in range(0, turns // 2 + 1):
                    for dead in (0, 3, 8):
                        try:
                            test(make(seed=1, cols=cols, rows=rows, turns=turns, lifts=lifts, dead_ends=dead))
                            made += 1
                        except ValueError:
                            skipped += 1
    for g in family("full maze", 10, grasps=1):
        assert g["numbers"]["grasps"] == 1
        test(g)
    same = make("forks", 7) == make("forks", 7)
    print(f"{made} mazes made and checked; {skipped} settings have no maze and say so; the same seed gives the same maze: {same}")


def test(m):
    s, n, ways = m["settings"], m["numbers"], solve(m)
    assert ways == [m["route"]], "there is exactly one way through"
    assert n["turns"] == s["turns"] and n["lifts"] == s["lifts"] and (s["fill"] or n["dead_ends"] == s["dead_ends"]), (s, n)
    assert len(m["links"]) == len(m["cells"]) - 1 and (not s["fill"] or n["filled"] == 1.0), "no loops, and a full maze fills its grid"
    assert abs(sum(b if a == "lower" else -b for a, b in moves(m) if a != "turn") - PART["tall"]) < 0.5, "the pin ends above the maze"


def main():
    ap = argparse.ArgumentParser(description="Make mazes of any complexity for the maze quadrant.")
    ap.add_argument("--level", choices=list(LEVELS))
    for k in ("seed", "count"):
        ap.add_argument(f"--{k}", type=int, default=dict(seed=0, count=1)[k])
    for k in ("turns", "lifts", "dead-ends", "reach", "longest-run", "grasps", "cols", "rows"):
        ap.add_argument(f"--{k}", type=int)
    ap.add_argument("--fill", action="store_true", default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        return check()
    want = {k: getattr(a, k) for k in ("turns", "lifts", "dead_ends", "reach", "longest_run", "grasps", "cols", "rows", "fill")}
    try:
        got = family(a.level, a.count, a.seed, **want)
    except ValueError as e:
        raise SystemExit(f"These settings have no maze: {e}.")
    if a.json:
        print(json.dumps([g | dict(moves=moves(g)) for g in got]))
    else:
        for g in got:
            print(text(g), "\n", g["numbers"], "\n", " ".join(f"{w} {v:g}{'°' if w == 'turn' else ' mm'}," for w, v in moves(g)).rstrip(","), "\n")


if __name__ == "__main__":
    main()
