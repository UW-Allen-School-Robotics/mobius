"""Where should a Franka Research 3 stand at MÖBIUS? A reach study over places on the wing, for two hands, each with a ZED Mini on the wrist.

    uv run --python 3.12 python tools/franka_reach.py <menagerie checkout> [out.json]

The arm is MuJoCo Menagerie's franka_fr3. The hands are Menagerie's Franka Hand (from franka_emika_panda) and its Robotiq 2F-85, which DROID uses.
The scene is the simulation's own: belt A, the FMB plate and the maze plate, plus the tabletop round the loop and the camera post. Metres, MÖBIUS frame.

From each base place it asks for the moves the tasks need, with the hand pointing straight down and at every direction the fingers can close in
(every 15 degrees, modulo 180):
- **Pick:** above a peg standing on belt A, down to its grasp, and up until the peg is clear of the tabletop. 15 starts in the area where trials start.
- **Insert:** above each hole, down until the peg is 20 mm in. The three holes on the FMB plate and on the maze plate.
- **Maze:** 20 mm to each side of each maze hole, with the part's foot just above the plate.
A move counts when every point on it has an answer with each joint 5 degrees inside its limits, nothing in the arm touching itself and the whole robot
at least 5 mm from the scene. It solves poses only, and nothing moves.
"""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import mujoco
import numpy as np

from mobius_sim import yam
from mobius_sim.env import BELT, START, UNDERSIDE, InsertionEnv

MENAGERIE = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
MARGIN_DEG, CLEAR = 5.0, 0.005
ZED = (0.06225, 0.01525, 0.01325)                 # the ZED Mini's half sizes: 124.5 x 30.5 x 26.5 mm
ZED_AT = (0.075, 0.025)                           # assumed: its middle 75 mm beside the hand's axis, across the fingers, and 25 mm past the flange
TABLETOP = (0.276, 0.294, 0.345, 0.408)           # the tabletop's underside and top, the half width of its hole round the loop, and how far it reaches
TOP_NEAR = True                                   # False: the robot's wing has a cut-out, so no tabletop stands between the robot and belt A
POST = 0.012                                      # the camera post's half width: one 24 mm goRAIL in the middle
FLANGE_TO_HAND = 0.107
YAWS = [math.radians(a) for a in range(0, 360, 15)]           # all the way round: the camera makes the hand lopsided
HANDS = ("franka_hand", "robotiq_2f85")


def belt_top(y):
    b = BELT
    return b["z_in"] + (b["y_in"] - y) * (b["z_out"] - b["z_in"]) / (b["y_in"] - b["y_out"])


def holes(plate):
    e = InsertionEnv(yam(), plate=plate, cameras=False)
    return [np.array(h["top"]) + [0, 0, UNDERSIDE] for h in e.holes]


def scene(plate):
    """The simulation's own scene for this plate, with no robot, plus the tabletop and the post."""
    e = InsertionEnv(yam(), plate=plate, cameras=False)
    s = mujoco.MjSpec()
    s.option.integrator, s.option.cone, s.option.impratio = mujoco.mjtIntegrator.mjINT_IMPLICITFAST, mujoco.mjtCone.mjCONE_ELLIPTIC, 10
    w, box = s.worldbody, mujoco.mjtGeom.mjGEOM_BOX
    w.add_geom(name="board", type=box, pos=[-0.1, 0, -0.009], size=[0.61, 0.381, 0.009])
    b = BELT
    run, rise = b["y_in"] - b["y_out"], b["z_out"] - b["z_in"]
    slope = math.atan2(rise, run)
    half, thick = math.hypot(run, rise) / 2 + 0.016, 0.010
    mid = np.array([b["x"], (b["y_in"] + b["y_out"]) / 2, (b["z_in"] + b["z_out"]) / 2]) - thick * np.array([0, math.sin(slope), math.cos(slope)])
    w.add_geom(name="belt_A", type=box, pos=mid, size=[b["width"] / 2, half, thick], quat=[math.cos(slope / 2), -math.sin(slope / 2), 0, 0])
    lo, hi, hole, reach = TABLETOP
    t, mid_z = (hi - lo) / 2, (hi + lo) / 2
    if TOP_NEAR:
        w.add_geom(name="top_near", type=box, pos=[-(hole + reach) / 2, 0, mid_z], size=[(reach - hole) / 2, reach, t])
    for sgn in (-1, 1):
        w.add_geom(name=f"top_side{sgn}", type=box, pos=[0, sgn * (hole + reach) / 2, mid_z], size=[hole, (reach - hole) / 2, t])
    w.add_geom(name="post", type=box, pos=[0, 0, 0.55], size=[POST, POST, 0.46])
    w.add_geom(name="post_head", type=box, pos=[0, 0, 1.02], size=[0.058, 0.030, 0.008])
    plate_spec = mujoco.MjSpec.from_file(e.assets.get_path(plate, "mujoco"))
    w.add_frame(pos=[0, 0, UNDERSIDE]).attach_body(plate_spec.body(plate), "plate/", "")
    return s


