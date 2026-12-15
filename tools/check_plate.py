"""Check that a task plate fits the MÖBIUS turntable.

    uv run --python 3.12 --with cadquery python tools/check_plate.py catalog/plates/<your-plate>      # checks plate.step, writes check.json and plate.svg
    uv run --python 3.12 --with cadquery python tools/check_plate.py some.step --kind deck            # checks any file and writes nothing

The plate's frame is the blank's: the origin is the turntable's centre on the plate's underside, the robot is at -X and up is +Z.
Sizes are in millimetres. docs/plate-standard.md explains every rule in words.
"""
import argparse
import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
STANDARD = 1
# The standard sets no height limit. high only closes the shape that the check compares against.
S = dict(radius=195.0, thick=10.0, inner=120.0, high=2000.0, ring=188.0, hole_x=-154.0, hole_y=(48.0, 0.0, -48.0), slot=44.0, sleeve_y=(-70.0, 22.0), sleeve=14.0, bed=256.0, part=60.0)
HUB = dict(top=4.0, reach=126.5, mast=21.5, pin=(100.0, 40.0), pin_d=6.0, pin_up=3.5, screw=45.0, screw_d=4.0, screw_up=5.0)    # what a deck meets when it replaces the raised middle
SLIP = 5.0                                                        # mm³: what two CAD kernels may disagree about


def solids(path):
    return cq.importers.importStep(str(path)).solids().vals()


def fingerprint(path):
    """A short name for a shape. Saving the same shape again keeps it, and any real change to the shape changes it."""
    out = []
    for s in solids(path):
        b, c = s.BoundingBox(), s.Center()
        out.append([round(v, 1) + 0.0 for v in (s.Volume() / 10, s.Area() / 10, b.xlen, b.ylen, b.zlen, c.x, c.y, c.z)])
    return hashlib.sha256(json.dumps(sorted(out)).encode()).hexdigest()[:12]


def one(shapes):
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def tube(r0, r1, z0, z1):
    t = cq.Solid.makeCylinder(r1, z1 - z0, cq.Vector(0, 0, z0))
    return t.cut(cq.Solid.makeCylinder(r0, z1 - z0 + 2, cq.Vector(0, 0, z0 - 1))) if r0 else t


def vol(s):
    return sum(abs(v.Volume()) for v in s.Solids()) if s else 0.0


def meet(a, b):
    """What two shapes share, or None."""
    s = a.intersect(b) if a else None
    return s if s and s.wrapped and s.Solids() else None


def less(a, b):
    """What is left of a outside b, or None."""
    s = a.cut(b) if a else None
    return s if s and s.wrapped and s.Solids() else None


def sector(z0, z1):
    """The quadrant's share of the circle, 0.5 mm inside each seam."""
    r, g = S["radius"], 0.5 * 2 ** 0.5
    tri = cq.Workplane("XY").polyline([(-g, 0), (-2 * r, 2 * r - g), (-2 * r, -2 * r + g)]).close().extrude(z1 - z0).translate((0, 0, z0)).val()
    return tube(0, r, z0, z1).intersect(tri)


def on_the_hub(s):
    """What is wrong with a deck that replaces the raised middle: (what the mast, the pins and the screws would hit, what would reach into the hub plate), in mm³."""
    rod = lambda x, y, z0, z1, d: cq.Solid.makeCylinder(d / 2, z1 - z0, cq.Vector(x, y, z0))
    a, b = HUB["pin"]
    hits = {"the camera mast": vol(meet(rod(0, 0, -50, 300, 2 * HUB["mast"]), s)),
            "a pin": sum(vol(meet(rod(x, y, HUB["top"], HUB["top"] + HUB["pin_up"], HUB["pin_d"]), s)) for x, y in [(i * a, j * b) for i in (-1, 1) for j in (-1, 1)] + [(i * b, j * a) for i in (-1, 1) for j in (-1, 1)]),
            "a screw": sum(vol(meet(rod(x, y, HUB["top"], HUB["top"] + HUB["screw_up"], HUB["screw_d"]), s)) for x, y in ((HUB["screw"], 0), (-HUB["screw"], 0), (0, HUB["screw"]), (0, -HUB["screw"])))}
    return {k: v for k, v in hits.items() if v > SLIP}, vol(meet(tube(0, HUB["reach"] - .5, -50, HUB["top"] - .05), s))


