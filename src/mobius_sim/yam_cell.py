"""ABC's bottles task on MÖBIUS's flat top: two YAM arms put water bottles into a bin.

The flat top is set up to look like the scene that ABC's policy trained in (https://abc.bot, github.com/amazon-far/abc):
- two YAMs stand 305 mm from the middle, as in I2RT's station, with their bases level with a white top,
- a D405 looks down from between them, at I2RT's place for it,
- white walls stand on three sides, the light is ABC's, and the bin stands about 400 mm in front of the arms.

A trial starts with a scripted setup. Each bottle lies on belt A under the top. The left arm lifts it through a hatch, the hatch closes, and the arm lays the
bottle down at a free place. Then both arms go to ABC's starting pose, and the policy takes over.

The setup only lays out the scene. It isn't a working reset: these bottles are too long to ride round the belts' corners, so on the real machine the robot,
a second robot or a person would have to bring them back.

`BottlesScene()` has a plain bin and plain bottles. `BottlesScene(assets)` uses ABC's own models, which its policy needs. They aren't in this repository.
experiments/abc-bottles/README.md says how to get them.

ABC's light, starting pose, bin places, colours and contact settings come from its simulator, which is under the Apache 2.0 licence.
"""
import math
from pathlib import Path

import mujoco
import numpy as np

from .env import BELT, FPS, SUBSTEPS
from .robots import yam
from .scripted import GOOD, ScriptedInsert, rot_z

TABLE = 0.294                                        # the tabletop's top face, and the arms' bases
ARM_X, SPACING = -0.650, 0.305                       # the arms' bases: I2RT's station (0.61 m apart), far enough back for a back wall over the turntable's middle
SHIFT = np.array([ARM_X - 0.2525, 0.0, TABLE - 0.75])    # ABC's frame to MÖBIUS's: ABC's arms stand at (0.2525, ±0.31, 0.75)
HATCH = (-0.340, -0.140, 0.100, 0.300)              # the hatch over belt A: x from, x to, y from, y to
CELL = dict(table_x=(-0.600, -0.005), table_y=0.645, back_x=-0.005, back_z=(0.294, 0.896), side_y=0.645, side_x=(-0.864, 0.0), side_z=(0.294, 0.896), foam=0.005,
            wing=((-0.882, -0.600), 0.406), middle=(0.078, 0.015))      # wing: the white panel the arms stand on. middle: the turntable's raised middle, half its side and its height
TOP_Y = 0.370                                        # MÖBIUS's own top reaches this far to each side; bottles stay inside it
WHITE, FLOOR = [0.97, 0.97, 0.97, 1], [0.95, 0.93, 0.96, 1]
INIT_Q = [-0.20656902, 0.47283894, 0.99431604, -0.7043946, -0.30842298, -0.32864118, 0.9987507,          # ABC's starting pose: the left arm
          0.20160982, 0.39005876, 1.1182956, -0.8726253, 0.13332571, 0.42629892, 0.9895317]           # and the right. A gripper at 1 is open
BIN = dict(at=(0.65, 0.0), dx=(-0.08, 0.08), dy=(-0.25, 0.25), yaw=(-0.75, 0.75), scale=(1.0, 1.4), half=0.105, origin_up=0.084, rim=0.0876)   # ABC's WaterBottleRandomizer
PALETTE = [(0.10, 0.10, 0.25, 1), (0.95, 0.42, 0.12, 1), (0.08, 0.50, 0.36, 1), (0.61, 0.20, 0.76, 1), (0.82, 0.13, 0.18, 1), (0.16, 0.17, 0.18, 1), (0.87, 0.89, 0.86, 1)]   # ABC's bin colours
BOTTLE_MASS = 0.05
MOST_BOTTLES = 3
FIXED_BIN = (-0.288, -0.072)                         # where a bin insert over belt A would hold the bin
PLAIN_BIN = (-0.084, 0.118, 0.068, 0.0876)            # the plain bin, in its own frame: bottom, top, radius at the bottom, radius at the top
AJAR = 0.25                                          # the fingers open only this far short of fully open on the way into the hatch: 71 mm for a 66 mm bottle

# the goRAIL frame and the two posts: x, y and z from and to. The camera post carries MÖBIUS's own camera, and the front post carries the D405.
FRAME = {"front_bar": ((-0.888, -0.864), (-0.660, 0.660), (0.896, 0.920)), "back_bar": ((0.0, 0.024), (-0.660, 0.660), (0.896, 0.920)),
         "left_rail": ((-0.864, 0.0), (0.636, 0.660), (0.896, 0.920)), "right_rail": ((-0.864, 0.0), (-0.660, -0.636), (0.896, 0.920)),
         "front_post": ((-0.888, -0.864), (-0.012, 0.012), (0.294, 1.206)), "camera_post": ((-0.012, 0.012), (-0.012, 0.012), (0.294, 1.0))}