def robot(s, hand, base):
    """Attach the FR3 with this hand and a ZED Mini at base, facing +X. Returns the names of the tool site and the joints."""
    arm = mujoco.MjSpec.from_file(str(MENAGERIE / "franka_fr3" / "fr3.xml"))
    link7 = arm.body("fr3_link7")
    if hand == "franka_hand":
        h = mujoco.MjSpec.from_file(str(MENAGERIE / "franka_emika_panda" / "hand.xml"))
        body = h.body("hand")
        body.quat = [1, 0, 0, 0]
        f = link7.add_frame(pos=[0, 0, FLANGE_TO_HAND], quat=[math.cos(-math.pi / 8), 0, 0, math.sin(-math.pi / 8)])   # Franka mounts it 45 degrees round
        f.attach_body(body, "h/", "")
        pad, close = 0.0584 + 0.0445, np.array([math.cos(-math.pi / 4 + math.pi / 2), math.sin(-math.pi / 4 + math.pi / 2), 0])      # the fingers slide along the hand's y
    else:
        h = mujoco.MjSpec.from_file(str(MENAGERIE / "robotiq_2f85" / "2f85.xml"))
        f = link7.add_frame(pos=[0, 0, FLANGE_TO_HAND])
        f.attach_body(h.body("base_mount"), "h/", "")
        pad, close = 0.007 + 0.0038 + 0.145, np.array([1.0, 0, 0])              # the pinch site. The base turns -90 degrees, so its y is the flange's x
    side = np.cross([0, 0, 1], close)
    xa = close
    link7.add_site(name="tool", pos=[0, 0, FLANGE_TO_HAND + pad], xyaxes=[*xa, *np.cross([0, 0, 1], xa)])
    zq = np.zeros(4)
    mujoco.mju_mat2Quat(zq, np.column_stack([close, side, [0, 0, 1]]).flatten())
    link7.add_geom(name="zed", type=mujoco.mjtGeom.mjGEOM_BOX, size=ZED, pos=[*(ZED_AT[0] * side[:2]), FLANGE_TO_HAND + ZED_AT[1]], quat=zq)
    s.attach(arm, prefix="r/", frame=s.worldbody.add_frame(pos=list(base)))
    return "r/tool", [f"r/fr3_joint{i}" for i in range(1, 8)]


_W = {}


def ready(hand, base):
    out = {}
    for plate in ("fmb-quadrant", "maze-quadrant"):
        s = scene(plate)
        tool, joints = robot(s, hand, base)
        m = s.compile()
        robot_root = m.body("r/fr3_link0").id
        mine = np.array([m.body_rootid[b] == m.body_rootid[robot_root] for b in m.geom_bodyid])
        for g in np.where(mine)[0]:
            if m.geom_contype[g] or m.geom_conaffinity[g]:
                m.geom_margin[g] = CLEAR
        jid = [m.joint(j).id for j in joints]
        rng = m.jnt_range[jid]
        lo, hi = rng[:, 0] + math.radians(MARGIN_DEG), rng[:, 1] - math.radians(MARGIN_DEG)
        d = mujoco.MjData(m)
        if hand == "franka_hand":                                   # the fingers hold a 34 mm peg
            for j in ("r/h/finger_joint1", "r/h/finger_joint2"):
                d.qpos[m.jnt_qposadr[m.joint(j).id]] = 0.017
        in_hand = np.array([m.body(b).name.startswith("r/h/") for b in m.geom_bodyid])
        out[plate] = dict(m=m, d=d, site=m.site(tool).id, qadr=m.jnt_qposadr[jid], dofs=m.jnt_dofadr[jid], lo=lo, hi=hi, mine=mine,
                          in_hand=in_hand, rng=rng, base=np.array(base))
    return out