def through(entry):
    """Whether any of a plate's tasks succeeds by a part going through it. A task like that has a path lever. A plate whose tasks all score
    some other way, such as a dial that reads its own angle, may stay closed over the chute."""
    tasks = [tomllib.loads((ROOT / "catalog" / "tasks" / t / "entry.toml").read_text()) for t in entry.get("tasks", [])]
    return not tasks or any("path" in t.get("levers", {}) for t in tasks)


def check(path, kind, way_in=None, passive=None, replaces=None, through=True):
    """way_in says how a part gets to a hole that the plate covers. Without it, a hole has to be open from above.
    passive says what a plate is for when no part goes through it. Such a plate must be closed over the chute.
    through is False when none of the plate's tasks needs a part to go through it. Then the chute may be open or closed.
    replaces is "raised middle" for a deck that fills the middle and bolts to the hub itself."""
    blank = one(solids(ROOT / "site" / "files" / f"blank-{kind}.step"))
    bodies = solids(path)
    rows = []

    def rule(name, ok, say):
        rows.append(dict(rule=name, ok=bool(ok), say=say))
    rule("One or more valid solids", bodies and all(b.isValid() for b in bodies), f"The file holds {len(bodies)} solid{'s' if len(bodies) != 1 else ''}.")
    if not bodies:
        return rows, None
    s = one(bodies)
    quarter = kind == "quadrant"
    c = s.Center()
    if quarter and c.x > -40:
        rule("It faces the robot", False, f"The plate's middle is at X {c.x:.0f}, Y {c.y:.0f}. Turn and move it so it lies over the blank, at X -110, Y 0.")
        return rows, s
    near = box(-S["inner"], 0, -300, 300, -50, S["thick"] + 1) if quarter else tube(0, S["inner"], -50, S["thick"] + 1)
    whole = replaces == "raised middle" and not quarter
    if whole:
        hits, low_ = on_the_hub(s)
        say = "The mast, the pins and the four screws have room, and nothing reaches into the hub plate."
        if hits or low_ >= SLIP:
            say = " ".join([f"The plate fills the place of {k}, by {v:.0f} mm³." for k, v in hits.items()] + ([f"{low_:.0f} mm³ reaches into the hub plate, below Z = 4."] if low_ >= SLIP else []))
        rule("It fits the hub without the raised middle", not hits and low_ < SLIP, say)
    else:
        extra, gone = vol(less(meet(s, near), blank)), vol(less(meet(blank, near), s))
        rule("The fixings match the blank", extra < SLIP and gone < SLIP, "The pins, the thumbscrew and the hooked edge fit." if extra < SLIP and gone < SLIP else f"Within 120 mm of the centre, the plate has {extra:.0f} mm³ too much and {gone:.0f} mm³ too little. Keep that area as it is in the blank.")
    up = sector(S["thick"], S["high"]).cut(box(-S["inner"], 300, -300, 300, 0, 200)) if quarter else tube(0 if whole else S["inner"], S["radius"], HUB["top"] if whole else S["thick"], S["high"])
    low = [box(S["hole_x"] - S["slot"] / 2, S["hole_x"] + S["slot"] / 2, *S["sleeve_y"], -S["sleeve"], 0.0)]
    if not quarter:
        low = [low[0].rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90.0 * q) for q in range(4)]
    body = blank.fuse(up, *low)
    over = less(s, body)
    out = vol(over)
    say = "It stays inside its space."
    if out >= SLIP:
        b = over.BoundingBox()
        say = f"{out:.0f} mm³ is outside the allowed space, between X {b.xmin:.0f} and {b.xmax:.0f}, Y {b.ymin:.0f} and {b.ymax:.0f}, Z {b.zmin:.0f} and {b.zmax:.0f}."
    rule("It stays inside its space", out < SLIP, say)
    ring = tube(S["ring"], S["radius"], 0, 1)
    cutaway = vol(less(meet(blank, ring), s))
    rule("The outer ring is flat underneath", cutaway < SLIP, "The rests have a flat ring to support." if cutaway < SLIP else f"{cutaway:.0f} mm³ is missing from the ring between 188 and 195 mm. The deck's rests need it.")
    turns = [0] if quarter else [0, 90, 180, 270]
    reach = S["thick"] + S["part"] if way_in else 110                              # under a roof, the longest part still has to stand up in the hole
    open_ = [y for q in turns for y in S["hole_y"] if vol(meet(cq.Solid.makeCylinder(4, reach + 30, cq.Vector(S["hole_x"], y, -30)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), float(q)), s)) < 0.5]
    if passive:
        rule("It is closed over the chute", not open_, f"No part goes through it. {passive}" if not open_ else f"{len(open_)} of {3 * len(turns)} hole positions are open, so a part could fall through. Close them, or take passive out of its entry.toml.")
    elif way_in:
        say = f"{len(open_)} of {3 * len(turns)} hole positions are open under the roof. {way_in}" if open_ else f"No hole position is open from below up to {reach:.0f} mm, so the longest part can't stand in it."
    else:
        say = f"{len(open_)} of {3 * len(turns)} hole positions are open from top to bottom." if open_ else "No hole position is open from top to bottom. A cover that the robot moves belongs in its own file. A plate with a fixed roof needs way_in in its entry.toml, and a plate that only holds things needs passive."
    if not passive and not through:
        rule("Its tasks need no part to go through", True, f"Its tasks score without a part going through. {len(open_)} of {3 * len(turns)} hole positions are open.")
    elif not passive:
        rule("A part can drop into the chute", open_, say)
    b = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45).BoundingBox()           # a quadrant prints with its straight sides along the bed
    if quarter:
        rule("It fits a 256 mm print bed", max(b.xlen, b.ylen) <= S["bed"], f"It measures {b.xlen:.0f} × {b.ylen:.0f} × {b.zlen:.0f} mm.")
    return rows, s


