"""Check whether everything that a task needs packs onto the turntable.

    uv run --python 3.12 --with numpy python tools/pack.py libero              # every task in catalog/published/libero/sizes.toml
    uv run --python 3.12 --with numpy python tools/pack.py libero --draw       # also where each thing would stand

A task fits when all of these hold, in one layout:
- every corner of every thing stays within 310 mm of the middle,
- everything stands in front of the mast, on the robot's side,
- 25 mm is left round each loose thing, so that a finger goes in. The YAM's finger is 22 mm thick where it passes an object, by the arm's own model,
- nothing stands where a drawer or a door opens. An open drawer may reach past the 310 mm.

Each thing counts as a rectangle, seen from above. The search tries many layouts and always tries them in the same order. "Doesn't fit" means that it found none,
so a person who finds one by hand may overrule it.
"""
import argparse
import math
import sys
import tomllib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REACH, MAST, FINGER = 310, 12, 25          # mm: how far a corner may stand from the middle, half the mast's width, and the room for a finger
STEPS, TURNS = ((10, 60), (5, 12), (2, 4)), np.radians(np.arange(0, 180, 15))      # how fine the search is, in mm, and how many layouts it tries each time


def corners(x, y, turn, w, d):
    """The four corners of rectangles at x, y, turned by turn: (..., 4, 2)."""
    c, s = np.cos(turn), np.sin(turn)
    at = np.array([[1, 1], [1, -1], [-1, -1], [-1, 1]]) * [w / 2, d / 2]
    return np.stack([x[..., None] + c[..., None] * at[:, 0] - s[..., None] * at[:, 1], y[..., None] + s[..., None] * at[:, 0] + c[..., None] * at[:, 1]], -1)


def apart(many, one, gap):
    """Which of many rectangles stand at least gap away from one, by separating axes."""
    clear = np.zeros(len(many), bool)
    for box in (many, np.broadcast_to(one, many.shape)):
        for k in (0, 1):
            edge = box[:, k + 1] - box[:, k]
            axis = np.stack([-edge[:, 1], edge[:, 0]], -1) / np.linalg.norm(edge, axis=1)[:, None]
            a, b = np.einsum("nij,nj->ni", many, axis), np.einsum("ij,nj->ni", one, axis)
            clear |= (a.min(1) - b.max(1) >= gap - 1e-6) | (b.min(1) - a.max(1) >= gap - 1e-6)
    return clear


def pack(things):
    """One layout for things, as [(name, x, y, degrees)], or None if the search finds none. The robot stands at -y, and the mast at the middle.

    A thing is (name, width, depth, fixed, opens). fixed: it bolts down, so it needs no finger room at the mast or next to another fixed thing.
    opens: how far its drawer or door comes out of its front, which faces the robot or either side."""
    if math.pi * REACH ** 2 / 2 < sum(w * d for _, w, d, _, _ in things):                                         # more than half the circle, so there's no need to try
        return None
    for step, tries in STEPS if len(things) <= 8 else STEPS[:2]:
        layout = search(things, step, tries)
        if layout:
            return layout
    return None


def search(things, step, tries):
    grid = np.arange(-REACH, REACH + 1, step, float)
    mast = corners(np.zeros(1), np.zeros(1), np.zeros(1), 2 * MAST, 2 * MAST)[0]
    places = {}
    for name, w, d, fixed, opens in things:
        key = (w, d, fixed, opens)
        if key in places:
            continue
        x, y, turn = (v.ravel() for v in np.meshgrid(grid, grid[grid <= 0], np.radians([0, 90, 270]) if opens else TURNS, indexing="ij"))
        box, out = corners(x, y, turn, w, d), (d + opens) / 2                                                     # out: how far in front of the thing's middle the open space's middle is
        ok = (np.linalg.norm(box, axis=-1).max(1) <= REACH + 1e-6) & (box[..., 1].max(1) <= 0) & apart(box, mast, 2 if fixed else FINGER)
        places[key] = np.stack([x, y, turn], -1)[ok], box[ok], corners(x[ok] + out * np.sin(turn[ok]), y[ok] - out * np.cos(turn[ok]), turn[ok], w, opens)
    rng = np.random.default_rng(0)
    for attempt in range(tries):
        size = np.array([w * d + 1e5 * bool(fixed) for _, w, d, fixed, _ in things])
        order = np.argsort(-size * (1 if attempt == 0 else rng.uniform(0.6, 1.4, len(things))), kind="stable")
        done, layout = [], []
        pull = rng.uniform(0, 2 * math.pi) if attempt else math.pi                                                # each try fills the space from another side
        for i in order:
            name, w, d, fixed, opens = things[i]
            at, box, out = places[(w, d, fixed, opens)]
            ok = np.ones(len(at), bool)
            for other, way, bolted in done:
                ok &= apart(box, other, 2 if fixed and bolted else FINGER)
                if way is not None:
                    ok &= apart(box, way, 0)
                if opens:
                    ok &= apart(out, other, 0)
            if not ok.any():
                break
            good = np.flatnonzero(ok)
            far = np.linalg.norm(box[good], axis=-1).max(1)
            k = good[np.argmin(at[good, 0] * math.cos(pull) + at[good, 1] * math.sin(pull) - (0.5 + attempt % 3) * far)]
            done.append((box[k], out[k] if opens else None, fixed))
            layout.append((name, round(at[k, 0]), round(at[k, 1]), round(math.degrees(at[k, 2]))))
        else:
            return layout
    return None


def read(path):
    """A sizes file: {task: [things]}. A thing's name may end in a count, such as "block * 3"."""
    d, tasks = tomllib.loads(path.read_text()), {}
    for group in d["task"]:
        things = []
        for use in group["uses"]:
            name, _, count = use.partition(" * ")
            s = d["size"][name]
            s = s if isinstance(s, dict) else dict(size=s)
            things += [(name, *s["size"], s.get("fixed", False), s.get("opens", 0))] * int(count or 1)
        for item in group["items"]:
            tasks[item] = things
    return tasks


def fits(path):
    """{task: layout or None} for a sizes file. Tasks with the same things share one answer."""
    known, out = {}, {}
    for task, things in read(path).items():
        key = tuple(sorted(things))
        if key not in known:
            known[key] = pack(list(key))
        out[task] = known[key]
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("card", help="a folder in catalog/published that has a sizes.toml")
    p.add_argument("--draw", action="store_true", help="also print where each thing would stand: x, y in mm from the mast, and its turn in degrees")
    o = p.parse_args()
    found = fits(ROOT / "catalog" / "published" / o.card / "sizes.toml")
    for task, layout in found.items():
        print("fits        " if layout else "doesn't fit ", task, layout if o.draw and layout else "")
    print(f"{sum(v is not None for v in found.values())} of {len(found)} tasks fit the turntable")
    sys.exit(0)