def ok(w, q):
    """Is this pose clear of the scene and of itself?"""
    m, d = w["m"], w["d"]
    d.qpos[w["qadr"]] = q
    mujoco.mj_kinematics(m, d)
    mujoco.mj_collision(m, d)
    for c in d.contact[:d.ncon]:
        a, b = w["mine"][c.geom1], w["mine"][c.geom2]
        if a and b:
            if c.dist < 0 and not (w["in_hand"][c.geom1] and w["in_hand"][c.geom2]):      # the hand's own linkages touch by design
                return False
        elif a or b:
            if c.dist < CLEAR:
                return False
    return True


def solve(w, p, yaw, warm):
    """Joint angles that put the tool at p, pointing down, with the fingers closing along yaw. None if there are none."""
    m, d = w["m"], w["d"]
    c, s_ = math.cos(yaw), math.sin(yaw)
    R = np.column_stack([[c, s_, 0], [s_, -c, 0], [0, 0, -1.0]])
    rel = p - w["base"]
    aim = math.atan2(rel[1], rel[0])
    seeds = [warm] if warm is not None else []
    for q2, q4 in ((0.2, -2.3), (-0.3, -2.6), (0.6, -1.8), (0.9, -1.4)):
        for turn in (0.0, math.pi, -math.pi):
            seeds.append(np.array([aim, q2, 0, q4, 0, q2 - q4, math.pi / 4 + turn]))      # q6 = q2 - q4 points the hand straight down
    jp, jr = np.zeros((3, m.nv)), np.zeros((3, m.nv))
    for q0 in seeds:
        q = np.clip(q0, w["lo"], w["hi"])
        for _ in range(80):
            d.qpos[w["qadr"]] = q
            mujoco.mj_kinematics(m, d)
            mujoco.mj_comPos(m, d)
            T, o = d.site_xmat[w["site"]].reshape(3, 3), d.site_xpos[w["site"]]
            e = p - o
            r = 0.5 * sum(np.cross(T[:, i], R[:, i]) for i in range(3))
            if np.linalg.norm(e) < 5e-4 and np.linalg.norm(r) < 0.01:
                return q if ok(w, q) else None
            mujoco.mj_jacSite(m, d, jp, jr, w["site"])
            J = np.vstack([jp[:, w["dofs"]], 0.3 * jr[:, w["dofs"]]])
            err = np.concatenate([e, 0.3 * r])
            dq = J.T @ np.linalg.solve(J @ J.T + 1e-4 * np.eye(6), err)
            q = np.clip(q + np.clip(dq, -0.3, 0.3), w["lo"], w["hi"])
    return None


def path(w, points, yaw, q=None):
    """Every point of a move, solved in turn from the last. Returns (the least joint room in degrees, the last answer), or None."""
    room = 180.0
    for p in points:
        q = solve(w, np.array(p), yaw, q)
        if q is None:
            return None
        room = min(room, math.degrees(min((q - w["rng"][:, 0]).min(), (w["rng"][:, 1] - q).min())))
    return room, q


PICKS = [(BELT["x"] + dx, y) for dx in (-START["x"], 0, START["x"]) for y in np.linspace(*START["y"], 5)]
GRIP, ABOVE, RISE = 0.022, 0.070, 0.40            # as the scripted arm: the pads 22 mm down the peg, waiting 70 mm above, and lifting to 400 mm
AWAY = [(0, 0), (-0.03, 0), (0, 0.03), (-0.03, 0.03), (0, 0.06), (-0.06, 0), (-0.03, 0.06), (0, 0.10), (-0.03, 0.10), (0, 0.14)]   # scripted.py's
FACES = {"round": range(24), "hexagon": (0, 4, 8, 12, 16, 20), "rectangle": (0, 6, 12, 18)}      # the hand directions, in 15 degree steps, that close on a peg's faces
FMB, MAZE = None, None


def pick(w, x, y, yaw):
    """Down onto a peg, from straight above or on a slant, then slide it along the belt and lift it, as the scripted arm does."""
    tip = np.array([x, y, belt_top(y) + 0.060 - GRIP])
    for off in AWAY[:4]:
        got = path(w, [tip + [*off, ABOVE], tip], yaw)
        if got:
            break
    else:
        return None
    for off in AWAY:
        up = path(w, [tip + [*off, 0.012], [tip[0] + off[0], tip[1] + off[1], RISE]], yaw, got[1])
        if up:
            return min(got[0], up[0])
    return None


