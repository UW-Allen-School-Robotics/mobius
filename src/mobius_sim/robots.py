"""Robots for the simulation. A robot is a MuJoCo file, where it stands, and how its joints are driven.

MÖBIUS isn't tied to one arm. Describe yours with a Robot, and the environment attaches it.
"""
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import mujoco
import numpy as np


@dataclass
class Robot:
    name: str
    xml: Path
    root: str                                       # the body to attach
    joints: list[str]
    gripper: str                                    # the actuated gripper joint
    open_close: tuple[float, float]                 # its position when open and when closed
    tool: str                                       # a site between the fingertips: X closes, Z points out
    home: list[float]                               # the joints' angles at the start of a trial
    base: tuple[float, float, float]                # where it stands, in the MÖBIUS frame
    gains: list[tuple[float, float, float]]         # kp, kv and the torque limit of each joint
    grip: tuple[float, float, float]                # the same for the gripper
    fingers: list[str] = field(default_factory=list)  # every gripper joint, if the actuated one moves others
    wrist_camera: str | None = None
    edit: Callable | None = None                    # changes the MjSpec before it is attached
    extra: dict = field(default_factory=dict)

    def spec(self):
        s = mujoco.MjSpec.from_file(str(self.xml))
        s.meshdir = str(self.xml.parent / s.meshdir)
        if self.edit:
            self.edit(s)
        for b in s.bodies:
            b.gravcomp = 1.0
        for q in s.sites:
            q.group = 4                             # out of the cameras' sight
        for name, (kp, kv, limit) in [*zip(self.joints, self.gains), (self.gripper, self.grip)]:
            a = s.add_actuator(name=name, target=name, trntype=mujoco.mjtTrn.mjTRN_JOINT, biastype=mujoco.mjtBias.mjBIAS_AFFINE)
            a.gainprm[0], a.biasprm[1], a.biasprm[2] = kp, -kp, -kv
            a.forcelimited, a.forcerange = 1, [-limit, limit]
        return s


PAD = 0.032                                         # the length of finger that touches a part


def _yam(s):
    """MuJoCo collides a finger's mesh as its convex hull, which fills the space between the fingers. A box at each tip replaces it."""
    m = s.compile()
    d = mujoco.MjData(m)
    mujoco.mj_kinematics(m, d)
    out = d.xmat[m.body("gripper").id].reshape(3, 3)[:, 2]
    for side in ("left", "right"):
        b = m.body(f"pad_{side}").id
        g = next(i for i in range(m.ngeom) if m.geom_bodyid[i] == b)
        k = m.geom_dataid[g]
        v = m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k] + m.mesh_vertnum[k]]
        v = (v @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g] - d.xpos[b]) @ d.xmat[b].reshape(3, 3)
        z = d.xmat[b].reshape(3, 3).T @ out
        i = int(np.argmax(np.abs(z)))
        along = v[:, i] * np.sign(z[i])
        tip = v[along > along.max() - PAD]
        body = s.body(f"pad_{side}")
        for q in body.geoms:
            q.contype = q.conaffinity = 0
        body.add_geom(name=f"pad_{side}", type=mujoco.mjtGeom.mjGEOM_BOX, pos=(tip.min(0) + tip.max(0)) / 2, size=np.maximum(np.ptp(tip, 0) / 2, 0.002),
                      rgba=[0, 0, 0, 0], mass=0, friction=[1.0, 0.02, 0.001], condim=4, solref=[0.004, 1], group=3)
    for n in ("carriage_left", "carriage_right"):
        for q in s.geoms:
            if q.meshname == n:
                q.contype = q.conaffinity = 0
    s.add_exclude(bodyname1="base", bodyname2="link1")
    for j in s.joints:
        slide = j.name in ("joint7", "joint8")
        j.armature, j.damping[0] = (0.01, 2.0) if slide else (0.02, 0.5)


def yam_bench(xml=None, base=(-0.554, 0.150, 0.250)):
    """Our YAM, with its own printed fingers and wrist camera. Pass the path of its MuJoCo file, or set MOBIUS_YAM_XML. The file isn't public yet.

    The gains come from our earlier simulations. Nobody has matched them to the arm. The base stands where the design
    puts the left arm, on a 250 mm riser, as in experiments/two-yam-arms/experiment.toml."""
    xml = xml or os.environ.get("MOBIUS_YAM_XML")
    if not xml:
        raise FileNotFoundError("Set MOBIUS_YAM_XML to the path of a MuJoCo file of the YAM. Ours isn't public yet. To use another arm, describe it with mobius_sim.Robot.")
    return Robot(name="yam", xml=Path(xml).expanduser().resolve(), root="base", joints=[f"joint{i}" for i in range(1, 7)], gripper="joint7", open_close=(0.0475, 0.0), tool="grasp_site",
                 home=[0.0] * 6, base=base, gains=[(180, 12, 27), (260, 16, 27), (200, 12, 27), (60, 3, 7), (40, 2, 7), (30, 1.5, 7)], grip=(2000, 40, 30), fingers=["joint7", "joint8"], wrist_camera="limelight", edit=_yam,
                 extra=dict(tip_past_tool=0.030, pad=PAD))
