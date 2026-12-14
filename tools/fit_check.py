"""Drop every peg at every hole of each plate, and record which ones fall through.

    uv run --python 3.12 --group dev python tools/fit_check.py                         # writes docs/sim-fit-check.json
    uv run --python 3.12 --group dev python tools/fit_check.py --timestep 0.002 --out /tmp/fit.json

It finds the models through asset_manager, as a user would. Each peg starts upright, 2 mm above the plate, and falls under its own weight.
  free    the peg can tip, as if a gripper had let go of it.
  guided  the peg can slide and turn but not tip, as if a gripper held it upright and followed the hole. This is the fairest test of a wrong hole.
A peg passes when all of it is below the plate. "gap" is the clearance on each side from the CAD sizes alone, at the peg's best angle.
"""
import argparse
import json
import math
import platform
import time
from pathlib import Path

import mujoco
import numpy as np
from asset_manager import AssetManager

from mobius_assets import CATALOG_DIR

ROOT = Path(__file__).resolve().parent.parent
SECONDS = 1.5
MM = 1000.0


def outline(assets, peg):
    """The peg's corners in mm, and the radius to add round them."""
    g = assets.get(peg)["geometric_properties"]
    if g["type"] == "cylinder":
        return np.zeros((1, 2)), g["radius"] * MM
    if g["type"] == "box":
        x, y = (v * MM / 2 for v in g["size"][:2])
        return np.array([[x, y], [-x, y], [-x, -y], [x, -y]]), 0.0
    r, n = g["across_corners"] * MM / 2, g["sides"]
    return np.array([[r * math.cos(a), r * math.sin(a)] for a in (math.pi / 2 + 2 * math.pi * i / n for i in range(n))]), 0.0


def gap(assets, peg, hole, yaw):
    """The clearance on each side at one angle. Every shape here is symmetric about its middle, so the centred peg is the best case."""
    pts, r = outline(assets, peg)
    c, s = math.cos(yaw), math.sin(yaw)
    pts = pts @ np.array([[c, s], [-s, c]])
    own, grow = outline(assets, hole["accepts"])
    if len(own) == 1:
        return grow + hole["clearance"] * MM - (np.linalg.norm(pts, axis=1).max() + r)
    side = np.roll(own, -1, 0) - own
    n = np.stack([side[:, 1], -side[:, 0]], 1) / np.linalg.norm(side, axis=1)[:, None]
    n *= np.sign((n * own).sum(1))[:, None]
    return float(((n * own).sum(1) + hole["clearance"] * MM - ((pts @ n.T).max(0) + r)).min())


def world(assets, plate, peg, guided, timestep):
    """The plate and one peg, attached from their own files."""
    s = mujoco.MjSpec()
    s.option.timestep = timestep
    s.worldbody.add_frame().attach_body(mujoco.MjSpec.from_file(assets.get_path(plate, "mujoco")).body(plate), "plate/", "")
    p = mujoco.MjSpec.from_file(assets.get_path(peg, "mujoco"))
    body = p.body(peg)
    if guided:
        p.delete(p.joint(peg))
        for name, kind, axis in (("x", "SLIDE", [1, 0, 0]), ("y", "SLIDE", [0, 1, 0]), ("z", "SLIDE", [0, 0, 1]), ("yaw", "HINGE", [0, 0, 1])):
            body.add_joint(name=name, type=getattr(mujoco.mjtJoint, f"mjJNT_{kind}"), axis=axis)
        body.pos = [0, 0, 0]
    s.worldbody.add_frame().attach_body(body, "peg/", "")
    return s.compile()


def start(assets, peg, hole):
    """Where the peg's middle starts: 2 mm above the hole."""
    x, y, z = hole["top"]
    return x, y, z + assets.get(peg)["dimensions"][2] / 2 + 0.002


def drop(assets, m, d, peg, hole, guided, at, yaw):
    """True when all of the peg falls below the hole and its sleeve."""
    through = hole["top"][2] - hole["depth"] - assets.get(peg)["dimensions"][2] / 2 - 0.005
    mujoco.mj_resetData(m, d)
    d.qpos[:] = [*at, yaw] if guided else [*at, math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)]
    b = m.body(f"peg/{peg}").id
    for _ in range(int(SECONDS / m.opt.timestep)):
        mujoco.mj_step(m, d)
        if d.xpos[b][2] < through:
            return True
    return False


def check(assets, plate, a):
    """Every peg at every hole of one plate."""
    rng = np.random.default_rng(a.seed)
    angles = np.radians(np.arange(0, 180, a.step_deg))
    rows, own = [], []
    for peg in assets.by_category("peg"):
        for guided in (False, True):
            m = world(assets, plate, peg, guided, a.timestep)
            d = mujoco.MjData(m)
            mode = "guided" if guided else "free"
            for h in assets.get(plate)["mobius"]["holes"]:
                at = start(assets, peg, h)
                passed = sum(drop(assets, m, d, peg, h, guided, at, yaw) for yaw in angles)
                gaps = [gap(assets, peg, h, yaw) for yaw in angles]
                rows.append(dict(peg=peg, hole=h["name"], depth_mm=round(h["depth"] * MM, 1), own=h["accepts"] == peg, mode=mode, drops=len(angles), passed=passed,
                                 gap_mm=round(float(max(gaps)), 2) + 0.0, angles_with_a_gap=int(sum(g > 0.005 for g in gaps))))
                if h["accepts"] == peg:
                    ok = sum(drop(assets, m, d, peg, h, guided, (at[0] + rng.uniform(-1, 1) / MM, at[1] + rng.uniform(-1, 1) / MM, at[2]), math.radians(rng.uniform(-2, 2))) for _ in range(a.tries))
                    own.append(dict(peg=peg, mode=mode, drops=a.tries, passed=ok))
    return dict(own_hole=own, every_hole=rows)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("plates", nargs="*", help="plates to check. The default is every plate that takes pegs.")
    a.add_argument("--timestep", type=float, default=0.0005)
    a.add_argument("--step-deg", type=float, default=2.5, help="the angle between tries in the sweep")
    a.add_argument("--tries", type=int, default=40, help="drops of each peg at its own hole, with a small random error")
    a.add_argument("--seed", type=int, default=0)
    a.add_argument("--out", type=Path, default=ROOT / "docs" / "sim-fit-check.json")
    a = a.parse_args()
    assets = AssetManager(CATALOG_DIR)
    out = dict(mujoco=mujoco.__version__, machine=platform.machine(), timestep=a.timestep, seed=a.seed, plates={})
    print(f"MuJoCo {mujoco.__version__} on {platform.machine()}, {1000 * a.timestep:g} ms steps")
    for plate in a.plates or [p for p in assets.by_category("plate") if "maze" not in assets.get(p)["category"]]:
        began = time.time()
        r = out["plates"][plate] = check(assets, plate, a)
        print(f"\n{plate}, {time.time() - began:.0f} s\n  Each peg at its own hole, up to 1 mm and 2° off:")
        for x in r["own_hole"]:
            print(f"    {x['peg']:14} {x['mode']:7} {x['passed']}/{x['drops']}")
        print("  Each peg at every hole, at every angle:")
        for x in r["every_hole"]:
            print(f"    {x['peg']:14} {x['hole']:10} {x['depth_mm']:4g} mm deep  {x['mode']:7} {x['passed']:3}/{x['drops']}  gap {x['gap_mm']:+.2f} mm at best, above zero at {x['angles_with_a_gap']} angles{'  (own hole)' if x['own'] else ''}")
    a.out.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