def study(job):
    hand, base = job
    w = ready(hand, base)
    rooms = []

    def keep(r):
        if r is not None:
            rooms.append(r if isinstance(r, float) else r[0])
            return True
        return False

    F = [{i for i, yaw in enumerate(YAWS) if keep(pick(w["fmb-quadrant"], x, y, yaw))} for x, y in PICKS]
    I, M = {}, {}
    for plate, tops in (("fmb-quadrant", FMB), ("maze-quadrant", MAZE)):
        for n, top in enumerate(tops):
            held = top[2] + 0.060 - GRIP                      # the pads' middle when the peg's foot is at the hole's top
            I[plate, n] = {i for i, yaw in enumerate(YAWS) if keep(path(w[plate], [(top[0], top[1], held + 0.10), (top[0], top[1], held + 0.01), (top[0], top[1], held - 0.02)], yaw))}
            if plate == "maze-quadrant":
                pts = [(top[0] + dx, top[1] + dy, held + 0.005) for dx, dy in ((0.02, 0), (-0.02, 0), (0, 0.02), (0, -0.02))]
                M[n] = {i for i, yaw in enumerate(YAWS) if keep(path(w[plate], pts, yaw))}
    # The FMB plate: every start, peg and turn of the peg on the belt. The hand closes on one pair of faces, and the same pair must suit its hole.
    shape_hole = {"round": 0, "hexagon": 1, "rectangle": 2}
    fmb = [any((t + f) % 24 in Fs and f in I["fmb-quadrant", shape_hole[k]] for f in FACES[k]) for Fs in F for k in FACES for t in range(12)]
    maze = [bool(Fs & I["maze-quadrant", n] & M[n]) for Fs in F for n in range(3)]
    return dict(hand=hand, base=[round(v, 3) for v in base], fmb=round(sum(fmb) / len(fmb), 3), maze=round(sum(maze) / len(maze), 3),
                picks=sum(len(Fs) for Fs in F), holes=sum(len(v) for v in I.values()), steer=sum(len(v) for v in M.values()),
                room=round(min(rooms), 1) if rooms else 0.0, room_median=round(float(np.median(rooms)), 1) if rooms else 0.0)


def init():
    global FMB, MAZE
    FMB, MAZE = holes("fmb-quadrant"), holes("maze-quadrant")


def footprint():
    """How far the FR3's base reaches round its middle, from its collision mesh: (least, most) in metres."""
    m = mujoco.MjSpec.from_file(str(MENAGERIE / "franka_fr3" / "fr3.xml")).compile()
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    g = m.geom("fr3_link0_collision").id
    a, n = m.mesh_vertadr[m.geom_dataid[g]], m.mesh_vertnum[m.geom_dataid[g]]
    v = m.mesh_vert[a:a + n] @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g]
    return v.min(0), v.max(0)


SETUPS = {                                        # (hand, camera's place beside the axis and past the flange, tabletop strip in front of the robot)
    "Robotiq 2F-85, ZED Mini beside the fingers": ("robotiq_2f85", (0.075, 0.025), True),
    "Robotiq 2F-85, ZED Mini up the wrist": ("robotiq_2f85", (0.075, -0.040), True),
    "Franka Hand, ZED Mini beside the fingers": ("franka_hand", (0.055, 0.025), True),
    "Franka Hand, ZED Mini beside the fingers, strip cut away": ("franka_hand", (0.055, 0.025), False),
}


def run(job):
    global ZED_AT, TOP_NEAR
    name, base = job
    hand, ZED_AT, TOP_NEAR = SETUPS[name]                 # set on every job: a worker keeps its globals from one job to the next
    return study((hand, base)) | dict(setup=name)


def main():
    init()
    lo, hi = footprint()
    print(f"FR3 base: X {lo[0] * 1000:.0f} to {hi[0] * 1000:.0f} mm and Y {lo[1] * 1000:.0f} to {hi[1] * 1000:.0f} mm round its middle")
    grid = [(x, y, z) for z in (0.244, 0.294, 0.344, 0.394) for x in np.arange(-0.84, -0.47, 0.04) for y in np.arange(-0.24, 0.241, 0.06)]
    grid = [tuple(round(float(v), 3) for v in g) for g in grid]
    with Pool(initializer=init) as pool:
        rows = pool.map(run, [(n, g) for n in SETUPS for g in grid], chunksize=1)
    Path(sys.argv[2] if len(sys.argv) > 2 else "franka_reach.json").write_text(json.dumps(dict(footprint=[lo.tolist(), hi.tolist()], rows=rows)))
    for n in SETUPS:
        rs = [r for r in rows if r["setup"] == n]
        every = [r for r in rs if r["fmb"] == 1 and r["maze"] == 1]
        level = [r for r in every if r["base"][2] == 0.294]
        print(f"{n}: every move from {len(every)} of {len(rs)} places, {len(level)} of them level with the tabletop")


if __name__ == "__main__":
    main()
