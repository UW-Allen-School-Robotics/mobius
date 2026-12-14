"""Turn a maze from maze.py into a part that can be printed: a barrel with the maze as a groove round it, and a smooth handle on top.

    uv run --python 3.12 --group cad python tools/maze_part.py --level forks --seed 3    # writes out/maze/<name>.step and .stl
    uv run --python 3.12 --group cad python tools/maze_part.py --every-level             # one part for each level

It takes the same settings as maze.py, and it walks the pin through every maze it makes. Millimetres. The part stands on z = 0, and column 0
of its maze faces +X.
"""
import argparse
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import maze as z  # noqa: E402

P, OUT = z.PART, HERE.parent / "out" / "maze"


def sector(a0, a1, z0, z1, r0, r1):
    """A piece of a ring from angle a0 to a1 in degrees."""
    s = cq.Workplane("XZ").moveTo(r0, z0).lineTo(r1, z0).lineTo(r1, z1).lineTo(r0, z1).close().revolve(min(a1 - a0, 360), (0, 0, 0), (0, 1, 0))
    lo = min(v.X for v in s.vertices().vals()), s.val().Center()
    mid = math.degrees(math.atan2(lo[1].y, lo[1].x))                    # revolve may go either way round, so turn it by its middle
    return s.rotate((0, 0, 0), (0, 0, 1), (a0 + a1) / 2 - mid)


def part(m):
    """The barrel with its groove, and the handle."""
    r, (_, up, groove) = P["across"] / 2, z.size(m["cols"], m["rows"])
    body = cq.Workplane("XY").circle(r).extrude(P["tall"]).faces("<Z").chamfer(0.8)
    body = body.union(cq.Workplane("XY").workplane(offset=P["tall"]).circle(P["neck"] / 2).extrude(P["whole"] - P["tall"]).faces(">Z").chamfer(1.0))
    half, turn = math.degrees(z.surface() / 2 / r), 360 / m["cols"]
    links, cells, runs = {frozenset(e) for e in m["links"]}, set(m["cells"]), []
    for row in range(m["rows"]):                                       # join neighbouring cells into long runs, so there are few cuts
        joined = [frozenset(((row, c), (row, (c + 1) % m["cols"]))) in links for c in range(m["cols"])]
        for c in range(m["cols"]):
            if (row, c) in cells and not joined[(c - 1) % m["cols"]]:
                n = 0
                while joined[(c + n) % m["cols"]]:
                    n += 1
                a0, a1, zs = c * turn - half, (c + n) * turn + half, ((row + 0.5) * up - groove / 2, (row + 0.5) * up + groove / 2)
                pieces = max(1, math.ceil((a1 - a0) / 100))            # short arcs, because a long one's middle is too near the axis to find
                runs += [(a0 + (a1 - a0) * i / pieces - (0.5 if i else 0), a0 + (a1 - a0) * (i + 1) / pieces, *zs) for i in range(pieces)]
    flat = len(runs)
    way_in, way_out = m["route"][0][1], m["route"][-1][1]
    for c in range(m["cols"]):                                         # and the same up the part, with the way in and the way out
        joined = [c == way_in] + [frozenset(((row, c), (row + 1, c))) in links for row in range(m["rows"] - 1)] + [c == way_out]
        row = 0
        while row <= m["rows"]:
            if joined[row]:
                n = row
                while n + 1 <= m["rows"] and joined[n + 1]:
                    n += 1
                runs.append((c * turn - half, c * turn + half, (row - 0.5) * up - (1 if row == 0 else 0), (n + 0.5) * up + (1 if n == m["rows"] else 0)))
                row = n
            row += 1
    for i, (a0, a1, z0, z1) in enumerate(runs):                        # the flat runs are a hair wider and deeper, so that no two cuts share a face
        e = 0.07 if i < flat else 0.0
        body = body.cut(sector(a0 - e, a1 + e, z0, z1, r - P["depth"] - e / 3, r + 1 + e))
    return body


def follow(m, solid, step=1.0):
    """Walk the pin along the route and list where it touches. Then push it past every corner, where a wall should stop it."""
    r, up, turn = P["across"] / 2, P["tall"] / m["rows"], 360 / m["cols"]
    tip, links = P["hole"] / 2 - P["stands"], {frozenset(e) for e in m["links"]}
    pin = lambda a, h: cq.Workplane("YZ").circle(P["pin"] / 2).extrude(8).translate((tip, 0, h)).rotate((0, 0, 0), (0, 0, 1), a).val()
    touch = lambda a, h: solid.intersect(pin(a, h)).Volume() > 0.02
    a, h, hits, n, stopped = m["route"][0][1] * turn, -3.0, [], 0, []
    for what, much in [("lower", 3.0)] + z.moves(m) + [("lower", 4.0)]:
        k = max(1, math.ceil(abs(much) / (math.degrees(step / r) if what == "turn" else step)))
        for _ in range(k):
            if what == "turn":
                a += much / k
            else:
                h += (much if what == "lower" else -much) / k
            n += 1
            if touch(a, h):
                hits.append((round(a, 1), round(h, 1)))
        if 1 < h < P["tall"] - 1:
            row, col, way = int(h / up), round(a / turn) % m["cols"], 1 if much > 0 else -1
            on = (row, (col + way) % m["cols"]) if what == "turn" else (row + (1 if what == "lower" else -1), col)
            if frozenset(((row, col), on)) not in links:               # no wrong way starts here, so there is a wall
                stopped.append(touch(a + way * math.degrees(2 / r), h) if what == "turn" else touch(a, h + (2 if what == "lower" else -2)))
    return hits, n, stopped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", choices=list(z.LEVELS))
    ap.add_argument("--every-level", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    for k in ("turns", "lifts", "dead-ends", "reach", "longest-run", "grasps", "cols", "rows"):
        ap.add_argument(f"--{k}", type=int)
    ap.add_argument("--fill", action="store_true", default=None)
    a = ap.parse_args()
    want = {k: getattr(a, k) for k in ("turns", "lifts", "dead_ends", "reach", "longest_run", "grasps", "cols", "rows", "fill")}
    OUT.mkdir(parents=True, exist_ok=True)
    for level in (z.LEVELS if a.every_level else [a.level]):
        try:
            m = z.make(level, a.seed, **want)
        except ValueError as e:
            raise SystemExit(f"These settings have no maze: {e}.")
        s = part(m).val()
        assert len(s.Solids()) == 1 and s.isValid(), (level, len(s.Solids()))
        name = f"maze-{(level or 'own').replace(' ', '-')}-{a.seed}"
        cq.exporters.export(cq.Workplane(obj=s), str(OUT / f"{name}.step"))
        cq.exporters.export(cq.Workplane(obj=s), str(OUT / f"{name}.stl"), tolerance=0.03, angularTolerance=0.08)
        hits, n, stopped = follow(m, s)
        print(f"{name:20s} {s.Volume() * 1.27e-3:3.0f} g solid PETG. The pin follows the route in {n} steps and touches a wall {len(hits)} times {hits[:3] or ''}. A wall stops it at {sum(stopped)} of {len(stopped)} closed corners.")


if __name__ == "__main__":
    main()
