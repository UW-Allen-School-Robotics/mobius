"""Robots for the simulation. A robot is a MuJoCo file, where it stands, and how its joints are driven.

MÖBIUS isn't tied to one arm. Describe yours with a Robot, and the environment attaches it.
"""
import math
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import mujoco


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
    gains: list[tuple[float, float, float]] | None = None  # kp, kv and the torque limit of each joint. None keeps the model's own actuators.
    grip: tuple[float, float, float] | None = None  # the same for the gripper
    fingers: list[str] = field(default_factory=list)  # every gripper joint, if the actuated one moves others
    wrist_camera: str | None = None
    top_camera: dict | None = None                  # the robot's own camera over its workspace: pos in the MÖBIUS frame, down_deg below level, facing +X, and fovy
    edit: Callable | None = None                    # changes the MjSpec before it is attached
    extra: dict = field(default_factory=dict)

    def spec(self):
        s = mujoco.MjSpec.from_file(str(self.xml))
        s.meshdir = str(self.xml.parent / s.meshdir)
        if self.edit:
            self.edit(s)
        for q in s.sites:
            q.group = 4                             # out of the cameras' sight
        if self.gains is None:                      # the model must drive the joints in this order, and the gripper last
            return s
        for b in s.bodies:
            b.gravcomp = 1.0
        for name, (kp, kv, limit) in [*zip(self.joints, self.gains), (self.gripper, self.grip)]:
            a = s.add_actuator(name=name, target=name, trntype=mujoco.mjtTrn.mjTRN_JOINT, biastype=mujoco.mjtBias.mjBIAS_AFFINE)
            a.gainprm[0], a.biasprm[1], a.biasprm[2] = kp, -kp, -kv
            a.forcelimited, a.forcerange = 1, [-limit, limit]
        return s


MENAGERIE = Path(__file__).parent / "menagerie"


def _yam(s):
    for k in list(s.keys):                          # the home pose doesn't count the peg, so it doesn't fit the whole scene
        s.delete(k)
    s.body("link_6").add_site(name="fingertips", pos=[0, 0, 0.1444])              # the pads' far end. The model's own grasp_site closes along Y.
    c = s.camera("wrist_cam")                       # the D405's 58 degrees from top to bottom, for a picture of any width
    c.fovy = math.degrees(2 * math.atan(c.sensor_size[1] / 2 / c.focal_length[1]))
    c.sensor_size, c.focal_length, c.resolution = [0, 0], [0, 0], [1, 1]


# The robot's own top camera, where I2RT's station and ABC's simulator put it: a D405 on the line between the two arms, 166 mm behind their bases, 954 mm
# above them and tilted 60 degrees down. https://github.com/i2rt-robotics/i2rt, i2rt/robot_models/station/yam_station_linear_4310_d405
TOP = dict(behind=0.166, above=0.954, down_deg=60.0, fovy=58.0)


def yam(base=(-0.490, 0.150, 0.250)):
    """The I2RT YAM with its linear_4310 gripper and a D405 wrist camera, from MuJoCo Menagerie. The model comes with this package.
    A second D405 looks down from between the arms, as on I2RT's ABC Box.

    The gains are the model's own, which its authors matched to I2RT's software. The base stands where the design puts the left arm, as in
    experiments/two-yam-arms/experiment.toml."""
    return Robot(name="yam", xml=MENAGERIE / "i2rt_yam" / "yam_linear_4310.xml", root="arm", joints=[f"joint{i}" for i in range(1, 7)], gripper="left_finger", open_close=(0.0475, 0.0),
                 tool="fingertips", home=[0.0] * 6, base=base, fingers=["left_finger", "right_finger"], wrist_camera="wrist_cam",
                 top_camera=dict(pos=[base[0] - TOP["behind"], 0.0, base[2] + TOP["above"]], down_deg=TOP["down_deg"], fovy=TOP["fovy"]), edit=_yam, extra=dict(tip_past_tool=0.0))