def picture(s, path, turn=90 + 18, tip=48):
    """A plain line drawing for a card. A plate is seen from the robot's side. turn and tip are in degrees."""
    s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), turn).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -tip)     # the side to show comes to the bottom, then it tips toward the reader
    cq.exporters.export(cq.Workplane(obj=s), str(path), opt=dict(width=520, height=340, marginLeft=10, marginTop=10, showAxes=False, projectionDir=(0, 0, 1), strokeWidth=0.6, strokeColor=(27, 33, 41), showHidden=False))
    t = re.sub(r"-?\d+\.\d{3,}", lambda m: f"{float(m[0]):.2f}", path.read_text())
    k, tx, ty = float(re.search(r"scale\(([\d.]+)", t)[1]), *(float(v) for v in re.search(r"translate\(([-\d.]+),([-\d.]+)\)", t).groups())
    at = [(k * (float(x) + tx), -k * (float(y) + ty)) for d in re.findall(r'd="([^"]+)"', t) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)]
    x0, y0, x1, y1 = min(x for x, _ in at) - 4, min(y for _, y in at) - 4, max(x for x, _ in at) + 4, max(y for _, y in at) + 4
    t = re.sub(r'width="[\d.]+"\s+height="[\d.]+"', f'viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}"', t, count=1)
    path.write_text(t.replace('stroke-width="0.6"', 'stroke-width="0.9"'))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("plate", type=Path)
    a.add_argument("--kind", choices=("quadrant", "deck"))
    a.add_argument("--way-in", help="for a plate with a fixed roof: how the part gets to the hole")
    a.add_argument("--passive", help="for a plate that no part goes through: what it is for")
    a.add_argument("--replaces", choices=("raised middle",), help="for a deck that fills the middle and bolts to the hub itself")
    a = a.parse_args()
    folder = a.plate if a.plate.is_dir() else None
    step = folder / "plate.step" if folder else a.plate
    entry = tomllib.loads((folder / "entry.toml").read_text()) if folder else {}
    kind = a.kind or entry.get("kind", "quadrant")
    rows, s = check(step, kind, a.way_in or entry.get("way_in"), a.passive or entry.get("passive"), a.replaces or entry.get("replaces"), through(entry))
    ok = all(r["ok"] for r in rows)
    for r in rows:
        print("pass" if r["ok"] else "FAIL", "|", r["rule"], "|", r["say"])
    if folder:
        (folder / "check.json").write_text(json.dumps(dict(standard=STANDARD, sha256=hashlib.sha256(step.read_bytes()).hexdigest(), shape={f: fingerprint(folder / f) for f in ["plate.step", *(x for x in entry.get("extra_files", []) if x.endswith(".step"))]}, ok=ok, rules=rows), indent=1, ensure_ascii=False) + "\n")
        if s is not None:
            picture(s, folder / "plate.svg")
    print("This plate fits." if ok else "This plate does not fit yet.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