def abc(p):
    """A place in ABC's frame, in MÖBIUS's."""
    return (np.asarray(p, float) + SHIFT).tolist()


def about(axis, angle):
    """The rotation by angle about a unit axis."""
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + math.sin(angle) * k + (1 - math.cos(angle)) * k @ k


def level(heading, grip):
    """A bottle lying level at the origin, its long axis (Y) along heading, rolled so that the tool that holds it (grip) points down as far as it can."""
    y, z0 = np.array([math.cos(heading), math.sin(heading), 0]), np.array([0, 0, 1.0])
    out = np.array([grip[2, 0], grip[2, 2]]) / np.hypot(grip[2, 0], grip[2, 2])              # the tool's own Z, seen from the bottle, across its long axis
    side = np.cross(z0, y)
    t = np.eye(4)
    t[:3, :3] = np.column_stack([-out[0] * z0 + out[1] * side, y, -out[1] * z0 - out[0] * side])
    return t


class BottlesScene:
    """The scene, the two arms, the hatch and the scripted pick. It shares the names ScriptedInsert.solve needs with InsertionEnv."""
    prefix = "left/"

    def __init__(self, assets=None, bin_at=None, image_size=(168, 224)):
        """assets: ABC's task_water_bottles folder, or None for plain shapes. bin_at: (x, y) in metres for a fixed bin, or None for ABC's random places."""
        self.assets, self.bin_at = Path(assets) if assets else None, bin_at
        self.variants = ["plain"]
        if assets:
            self.variants = sorted((p.name for p in (self.assets / "bottle").iterdir() if (p / "model.xml").exists()), key=lambda n: int(n.split("_")[1]))
        self.arms = {"left": yam((ARM_X, SPACING, TABLE)), "right": yam((ARM_X, -SPACING, TABLE))}
        self.robot, self.image_size = self.arms["left"], image_size
        self.cameras = {"top": "top", "left": "left/wrist_cam", "right": "right/wrist_cam"}
        self._models, self._renderers = {}, {}

    def _load(self, scale, variants):
        """The model for this bin size and these bottles, built once."""
        key = (round(scale, 2), tuple(variants))
        if key not in self._models:
            if len(self._models) > 8:
                self._models.clear()
            self._models[key] = self._build(*key)
        for r in self._renderers.values():
            r.close()
        self._renderers = {}
        self.m, self.dims = self._models[key]
        self.d = mujoco.MjData(self.m)
        m = self.m
        self.joint_ids = [m.joint(f"left/{j}").id for j in self.robot.joints]
        self.qadr = m.jnt_qposadr[self.joint_ids]
        self.io = []
        for side, arm in self.arms.items():
            ctrl = [i for i in range(m.nu) if m.actuator(i).name.startswith(f"{side}/")]
            fingers = m.jnt_qposadr[[m.joint(f"{side}/{j}").id for j in arm.fingers]]
            self.io.append((arm, m.jnt_qposadr[[m.joint(f"{side}/{j}").id for j in arm.joints]], fingers, ctrl))
        self.hatch = m.geom("hatch").id
        self.bottles = [m.body(f"bottle{i}").id for i in range(len(variants))]
        self.badr = [m.jnt_qposadr[m.body_jntadr[b]] for b in self.bottles]
        self.bin = m.body("bin").id
        self.binadr = m.jnt_qposadr[m.body_jntadr[self.bin]]
        self.tub = self._tub()
        roots = [m.body_rootid[m.body(f"{side}/{arm.root}").id] for side, arm in self.arms.items()]
        self.arm_geoms = np.array([m.body_rootid[b] == roots[0] for b in m.geom_bodyid])
        self.robot_geoms = np.array([m.body_rootid[b] in roots for b in m.geom_bodyid])

    # --- the scene ---------------------------------------------------------------------------------------------------------------

    def _build(self, scale, variants):
        s = mujoco.MjSpec()
        s.option.timestep = 1 / (FPS * SUBSTEPS)
        s.option.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
        s.option.cone, s.option.impratio = mujoco.mjtCone.mjCONE_ELLIPTIC, 10
        s.visual.global_.offwidth, s.visual.global_.offheight = 1280, 960
        s.visual.headlight.ambient, s.visual.headlight.diffuse, s.visual.headlight.specular = [0.40] * 3, [0] * 3, [0] * 3   # ABC's light
        s.visual.rgba.haze = [1, 1, 1, 1]
        s.add_texture(name="sky", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,
                      rgb1=[1, 1, 1], rgb2=[0.98, 0.98, 0.98], width=512, height=3072)
        w, box = s.worldbody, mujoco.mjtGeom.mjGEOM_BOX
        w.add_light(pos=[0, 0, 1.5 + SHIFT[2]], dir=[0, 0, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, diffuse=[0.30] * 3, specular=[0.05] * 3)
        w.add_geom(name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, pos=[0, 0, SHIFT[2]], size=[0, 0, 0.05], rgba=FLOOR)
        # MÖBIUS's board and belt A, under the table
        w.add_geom(name="board", type=box, pos=[-0.1, 0, -0.009], size=[0.61, 0.381, 0.009], rgba=[0.85, 0.85, 0.85, 1])
        b = BELT
        run, rise = b["y_in"] - b["y_out"], b["z_out"] - b["z_in"]
        self.slope = math.atan2(rise, run)
        half, thick = math.hypot(run, rise) / 2 + 0.016, 0.010
        mid = np.array([b["x"], (b["y_in"] + b["y_out"]) / 2, (b["z_in"] + b["z_out"]) / 2]) - thick * np.array([0, math.sin(self.slope), math.cos(self.slope)])
        w.add_geom(name="belt_A", type=box, pos=mid, size=[b["width"] / 2, half, thick], quat=[math.cos(self.slope / 2), -math.sin(self.slope / 2), 0, 0],
                   rgba=[0.16, 0.50, 0.28, 1], friction=[0.6, 0.005, 0.0001])          # the real belt is green
        # the table: ABC's play table, with the belt covers solid and a hatch over belt A
        (x0, x1), y1, t = CELL["table_x"], CELL["table_y"], 0.009                      # white to the side walls; the MÖBIUS top reaches ±406, melamine leaves the rest
        y0 = -y1
        hx0, hx1, hy0, hy1 = HATCH
        for name, (ax, bx, ay, by) in dict(table_near=(x0, hx0, y0, y1), table_far=(hx1, x1, y0, y1), table_left=(hx0, hx1, hy1, y1),
                                           table_right=(hx0, hx1, y0, hy0), hatch=(hx0, hx1, hy0, hy1)).items():
            w.add_geom(name=name, type=box, pos=[(ax + bx) / 2, (ay + by) / 2, TABLE - t], size=[(bx - ax) / 2, (by - ay) / 2, t], rgba=WHITE)
        (wx0, wx1), wy = CELL["wing"]
        w.add_geom(name="table_wing", type=box, pos=[(wx0 + wx1) / 2, 0, TABLE - t - 0.002], size=[(wx1 - wx0) / 2, wy, t], rgba=WHITE)      # 2 mm low, so the pictures show the whole base plates
        mh, mz = CELL["middle"]
        w.add_geom(name="table_middle", type=box, pos=[0, 0, TABLE + mz / 2], size=[mh, mh, mz / 2], rgba=WHITE)
        # the cage's white foam walls: the back wall is MÖBIUS's centre divider
        f, (bz0, bz1) = CELL["foam"], CELL["back_z"]
        w.add_geom(name="back_wall", type=box, pos=[CELL["back_x"] + f / 2, 0, (bz0 + bz1) / 2], size=[f / 2, CELL["side_y"], (bz1 - bz0) / 2], rgba=FLOOR)
        for side in (1, -1):
            (sx0, sx1), (sz0, sz1) = CELL["side_x"], CELL["side_z"]
            w.add_geom(name=f"wall{side:+d}", type=box, pos=[(sx0 + sx1) / 2, side * (CELL["side_y"] + f / 2), (sz0 + sz1) / 2], size=[(sx1 - sx0) / 2, f / 2, (sz1 - sz0) / 2], rgba=FLOOR)
        # ABC's top camera, on the gate's top bar
        bar = w.add_body(name="top_bar", pos=abc([0, 0, 0.75 + 0.915]))
        d405 = bar.add_body(pos=[0.08600512, -0.009, 0.03932053], quat=[0.183012, 0.683013, 0.683013, 0.183012])
        d405.add_body(pos=[0.009, 0, 0], quat=[0, 0, 0, 1]).add_camera(name="top", quat=[0, 1, 0, 0], fovy=58)
        w.add_camera(name="view", pos=[-0.80, -0.50, 0.97], xyaxes=[0.60, -0.80, 0, 0.56, 0.42, 0.71], fovy=66)      # for people, from inside the frame
        # the arms, bolted to the wing's white panel
        for side, arm in self.arms.items():
            x, y, z = arm.base
            s.attach(arm.spec(), prefix=f"{side}/", frame=w.add_frame(pos=[x, y, z]))
        bin_ = w.add_body(name="bin", pos=abc([*BIN["at"], 0.75 + BIN["origin_up"] * scale]))
        bin_.add_freejoint()
        s.add_material(name="bin_mat", rgba=PALETTE[0], specular=0.3, shininess=0.2)
        (self._abc_bin if self.assets else self._plain_bin)(s, bin_, scale)
        dims = []
        for i, name in enumerate(variants):
            bottle = w.add_body(name=f"bottle{i}", pos=[0.6 + 0.25 * i, 0, SHIFT[2] + 0.05])
            bottle.add_freejoint()
            dims.append((self._abc_bottle if self.assets else self._plain_bottle)(bottle, i, name))
        for name, box3 in FRAME.items():
            lo, hi = np.array(box3).T
            w.add_geom(name=f"frame_{name}", type=box, pos=(lo + hi) / 2, size=(hi - lo) / 2, rgba=[0.75, 0.76, 0.78, 1])
        for side, arm in self.arms.items():
            s.add_exclude(name=f"base_{side}", bodyname1="world", bodyname2=f"{side}/{arm.root}")      # the bases stand on the wing
        return s.compile(), dims

    def _abc_bin(self, s, bin_, scale):
        """ABC's bin, at its own size times this trial's scale."""
        gc, k, mesh = self.assets / "garbage_can", [0.48 * scale] * 3, mujoco.mjtGeom.mjGEOM_MESH
        up = bin_.add_body(name="bin_container", quat=[math.sqrt(0.5), math.sqrt(0.5), 0, 0])                         # it lies on its side in the file
        for name, file, mass in (("bin_vis", "garbage_can.obj", 0.15), ("bin_inner", "garbage_can_inner.obj", 0)):
            s.add_mesh(name=name, file=str(gc / file), scale=k)
            up.add_geom(name=name, type=mesh, meshname=name, material="bin_mat", contype=0, conaffinity=0, group=2, density=0, **(dict(mass=mass) if mass else {}))
        for j in range(12):
            s.add_mesh(name=f"bin_col{j}", file=str(gc / f"garbage_can_collision_{j}.obj"), scale=k)
            up.add_geom(name=f"bin_col{j}", type=mesh, meshname=f"bin_col{j}", condim=3, friction=[0.6, 0.01, 0.002], solref=[0.004, 1], solimp=[0.998, 0.998, 0.001, 0.5, 2],
                        group=3, density=0, rgba=[0.1, 0.4, 1, 0])

    def _plain_bin(self, s, bin_, scale):
        """A bin of ABC's size, from a round floor and 16 flat staves."""
        low, high, r0, r1 = (v * scale for v in PLAIN_BIN)
        contact = dict(material="bin_mat", group=2, condim=3, friction=[0.6, 0.01, 0.002], solref=[0.004, 1])
        bin_.add_geom(name="bin_floor", type=mujoco.mjtGeom.mjGEOM_CYLINDER, pos=[0, 0, low + 0.003], size=[r0, 0.003, 0], mass=0.05, **contact)
        lean, tall = math.atan2(r1 - r0, high - low), math.hypot(r1 - r0, high - low) / 2
        for j in range(16):
            a, quat = 2 * math.pi * j / 16, np.zeros(4)
            mujoco.mju_mulQuat(quat, np.array([math.cos(a / 2), 0, 0, math.sin(a / 2)]), np.array([math.cos(lean / 2), 0, math.sin(lean / 2), 0]))
            bin_.add_geom(name=f"bin_stave{j}", type=mujoco.mjtGeom.mjGEOM_BOX, pos=[(r0 + r1) / 2 * math.cos(a), (r0 + r1) / 2 * math.sin(a), (low + high) / 2], quat=quat,
                          size=[0.0015, r1 * math.tan(math.pi / 16), tall], mass=0.1 / 16, **contact)

    @staticmethod
    def _abc_contact(g):
        """ABC's settings for a bottle's surface."""
        g.friction, g.condim, g.solref, g.solimp, g.priority = [3.0, 0.03, 0.003], 6, [0.004, 1], [0.998, 0.998, 0.001, 0.5, 2], 1

    @staticmethod
    def _weigh(body, r, half):
        """50 g, spread through the bottle's box, as in ABC's simulator."""
        side, long = BOTTLE_MASS * (4 * r * r + 4 * half * half) / 12, BOTTLE_MASS * 8 * r * r / 12
        body.explicitinertial, body.mass, body.inertia, body.ipos = True, BOTTLE_MASS, [side, side, long], [0, 0, 0]

    def _abc_bottle(self, bottle, i, name):
        """One of ABC's bottles, its long axis along the body's Y. Returns its radius and half its length."""
        v = mujoco.MjSpec.from_file(str(self.assets / "bottle" / name / "model.xml"))
        v.meshdir = v.texturedir = str(self.assets / "bottle" / name)
        obj = v.body("object")
        for g in list(obj.geoms):
            if g.name == "reg_bbox":
                r, half = float(max(g.size[0], g.size[1])), float(g.size[2])
                v.delete(g)
            elif g.contype == 0 and g.conaffinity == 0:
                g.group, g.density = 2, 0
            else:
                g.group, g.density, g.rgba = 3, 0, [0, 0, 0, 0]
                self._abc_contact(g)
        self._weigh(obj, r, half)
        bottle.add_frame(quat=[math.sqrt(0.5), math.sqrt(0.5), 0, 0]).attach_body(obj, f"bottle{i}/", "")
        return r, half

    def _plain_bottle(self, bottle, i, name):
        """A plain bottle, 52 mm across and 160 mm long."""
        r, half = 0.026, 0.080
        obj = bottle.add_body(name=f"bottle{i}/object", quat=[math.sqrt(0.5), math.sqrt(0.5), 0, 0])
        for part, z, size, rgba in (("body", -0.015, [r, 0.065, 0], [0.55, 0.75, 0.90, 1]), ("neck", 0.065, [0.013, 0.015, 0], [0.15, 0.35, 0.75, 1])):
            self._abc_contact(obj.add_geom(name=f"bottle{i}/{part}", type=mujoco.mjtGeom.mjGEOM_CYLINDER, pos=[0, 0, z], size=size, rgba=rgba, group=2, density=0))
        self._weigh(obj, r, half)
        return r, half

    def set_hatch(self, closed):
        g, m = self.hatch, self.m
        m.geom_contype[g] = m.geom_conaffinity[g] = int(closed)
        m.geom_rgba[g, 3] = float(closed)

    # --- one trial: the setup ----------------------------------------------------------------------------------------------------

    def reset(self, seed):
        """A new trial: the bin where ABC's randomizer would put it, inside MÖBIUS's top, and 2 or 3 bottles still to come off the belt."""
        rng = self.rng = np.random.default_rng(seed)
        while True:
            x, y = BIN["at"][0] + rng.uniform(*BIN["dx"]) + SHIFT[0], BIN["at"][1] + rng.uniform(*BIN["dy"])
            yaw, scale = rng.uniform(*BIN["yaw"]), rng.uniform(*BIN["scale"])
            reach = BIN["half"] * scale
            if self.bin_at is not None:
                x, y = self.bin_at
                break
            mh = CELL["middle"][0]
            clear = math.hypot(max(abs(x) - mh, 0), max(abs(y) - mh, 0)) > reach + 0.01 and x + reach < CELL["back_x"] - 0.01      # of the raised middle and the wall
            if abs(y) + reach <= TOP_Y and clear and not self._over_hatch(x, y, reach + 0.01):
                break
        self.count, self.bin_scale = int(rng.integers(2, MOST_BOTTLES + 1)), scale
        self._load(scale, [self.variants[int(rng.integers(len(self.variants)))] for _ in range(self.count)])
        colour = PALETTE[int(rng.integers(len(PALETTE)))]
        self.m.mat_rgba[self.m.material("bin_mat").id] = colour
        self.d.qpos[self.binadr:self.binadr + 7] = [x, y, TABLE + BIN["origin_up"] * scale + 0.001, math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)]
        self.placed = []
        self.go(INIT_Q, now=True)
        self.set_hatch(True)
        mujoco.mj_forward(self.m, self.d)
        self.tub = self._tub()

    def _tub(self):
        """The tub as ABC's evaluator measures it, in the bin's frame: (bottom, top, radius at the bottom, radius at the top)."""
        if not self.assets:
            return tuple(v * self.bin_scale for v in PLAIN_BIN)
        m, d = self.m, mujoco.MjData(self.m)
        d.qpos[:] = self.d.qpos
        mujoco.mj_kinematics(m, d)
        p, r = d.xpos[self.bin], d.xmat[self.bin].reshape(3, 3)
        pts = []
        for g in range(m.ngeom):
            if m.geom_bodyid[g] == m.body("bin_container").id and m.geom_group[g] == 3 and m.geom_dataid[g] >= 0:
                k = m.geom_dataid[g]
                v = m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k] + m.mesh_vertnum[k]]
                world = d.geom_xpos[g] + v @ d.geom_xmat[g].reshape(3, 3).T
                pts.append((world - p) @ r)
        pts = np.concatenate(pts)
        lo, hi = pts[:, 2].min(), pts[:, 2].max()
        band = 0.25 * (hi - lo)

        def radius(q):
            az = np.arctan2(q[:, 1], q[:, 0])
            rad = np.hypot(q[:, 0], q[:, 1])
            far = [rad[(az >= a) & (az < a + np.pi / 18)].max() for a in np.linspace(-np.pi, np.pi, 37)[:-1] if ((az >= a) & (az < a + np.pi / 18)).any()]
            return float(np.median(far))
        return float(lo), float(hi), radius(pts[pts[:, 2] <= lo + band]), radius(pts[pts[:, 2] >= hi - band])

    @staticmethod
    def _over_hatch(x, y, r):
        hx0, hx1, hy0, hy1 = HATCH
        return hx0 - r < x < hx1 + r and hy0 - r < y < hy1 + r

    def go(self, q14, now=False):
        """Ask both arms for a 14-number ABC action. now=True also puts them there."""
        for k, (arm, qadr, fingers, ctrl) in enumerate(self.io):
            part = np.asarray(q14[7 * k:7 * k + 7], float)
            opened, closed = arm.open_close
            g = closed + part[6] * (opened - closed)
            if now:
                self.d.qpos[qadr], self.d.qpos[fingers] = part[:6], [g, g][:len(fingers)]
            self.d.ctrl[ctrl] = [*part[:6], g]

    def step(self, q14):
        self.go(q14)
        mujoco.mj_step(self.m, self.d, nstep=SUBSTEPS)

    def bottle_on_belt(self, i):
        """Bottle i lying along belt A in the pick area, settled."""
        rng = self.rng
        y = rng.uniform(0.190, 0.210)                                                         # a 167 mm bottle lies inside the hatch near Y 200
        x = BELT["x"] + rng.uniform(-0.012, 0.012)
        z = BELT["z_in"] + (BELT["y_in"] - y) * math.tan(self.slope)
        up = np.array([0, math.sin(self.slope), math.cos(self.slope)])
        tilt = np.array([math.cos(self.slope / 2), -math.sin(self.slope / 2), 0, 0])
        a = 0.0                                                                               # along the belt: turned, a lying bottle rolls off the slope
        quat = np.zeros(4)
        mujoco.mju_mulQuat(quat, tilt, np.array([math.cos(a / 2), 0, 0, math.sin(a / 2)]))
        adr = self.badr[i]
        self.d.qpos[adr:adr + 7] = [*(np.array([x, y, z]) + (self.dims[i][0] + 0.001) * up), *quat]
        self.d.qvel[self.m.jnt_dofadr[self.m.body_jntadr[self.bottles[i]]]:][:6] = 0

    # --- the scripted pick and place ---------------------------------------------------------------------------------------------

    def setup(self, record=None):
        """Bring every bottle of this trial off the belt and onto the table, then both arms to ABC's start. Returns the bottles placed."""
        for i in range(self.count):
            self.set_hatch(False)
            self.bottle_on_belt(i)
            self._hold(0.4, record)
            if not self._carry(i, record):
                return False
        self.set_hatch(True)
        self._move([(np.array(INIT_Q[:6]), 0, 1.5)], record)
        self._hold(0.5, record)
        return True

    def _carry(self, i, record):
        p = ScriptedInsert(self)
        p.scratch = mujoco.MjData(self.m)
        b = self.bottles[i]
        pos, r = self.d.xpos[b].copy(), self.d.xmat[b].reshape(3, 3)
        across = r[:, 0] - r[2, 0] * np.array([0, 0, 1])
        across /= np.linalg.norm(across)
        down = np.array([0, 0, -1.0])
        along = r[:, 1] - r[2, 1] * np.array([0, 0, 1])                                      # the bottle's long axis, level
        along /= np.linalg.norm(along)
        q_now = self.d.qpos[self.qadr].copy()
        best = None
        leans = [(0.0, 0.0)] + [(u, v) for u in (0.0, 0.15, -0.15, 0.3, -0.3) for v in (0.0, 0.15, -0.15, 0.3, -0.3) if u or v]
        for lean, roll in leans:                                                             # straight down first, and leaning only if that doesn't clear
            for x in (across, -across):                                                      # which way the wrist camera faces
                for shift in (0.0, 0.03, -0.03):                                             # and how far along the bottle the fingers close
                    tip = pos + shift * along + [0, 0, -0.010]
                    frame = about(across, lean) @ about(along, roll) @ np.column_stack([x, np.cross(down, x), down])
                    q1, c1 = p.solve(tip, frame, q_now, tries=8 if best is None and not (lean or roll) else 3)
                    if c1 > GOOD:
                        continue
                    way, q = [], q1                                                          # straight up the hatch from the grasp, in small steps
                    for h in np.linspace(0, TABLE + 0.14 - tip[2], 10)[1:]:
                        q, c = p.solve(tip + [0, 0, h], frame, q, tries=3)
                        if c > GOOD:
                            break
                        way.append(q)
                    else:
                        gap = self._room([q1, *way])
                        if gap > 0 and (best is None or gap > best[0]):
                            for first in ([], [p.solve(tip + [0, 0, TABLE + 0.30 - tip[2]], frame, way[-1])[0]]):      # straight there, or from higher up
                                if self._clear([q_now, *first, way[-1]]):
                                    best = gap, frame, q1, way, tip, first
                                    break
            if best is not None:
                break
        if best is None:
            return False
        _, frame, q1, way, tip, first = best
        self.way_in = way
        down_steps = [(w, AJAR, 0.25) for w in way[::-1][1:]]
        self._move([*[(f, AJAR, 1.5) for f in first], (way[-1], AJAR, 2.0), *down_steps, (q1, AJAR, 0.4), (q1, 1, 0.6), *[(w, 1, 0.25) for w in way[:-2]]], record)
        lift = way[-3]
        if self.d.xpos[b][2] < TABLE + 0.04:                                                 # it slipped
            return False
        self.set_hatch(True)
        grip = np.linalg.inv(p.tool(self.d.qpos[self.qadr].copy())) @ self._pose(b)            # how the fingers really hold the bottle
        here = self.d.qpos[self.qadr].copy()
        home = np.array(INIT_Q[:6])
        for attempt in range(1500):                                                          # a free spot that the arm reaches without touching anything
            sx = self.rng.uniform(CELL["table_x"][0] + 0.04, CELL["back_x"] - 0.04)
            sy = self.rng.uniform(-TOP_Y + 0.03, TOP_Y - 0.03)
            heading = self.rng.uniform(-math.pi, math.pi)
            if not self._free(sx, sy, heading, i):
                continue

            def hand(x, y, z):                                                               # the fingertips' place when the bottle lies level at x, y, z
                t = level(heading, grip) @ np.linalg.inv(grip)
                return t[:3, 3] + [x, y, z], t[:3, :3]
            over, c1 = p.solve(*hand(sx, sy, TABLE + 0.11), lift, tries=3)
            if c1 > GOOD:
                continue
            low, c2 = p.solve(*hand(sx, sy, TABLE + self.dims[i][0] + 0.006), over, tries=2)
            up, c3 = p.solve(*hand(sx, sy, TABLE + 0.16), low, tries=2)
            if max(c2, c3) > GOOD or not self._clear([over, low], i, grip, p) or not self._clear([up, home]):
                continue
            high, c4 = p.solve(*hand((sx + pos[0]) / 2, (sy + pos[1]) / 2, TABLE + 0.37), over, tries=1)
            for between in ([], [high] if c4 < GOOD else [], [home]):                        # straight there, over the bin, or round by the folded pose
                if self._clear([here, *between, over], i, grip, p):
                    break
            else:
                continue
            break
        else:
            return False
        self._move([*[(q, 1, 1.8) for q in between], (over, 1, 1.8), (low, 1, 1.0), (low, 0, 0.6), (up, 0, 1.0), (home, 0, 1.5)], record)
        self.placed.append(i)
        return True

    def _pose(self, body):
        t = np.eye(4)
        t[:3, :3], t[:3, 3] = self.d.xmat[body].reshape(3, 3), self.d.xpos[body]
        return t

    def _clear(self, path, i=None, grip=None, p=None):
        """Whether the scripted arm stays off everything on this path of joints, and so does bottle i if the fingers hold it (grip: the bottle in the tool)."""
        m, d = self.m, mujoco.MjData(self.m)
        mine = self.arm_geoms.copy()
        flat = np.array([m.geom(g).name.startswith("table_") or m.geom(g).name == "hatch" for g in range(m.ngeom)])
        if i is not None:
            mine |= m.geom_bodyid == m.body(f"bottle{i}/object").id
        margin = m.geom_margin.copy()
        m.geom_margin[~mine & ~flat] = 0.008                                                 # room for the arm's sag
        try:
            for a, b in zip(path, path[1:]):
                for t in np.linspace(0, 1, 16):
                    q = a + (b - a) * t
                    d.qpos[:] = self.d.qpos
                    d.qpos[self.qadr] = q
                    if i is not None:
                        place, quat = p.tool(q) @ grip, np.zeros(4)
                        mujoco.mju_mat2Quat(quat, place[:3, :3].ravel())
                        d.qpos[self.badr[i]:self.badr[i] + 7] = [*place[:3, 3], *quat]
                    mujoco.mj_fwdPosition(m, d)
                    if any(mine[c.geom[0]] != mine[c.geom[1]] for c in d.contact[:d.ncon]):
                        return False
        finally:
            m.geom_margin[:] = margin
        return True

    def _room(self, path):
        """The least distance, in m, between the scripted arm and the table or the board along this path of joints. 0 if they touch."""
        m, d = self.m, mujoco.MjData(self.m)
        fixed = np.array([m.geom(g).name.startswith(("table_", "board", "belt_", "frame_", "back_wall", "wall")) for g in range(m.ngeom)])
        margin = m.geom_margin.copy()
        m.geom_margin[fixed] = 0.02
        least = 0.02
        try:
            for a, b in zip(path, path[1:]):
                for t in np.linspace(0, 1, 4):
                    d.qpos[:] = self.d.qpos
                    d.qpos[self.qadr] = a + (b - a) * t
                    mujoco.mj_fwdPosition(m, d)
                    for c in d.contact[:d.ncon]:
                        g1, g2 = c.geom
                        if (self.arm_geoms[g1] and fixed[g2]) or (self.arm_geoms[g2] and fixed[g1]):
                            least = min(least, max(c.dist, 0.0))
        finally:
            m.geom_margin[:] = margin
        return least

    def _free(self, x, y, heading, i):
        """Whether bottle i can lie here, its long axis along heading, with room for the open fingers on both sides."""
        r, half = self.dims[i]
        line = np.array([x, y]) + np.linspace(-half, half, 9)[:, None] * [math.cos(heading), math.sin(heading)]
        if np.abs(line[:, 1]).max() > TOP_Y or line[:, 0].min() < CELL["table_x"][0] + r or line[:, 0].max() > CELL["back_x"] - r - 0.02:
            return False

        def off(box):                                                                        # the bottle's line from a box: x from, x to, y from, y to
            return np.hypot(np.maximum(np.maximum(box[0] - line[:, 0], line[:, 0] - box[1]), 0), np.maximum(np.maximum(box[2] - line[:, 1], line[:, 1] - box[3]), 0)).min()
        mh = CELL["middle"][0]
        if off((-mh, mh, -mh, mh)) < r + 0.01 or (i < self.count - 1 and off(HATCH) < r + 0.005):      # off the raised middle, and off the hatch if it opens again
            return False
        if np.linalg.norm(line - self.d.qpos[self.binadr:self.binadr + 2], axis=1).min() < BIN["rim"] * self.bin_scale + r + 0.03:
            return False
        for j in self.placed:
            c, u = self.d.xpos[self.bottles[j]][:2], self.d.xmat[self.bottles[j]].reshape(3, 3)[:2, 1]
            other = c + np.linspace(-self.dims[j][1], self.dims[j][1], 9)[:, None] * u
            if np.linalg.norm(line[:, None] - other[None], axis=2).min() < r + self.dims[j][0] + 0.05:
                return False
        return True

    def _move(self, plan, record):
        """The left arm through (joints, gripper 0 open 1 closed, seconds), with the right arm at ABC's start. Like ScriptedInsert.act."""
        right = INIT_Q[7:]
        start = (self.d.ctrl[self.io[0][3][:6]].copy(), 1.0 - self._grip_now())
        asked, sag = start[0], np.zeros(6)
        for q, grip, seconds in plan:
            n = max(1, int(round(seconds * FPS)))
            for k in range(1, n + 1):
                s = k / n
                ease = s * s * (3 - 2 * s)
                a = start[0] + (q - start[0]) * ease
                g = start[1] + (grip - start[1]) * min(1.0, 2 * s)
                sag = np.clip(sag + 0.15 * (asked - self.d.qpos[self.qadr]), -0.04, 0.04)
                asked = a
                self.step([*(a + sag), 1.0 - g, *right])
                if record is not None:
                    record(self)
            start = (q, grip)

    def _grip_now(self):
        arm, _, fingers, _ = self.io[0]
        opened, closed = arm.open_close
        return (self.d.qpos[fingers[0]] - closed) / (opened - closed)

    def _hold(self, seconds, record):
        q = self.d.ctrl.copy()
        for _ in range(int(seconds * FPS)):
            mujoco.mj_step(self.m, self.d, nstep=SUBSTEPS)
            if record is not None:
                record(self)
        self.d.ctrl[:] = q

    # --- what ABC sees, and the score --------------------------------------------------------------------------------------------

    def state(self):
        out = []
        for arm, qadr, fingers, _ in self.io:
            opened, closed = arm.open_close
            out += [*self.d.qpos[qadr], (self.d.qpos[fingers[0]] - closed) / (opened - closed)]
        return np.array(out, np.float32)

    def picture(self, camera, size=None):
        size = size or self.image_size
        if size not in self._renderers:
            self._renderers[size] = mujoco.Renderer(self.m, *size)
        r = self._renderers[size]
        r.update_scene(self.d, camera)
        return r.render().copy()

    def observation(self, prompt):
        pics = {k: np.ascontiguousarray(self.picture(c).transpose(2, 0, 1)) for k, c in self.cameras.items()}
        return dict(state=self.state(), images=pics, prompt=prompt, masks={k: True for k in pics}, camera_timestamps={k: np.float64(self.d.time) for k in pics})

    def reach(self):
        """(the arms' highest point, {frame part: the arms' nearest distance to it}), in m, for the poses now."""
        m, d, ft = self.m, self.d, np.zeros(6)
        arm = [g for g in np.flatnonzero(self.robot_geoms) if m.geom_contype[g] or m.geom_conaffinity[g]]
        top = max(float(d.geom_xpos[g][2] + np.abs(d.geom_xmat[g].reshape(3, 3)[2]) @ m.geom_aabb[g][3:] + d.geom_xmat[g].reshape(3, 3)[2] @ m.geom_aabb[g][:3]) for g in arm)
        near = {}
        for name in FRAME:
            f = m.geom(f"frame_{name}").id
            near[name] = min(mujoco.mj_geomDistance(m, d, int(g), f, 2.0, ft) for g in arm)
        return top, near

    def in_bin(self):
        """How many of this trial's bottles have their middle inside the tub's tapered hull, as ABC's PutBottlesInBinEvaluator asks."""
        lo, hi, r0, r1 = self.tub
        p, r = self.d.xpos[self.bin], self.d.xmat[self.bin].reshape(3, 3)
        n = 0
        for b in self.bottles[:self.count]:
            x, y, z = (self.d.xpos[b] - p) @ r
            n += bool(lo <= z <= hi and math.hypot(x, y) <= r0 + (r1 - r0) * (z - lo) / (hi - lo))
        return int(n)
