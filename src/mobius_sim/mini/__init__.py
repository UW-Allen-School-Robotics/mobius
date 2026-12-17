"""MÖBIUS Mini in simulation: the four belts, a Franka FR3 Duo on its bench, three cameras and some pegs that ride.

    import mujoco, mobius_sim
    m, d = mobius_sim.mini_scene()
    mujoco.mj_step(m, d)

Open it in MuJoCo's viewer with `python -m mobius_sim.mini`. The same scene is in scene.xml, and loop.xml holds the belts alone.
"""
import math
from pathlib import Path

import mujoco
import numpy as np
from asset_manager import AssetManager

from mobius_assets import CATALOG_DIR

HERE = Path(__file__).parent
SCENE, LOOP = HERE / "scene.xml", HERE / "loop.xml"
BELTS = ("A", "2", "3", "4")                        # in the order that a part rides them. Belt A is beside the robot.
PEGS = ("round-peg", "hexagon-peg", "rectangle-peg")
SPEED = 0.05                                        # m/s
LENGTH, SLOPE = 0.440, math.asin(60 / 440)          # a belt's length on the level, and how steeply it climbs
CAMERAS = ("loop/overhead", "duo/left/wrist_cam", "duo/right/wrist_cam")


def belt_pose(belt, along=LENGTH / 2, across=0.0):
    """The place and the turn of a frame on a belt's top, for putting something there. X points along the ride and Z points out of the belt.

    along is the distance from the belt's low end in metres, and across is the distance from its middle line, positive toward the middle of the loop."""
    a, s = math.radians(90 * BELTS.index(belt) - 90), SLOPE
    r = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    quat = np.zeros(4)
    mujoco.mju_mat2Quat(quat, (r @ [[math.cos(s), 0, -math.sin(s)], [0, 1, 0], [math.sin(s), 0, math.cos(s)]]).flatten())
    return r @ [along - 0.275, across - 0.254, 0.090 + along * math.tan(s)], quat


def set_belt_speed(m, speed, belt=None):
    """Set one belt's speed in m/s, or every belt's. It works on a compiled model, also between two steps."""
    for g in range(m.ngeom):
        name = m.geom(g).name.split("/")[-1]
        if not name.startswith("belt_") or belt not in (None, name.split("_")[1]):
            continue
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_BOX:
            m.geom_surfacevel[g] = [speed, 0, 0, 0, 0, 0]
        else:                                       # a roller turns about its own axis
            m.geom_surfacevel[g] = [0, 0, 0, 0, 0, -speed / m.geom_size[g, 0]]


def _drop(s, body, prefix):
    """Delete a body with its meshes, so that their names are free again."""
    s.delete(body)
    for mesh in [x for x in s.meshes if x.name.startswith(prefix)]:
        s.delete(mesh)


def mini_spec(arms=True, pegs=PEGS):
    """The scene as an MjSpec, so that you can add your own robot or parts before you compile it.

    pegs is a list of names from mobius_assets, spread evenly along belts 2, 3 and 4. arms=False leaves out the Duo and its bench."""
    s = mujoco.MjSpec.from_file(str(SCENE))
    pegs = tuple(pegs)
    if arms and pegs == PEGS:
        return s
    s.delete(s.key("start"))
    if not arms:
        _drop(s, s.body("duo/duo"), "duo/")
        s.delete(s.body("bench"))
    if pegs != PEGS:
        for i, name in enumerate(PEGS, 1):
            _drop(s, s.body(f"peg_{i}/{name}"), f"peg_{i}/")
        assets, room = AssetManager(CATALOG_DIR), 3 * LENGTH / max(len(pegs), 1)
        for i, name in enumerate(pegs, 1):
            b, along = divmod((i - 0.5) * room, LENGTH)
            pos, quat = belt_pose(BELTS[1 + int(b)], min(max(along, 0.06), LENGTH - 0.06))
            s.worldbody.add_frame(pos=pos + [0, 0, 0.0005], quat=quat).attach_body(mujoco.MjSpec.from_file(assets.get_path(name, "mujoco")).body(name), f"peg_{i}/", "")
    return s


def mini_scene(arms=True, pegs=PEGS, speed=SPEED):
    """MÖBIUS Mini, ready to step: the model, and its data with the arms at their start over belt A and the pegs on the belts."""
    start = mujoco.MjModel.from_xml_path(str(SCENE))
    m = mini_spec(arms, pegs).compile()
    set_belt_speed(m, speed)
    d = mujoco.MjData(m)
    if arms:
        key = start.key("start")
        for j in range(start.njnt):
            name = start.joint(j).name
            if name.startswith("duo/"):
                d.joint(name).qpos[0] = key.qpos[start.jnt_qposadr[j]]
        for a in range(start.nu):
            d.actuator(start.actuator(a).name).ctrl[0] = key.ctrl[a]
    mujoco.mj_forward(m, d)
    return m, d
