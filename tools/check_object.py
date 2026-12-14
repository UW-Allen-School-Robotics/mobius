"""Check that an object can ride MÖBIUS, and draw it for its card.

    uv run --python 3.12 --with cadquery python tools/check_object.py catalog/objects/<your-object>

It reads object.step, then writes object_print.stl, object.svg and check.json. Sizes are in millimetres. docs/plate-standard.md has the limits.
"""
import hashlib
import json
import sys
import tomllib
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_plate import fingerprint, picture, solids  # noqa: E402

LONGEST, SLOT, PETG = 60.0, 44.0, 1.27e-3


def check(path):
    bodies = solids(path)
    rows = [dict(rule="One valid solid", ok=len(bodies) == 1 and bodies[0].isValid(), say=f"The file holds {len(bodies)} solid{'s' if len(bodies) != 1 else ''}.")]
    if not bodies:
        return rows, None, {}
    s = bodies[0]
    size = sorted(s.BoundingBox().__dict__[k] for k in ("xlen", "ylen", "zlen"))
    rows.append(dict(rule="It is short enough for the chute", ok=size[2] <= LONGEST + .05, say=f"Its longest side is {size[2]:.1f} mm. The limit is {LONGEST:.0f} mm."))
    rows.append(dict(rule="It fits the chute's opening", ok=size[1] <= SLOT + .05, say=f"Its next side is {size[1]:.1f} mm. The opening is {SLOT:.0f} mm wide."))
    return rows, s, dict(size=[round(v, 1) for v in size[::-1]], grams=round(s.Volume() * PETG))


def main():
    folder = Path(sys.argv[1])
    step = folder / "object.step"
    rows, s, facts = check(step)
    ok = all(r["ok"] for r in rows)
    for r in rows:
        print("pass" if r["ok"] else "FAIL", "|", r["rule"], "|", r["say"])
    (folder / "check.json").write_text(json.dumps(dict(sha256=hashlib.sha256(step.read_bytes()).hexdigest(), shape={"object.step": fingerprint(step)}, ok=ok, **facts, rules=rows), indent=1, ensure_ascii=False) + "\n")
    if s is not None:
        b = s.BoundingBox()
        cq.exporters.export(cq.Workplane(obj=s.translate(cq.Vector(-b.center.x, -b.center.y, -b.zmin))), str(folder / "object_print.stl"), tolerance=0.02, angularTolerance=0.1)
        entry = tomllib.loads((folder / "entry.toml").read_text()) if (folder / "entry.toml").exists() else {}
        picture(s, folder / "object.svg", **(dict(turn=270 - entry["show_side"], tip=66) if "show_side" in entry else {}))
    print("This object can ride MÖBIUS." if ok else "This object does not fit yet.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
