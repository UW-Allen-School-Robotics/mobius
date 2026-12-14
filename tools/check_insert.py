"""Check that an insert fits a cut-out in the MÖBIUS tabletop.

    uv run --python 3.12 --with cadquery python tools/check_insert.py catalog/inserts/<your-insert>

It reads insert.step, then writes check.json and insert.svg. The origin is the insert's middle on its underside, the notch faces the robot at -X
and up is +Z. Sizes are in millimetres. docs/insert-standard.md explains every rule in words.
"""
import hashlib
import json
import sys
import tomllib
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_plate import SLIP, box, fingerprint, less, meet, one, picture, solids, vol  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STANDARD = 1
S = dict(size=119.0, inner=102.0, rim=6.0, high=100.0, low=100.0, bed=256.0)      # high and low count from the tabletop, which is level with the rim


def check(path, lifts_by=None):
    """lifts_by says how a hand takes out an insert that has no finger notch and nothing to hold above the table."""
    blank = one(solids(ROOT / "site" / "files" / "blank-insert.step"))
    bodies, rows = solids(path), []

    def rule(name, ok, say):
        rows.append(dict(rule=name, ok=bool(ok), say=say))
    rule("One or more valid solids", bodies and all(b.isValid() for b in bodies), f"The file holds {len(bodies)} solid{'s' if len(bodies) != 1 else ''}.")
    if not bodies:
        return rows, None
    s, h, r = one(bodies), S["inner"] / 2, S["rim"]
    edge = less(box(-200, 200, -200, 200, 0, r), box(-h, h, -h, h, -1, r + 1))     # the part of the rim that sits on the table's ledge
    gone = vol(less(meet(blank, edge), s))
    rule("The rim rests on the ledge", gone < SLIP, "The rim is whole all the way round." if gone < SLIP else f"{gone:.0f} mm³ is missing from the rim. Keep the outer 8.5 mm as it is in the blank.")
    b = blank.BoundingBox()
    notch = box(b.xmin, -h, -h, h, 0, r)                                           # a design may leave out the finger notch
    room = blank.fuse(box(-h, h, -h, h, r - S["low"], r + S["high"]), notch)
    over = less(s, room)
    out, say = vol(over), "It stays inside its space."
    if out >= SLIP:
        o = over.BoundingBox()
        say = f"{out:.0f} mm³ is outside the allowed space, between X {o.xmin:.0f} and {o.xmax:.0f}, Y {o.ymin:.0f} and {o.ymax:.0f}, Z {o.zmin:.0f} and {o.zmax:.0f}."
    rule("It stays inside its space", out < SLIP, say)
    grip = cq.Solid.makeCylinder(8, 60, cq.Vector(-S["size"] / 2 + 10, 0, -30))
    b = s.BoundingBox()
    lifts = vol(meet(grip, s)) < SLIP or b.zmax > r + 15 or lifts_by
    rule("A hand can lift it out", lifts, "It has the finger notch." if vol(meet(grip, s)) < SLIP else lifts_by or "It has no finger notch, and it stands high enough to hold." if lifts else "It has no finger notch, and nothing stands up to hold. Keep the blank's notch, or say how to lift it with lifts_by in its entry.toml.")
    rule("It fits a 256 mm print bed", max(b.xlen, b.ylen) <= S["bed"], f"It measures {b.xlen:.0f} × {b.ylen:.0f} × {b.zlen:.0f} mm.")
    return rows, s


def main():
    folder = Path(sys.argv[1])
    step, entry = folder / "insert.step", tomllib.loads((folder / "entry.toml").read_text())
    rows, s = check(step, entry.get("lifts_by"))
    ok = all(r["ok"] for r in rows)
    for r in rows:
        print("pass" if r["ok"] else "FAIL", "|", r["rule"], "|", r["say"])
    (folder / "check.json").write_text(json.dumps(dict(standard=STANDARD, sha256=hashlib.sha256(step.read_bytes()).hexdigest(), shape={f: fingerprint(folder / f) for f in ["insert.step", *(x for x in entry.get("extra_files", []) if x.endswith(".step"))]}, ok=ok, rules=rows), indent=1, ensure_ascii=False) + "\n")
    if s is not None:
        picture(s, folder / "insert.svg", turn=90 + 28, tip=52)
    print("This insert fits." if ok else "This insert does not fit yet.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
