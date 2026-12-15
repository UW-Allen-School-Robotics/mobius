"""One trial of a MÖBIUS insertion task, as a Gymnasium environment.

The frame is MÖBIUS's own: the origin is the middle of the belts' square on the board's top face, the robot is at -X and up is +Z.
The sizes come from the CAD. The belt is a still stand-in for belt A, and the peg starts standing on it.
"""
import math

import gymnasium as gym
import mujoco
import numpy as np
from asset_manager import AssetManager

from mobius_assets import CATALOG_DIR

from .robots import Robot, yam
from .scoring import SETTLE_S, Judge, takes

UNDERSIDE = 0.284                                   # the plate's underside above the board
BELT = dict(x=-0.254, y_in=0.2835, y_out=-0.1615, z_in=0.090, z_out=0.150, width=0.102)       # belt A: its rollers and its top
START = dict(x=0.015, y=(0.090, 0.190))             # the peg starts this far either side of the belt's middle line, and between these two places along it
# The camera post's front lens, an Arducam B0495. Its 3.6 mm lens over 3.0 um pixels gives 1200 px, so the 1200 px tall picture spans
# 2 * atan(600 / 1200) = 53.1 degrees. The datasheet says 66, which doesn't match its own lens and sensor.
OVERHEAD = dict(pos=[-0.045, 0, 1.0], fovy=53.1)
LIFTED = 0.030                                      # a held part this far above its start counts as picked
FPS, SUBSTEPS = 30, 20                              # 1.67 ms of physics at a time: the models need 2 ms or less


class InsertionEnv(gym.Env):
    """Put one peg through its own hole, or steer one maze part past the pin in a hole.

    Action: the target angle of each joint in radians, then the gripper from 0 (open) to 1 (closed).
    Observation: `agent_pos` has the same numbers, measured. `pixels` has one picture for each camera that the trial allows.
    may_use works as in docs/api.md. The robot always gets its own cameras, `wrist` and `top`. MÖBIUS's `overhead` camera needs "camera".
    """
    metadata = {"render_modes": ["rgb_array"], "render_fps": FPS}
    prefix = "robot/"                               # the names of the arm that the scripted arm drives

    def _robots(self):
        """Every arm in the scene, as (prefix, Robot)."""
        return [(self.prefix, self.robot)]

    def __init__(self, robot: Robot, plate="fmb-quadrant", object=None, time_limit_s=60.0, may_use=("task",), image_size=(480, 640), cameras=True, render_mode=None):
        self.robot, self.plate, self.render_mode = robot, plate, render_mode
        self.assets = AssetManager(CATALOG_DIR)
        self.holes = self.assets.get(plate)["mobius"]["holes"]
        self.objects = list(dict.fromkeys(o for h in self.holes for o in ([h["accepts"]] if isinstance(h["accepts"], str) else h["accepts"])))
        if object is not None and object not in self.objects:
            raise ValueError(f"{plate} has no hole for {object!r}. It accepts {', '.join(self.objects)}.")
        self.fixed_object, self.object = object, None
        self.time_limit_s, self._max_episode_steps = time_limit_s, int(round(time_limit_s * FPS))
        self.image_size = image_size
        self.cameras = {}
        if cameras:
            if robot.wrist_camera:
                self.cameras["wrist"] = f"{self.prefix}{robot.wrist_camera}"
            if robot.top_camera:
                self.cameras["top"] = "top"
            if "camera" in may_use:
                self.cameras["overhead"] = "overhead"
        self._models, self._renderers = {}, {}
        self.task = self.assets.get(plate)["mobius"]["tasks"][0]
        self._use(object or self.objects[0])
        lo, hi = (self.m.jnt_range[self.joint_ids, i] for i in (0, 1))
        self.action_space = gym.spaces.Box(np.r_[lo, 0].astype(np.float32), np.r_[hi, 1].astype(np.float32), dtype=np.float32)
        spaces = dict(agent_pos=gym.spaces.Box(-np.inf, np.inf, (len(lo) + 1,), np.float32))
        if self.cameras:
            spaces["pixels"] = gym.spaces.Dict({c: gym.spaces.Box(0, 255, (*image_size, 3), np.uint8) for c in self.cameras})
        self.observation_space = gym.spaces.Dict(spaces)

    # --- the scene ---------------------------------------------------------------------------------------------------------------

    def _use(self, name):
        """Switch to the model that holds this object."""
        if name not in self._models:
            self._models[name] = self._build(name)
        self.object, self.m = name, self._models[name]
        self.d = mujoco.MjData(self.m)
        m, r = self.m, self.robot
        self.joint_ids = [m.joint(f"{self.prefix}{j}").id for j in r.joints]
        self.qadr = m.jnt_qposadr[self.joint_ids]
        self.gadr = m.jnt_qposadr[m.joint(f"{self.prefix}{r.gripper}").id]
        self.part = m.body(f"part/{name}").id
        self.padr = m.jnt_qposadr[m.body_jntadr[self.part]]
        roots = {pre: m.body_rootid[m.body(f"{pre}{rb.root}").id] for pre, rb in self._robots()}
        self.arm_geoms = np.array([m.body_rootid[b] == roots[self.prefix] for b in m.geom_bodyid])       # the scripted arm's own
        self.robot_geoms = np.array([m.body_rootid[b] in roots.values() for b in m.geom_bodyid])          # every arm's

    def _build(self, name):
        s = mujoco.MjSpec()
        s.option.timestep = 1 / (FPS * SUBSTEPS)
        s.option.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
        s.option.cone, s.option.impratio = mujoco.mjtCone.mjCONE_ELLIPTIC, 10
        s.visual.global_.offwidth, s.visual.global_.offheight = 1280, 960
        s.visual.headlight.ambient, s.visual.headlight.diffuse, s.visual.headlight.specular = [0.25] * 3, [0.15] * 3, [0] * 3
        w, box = s.worldbody, mujoco.mjtGeom.mjGEOM_BOX
        w.add_light(pos=[-0.6, 0.5, 1.8], dir=[0.3, -0.25, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, diffuse=[0.5] * 3, specular=[0.1] * 3)
        w.add_light(pos=[0.5, -0.8, 1.8], dir=[-0.3, 0.4, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, diffuse=[0.2] * 3, specular=[0] * 3, castshadow=False)
        w.add_geom(name="board", type=box, pos=[-0.1, 0, -0.009], size=[0.61, 0.381, 0.009], rgba=[0.80, 0.69, 0.53, 1])
        w.add_geom(name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, pos=[0, 0, -0.018], size=[3, 3, 0.1], rgba=[0.55, 0.57, 0.60, 1])
        b = BELT
        run, rise = b["y_in"] - b["y_out"], b["z_out"] - b["z_in"]
        self.slope = math.atan2(rise, run)                                                   # the belt climbs toward -Y, so it turns about X by the negative of this
        half, thick = math.hypot(run, rise) / 2 + 0.016, 0.010
        mid = np.array([b["x"], (b["y_in"] + b["y_out"]) / 2, (b["z_in"] + b["z_out"]) / 2]) - thick * np.array([0, math.sin(self.slope), math.cos(self.slope)])
        w.add_geom(name="belt_A", type=box, pos=mid, size=[b["width"] / 2, half, thick], quat=[math.cos(self.slope / 2), -math.sin(self.slope / 2), 0, 0], rgba=[0.20, 0.21, 0.23, 1], friction=[0.6, 0.005, 0.0001])
        w.add_camera(name="overhead", pos=OVERHEAD["pos"], quat=[math.sqrt(0.5), 0, 0, -math.sqrt(0.5)], fovy=OVERHEAD["fovy"])
        if self.robot.top_camera:
            c = self.robot.top_camera
            a = math.radians(c["down_deg"])
            w.add_camera(name="top", pos=c["pos"], xyaxes=[0, -1, 0, math.sin(a), 0, math.cos(a)], fovy=c["fovy"])
        w.add_camera(name="view", pos=[-0.75, 0.85, 0.75], xyaxes=[-0.83, -0.56, 0, 0.25, -0.37, 0.89], fovy=42)
        w.add_frame(pos=[0, 0, UNDERSIDE]).attach_body(mujoco.MjSpec.from_file(self.assets.get_path(self.plate, "mujoco")).body(self.plate), "plate/", "")
        risers = []
        for i, (pre, robot) in enumerate(self._robots()):
            x, y, z = robot.base
            if z > 0:
                risers.append(f"riser{i or ''}")
                w.add_geom(name=risers[-1], type=box, pos=[x, y, z / 2], size=[0.05, 0.05, z / 2], rgba=[0.62, 0.64, 0.67, 1])
            s.attach(robot.spec(), prefix=pre, frame=w.add_frame(pos=[x, y, z]))
        w.add_frame().attach_body(mujoco.MjSpec.from_file(self.assets.get_path(name, "mujoco")).body(name), "part/", "")
        m = s.compile()
        for r in risers:                                                                     # each base stands on its riser
            g = m.geom(r).id
            m.geom_contype[g] = m.geom_conaffinity[g] = 0
        return m

    # --- one trial ---------------------------------------------------------------------------------------------------------------

    def reset(self, *, seed=None, options=None):
        """The same seed gives the same object, hole and starting place. options may hold `object`, and `hole` if more than one takes it."""
        super().reset(seed=seed)
        pick = self.np_random.integers(len(self.objects))
        place = self.np_random.uniform([-START["x"], START["y"][0], -math.pi], [START["x"], START["y"][1], math.pi])
        self._use((options or {}).get("object") or self.fixed_object or self.objects[pick])
        meta = self.assets.get(self.object)
        size = meta["dimensions"]
        fit = [h for h in self.holes if takes(h, self.object) and (options or {}).get("hole") in (None, h["name"])]
        if not fit:
            raise ValueError(f"{self.plate} has no hole named {options['hole']!r} for {self.object}.")
        target = self.hole = fit[self.np_random.integers(len(fit))] if len(fit) > 1 else fit[0]
        self.judge = Judge([h | {"top": list(h["top"])} for h in self.holes], UNDERSIDE, self.object, (size[2], math.hypot(size[0], size[1]) / 2), target["name"])
        noun = self.object.replace("-", " ")
        self.task_description = f"Steer the maze part through the {target['name']} hole." if "pin" in target else f"Put the {noun} through its hole."
        self.trial = dict(task=self.task, quadrant=self.plate, object=self.object, hole=self.judge.target.removeprefix("hole_"), time_limit_s=self.time_limit_s, instruction=self.task_description)
        self.target = np.array(target["top"]) + [0, 0, UNDERSIDE]
        x, y, yaw = BELT["x"] + place[0], *place[1:]
        up = np.array([0, math.sin(self.slope), math.cos(self.slope)])
        z = BELT["z_in"] + (BELT["y_in"] - y) * math.tan(self.slope)
        tilt, turn, quat = np.array([math.cos(self.slope / 2), -math.sin(self.slope / 2), 0, 0]), np.array([math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)]), np.zeros(4)
        mujoco.mju_mulQuat(quat, tilt, turn)
        self.d.qpos[self.padr:self.padr + 7] = [*(np.array([x, y, z]) + (size[2] / 2 + 0.0005) * up), *quat]
        self._go_home()
        mujoco.mj_step(self.m, self.d, nstep=int(0.3 / self.m.opt.timestep))                 # the peg settles before the clock starts
        self.began, self.steps, self.rest = self.d.time, 0, self.d.xpos[self.part][2]
        self.judge.events.append(dict(time=0.0, kind="trial_started", data={k: self.trial[k] for k in ("task", "quadrant", "object")}))
        return self._observe(), self._info()

    def step(self, action):
        if self.judge.outcome:
            raise RuntimeError("The trial is over. Call reset() first.")
        self._command(np.clip(np.asarray(action, float), self.action_space.low, self.action_space.high))
        for _ in range(SUBSTEPS):
            mujoco.mj_step(self.m, self.d)
            if self.judge.see(self.time, *self._part()):
                break
        self.steps += 1
        if not self.judge.picked and self.d.xpos[self.part][2] > self.rest + LIFTED and self.held():
            self.judge.picked = True
        over = self.judge.outcome is not None
        late = not over and self.steps >= self._max_episode_steps
        if late and self.close_trial("timeout") not in ("timeout", "stuck"):
            over, late = True, False                                                         # the part fell through while the trial closed
        return self._observe(), float(self.judge.outcome == "success"), over, late, self._info()

    def _go_home(self):
        """Every arm at home with its fingers open, and asked to stay there."""
        for pre, robot in self._robots():
            m = self.m
            self.d.qpos[m.jnt_qposadr[[m.joint(f"{pre}{j}").id for j in robot.joints]]] = robot.home
            for j in robot.fingers or [robot.gripper]:
                self.d.qpos[m.jnt_qposadr[m.joint(f"{pre}{j}").id]] = robot.open_close[0]
        self.d.ctrl[:] = np.concatenate([[*robot.home, robot.open_close[0]] for _, robot in self._robots()])

    def _command(self, a):
        """Turn one action into the actuators' targets."""
        opened, closed = self.robot.open_close
        self.d.ctrl[:] = [*a[:-1], opened + a[-1] * (closed - opened)]

    def close_trial(self, why):
        """Ends the trial without another action: `done`, `gave_up` or `timeout`. The arm holds still while a falling part may still score."""
        self.judge.closed = self.time
        for _ in range(0 if why == "gave_up" else int(SETTLE_S / self.m.opt.timestep)):
            mujoco.mj_step(self.m, self.d)
            if self.judge.see(self.time, *self._part()):
                break
        return self.judge.close(self.time, *self._part(), self.held(), why)

    @property
    def time(self):
        return self.d.time - self.began

    def held(self):
        """Whether the robot touches the part."""
        for c in self.d.contact[:self.d.ncon]:
            g = c.geom
            if any(self.m.geom_bodyid[g[i]] == self.part and self.robot_geoms[g[1 - i]] for i in (0, 1)):
                return True
        return False

    def _part(self):
        return self.d.xpos[self.part], self.d.xmat[self.part].reshape(3, 3)[:, 2]

    def _observe(self):
        out = dict(agent_pos=self._state())
        if self.cameras:
            out["pixels"] = {k: self.picture(c) for k, c in self.cameras.items()}
        return out

    def _state(self):
        opened, closed = self.robot.open_close
        return np.r_[self.d.qpos[self.qadr], (self.d.qpos[self.gadr] - opened) / (closed - opened)].astype(np.float32)

    def _info(self):
        out = dict(is_success=self.judge.outcome == "success", signal="ready", trial=dict(self.trial))
        if self.judge.outcome:
            out["outcome"] = self.judge.outcome
        return out

    def picture(self, camera, size=None):
        key = (self.object, size or self.image_size)
        if key not in self._renderers:
            self._renderers[key] = mujoco.Renderer(self.m, *key[1])
        r = self._renderers[key]
        r.update_scene(self.d, camera)
        return r.render().copy()

    def render(self):
        return self.picture("view", (720, 960))

    def close(self):
        for r in self._renderers.values():
            r.close()
        self._renderers = {}


# --- two arms, in ABC's layout ------------------------------------------------------------------------------------------------------

SPACING = 0.150                                     # each arm's base this far to the side of the middle, as in experiments/two-yam-arms
ABC_SPACING = 0.310                                 # ABC's own: https://github.com/amazon-far/abc, abc_sim/models/yam_bimanual_empty.xml


class TwoArmEnv(InsertionEnv):
    """The same trial with two YAM arms, in the 14-number layout of ABC's simulator and policies (https://abc.bot).

    Action and `agent_pos`: [left joint 1..6, left gripper, right joint 1..6, right gripper]. The joints are in radians, and each gripper goes
    from 0 (closed) to 1 (open), as in ABC. That is the other way round from the one-arm environment.
    `pixels` has `top`, `left` and `right`, which are ABC's names for the top camera and the two wrist cameras. MÖBIUS's `overhead` camera
    needs "camera" in may_use. Either arm may do the task. The left arm stands on belt A's side.
    """
    prefix = "left/"

    def __init__(self, plate="fmb-quadrant", spacing=SPACING, arms=None, **kwargs):
        self.arms = arms or {"left": yam((-0.490, spacing, 0.250)), "right": yam((-0.490, -spacing, 0.250))}
        cameras = kwargs.pop("cameras", True)
        super().__init__(self.arms["left"], plate=plate, cameras=cameras, **kwargs)
        if cameras:
            overhead = "overhead" in self.cameras
            self.cameras = {"top": "top"} | {side: f"{side}/{arm.wrist_camera}" for side, arm in self.arms.items() if arm.wrist_camera}
            if overhead:
                self.cameras["overhead"] = "overhead"
        m = self.m
        lo, hi = [], []
        for side, arm in self.arms.items():
            r = m.jnt_range[[m.joint(f"{side}/{j}").id for j in arm.joints]]
            lo += [*r[:, 0], 0.0]
            hi += [*r[:, 1], 1.0]
        self.action_space = gym.spaces.Box(np.array(lo, np.float32), np.array(hi, np.float32), dtype=np.float32)
        spaces = dict(agent_pos=gym.spaces.Box(-np.inf, np.inf, (len(lo),), np.float32))
        if self.cameras:
            spaces["pixels"] = gym.spaces.Dict({c: gym.spaces.Box(0, 255, (*self.image_size, 3), np.uint8) for c in self.cameras})
        self.observation_space = gym.spaces.Dict(spaces)

    def _robots(self):
        return [(f"{side}/", arm) for side, arm in self.arms.items()]

    def _use(self, name):
        super()._use(name)
        m, self._io = self.m, []
        for side, arm in self.arms.items():
            mine = [i for i in range(m.nu) if m.actuator(i).name.startswith(f"{side}/")]
            self._io.append((arm, m.jnt_qposadr[[m.joint(f"{side}/{j}").id for j in arm.joints]], m.jnt_qposadr[m.joint(f"{side}/{arm.gripper}").id], mine))

    def _command(self, a):
        for k, (arm, _, _, ctrl) in enumerate(self._io):
            opened, closed = arm.open_close
            part = a[7 * k:7 * k + 7]
            self.d.ctrl[ctrl] = [*part[:6], closed + part[6] * (opened - closed)]

    def _state(self):
        out = []
        for arm, qadr, gadr, _ in self._io:
            opened, closed = arm.open_close
            out += [*self.d.qpos[qadr], (self.d.qpos[gadr] - closed) / (opened - closed)]
        return np.array(out, np.float32)

    def both(self, left, right=None):
        """A 14-number action from the one-arm action of the left arm (gripper 0 open, 1 closed), with the right arm at home or at `right`."""
        r = np.r_[self.arms["right"].home, 1.0] if right is None else np.r_[right[:6], 1.0 - right[6]]
        return np.r_[left[:6], 1.0 - left[6], r].astype(np.float32)


class AbcObservation(gym.ObservationWrapper):
    """Observations as ABC's simulator gives them: `state` (14,), `images` per camera (3, H, W), `prompt`, `masks` and `camera_timestamps`."""

    def __init__(self, env):
        super().__init__(env)
        names = [c for c in env.unwrapped.cameras if c != "overhead"]
        h, w = env.unwrapped.image_size
        self.observation_space = gym.spaces.Dict(dict(
            state=gym.spaces.Box(-np.inf, np.inf, (14,), np.float32),
            images=gym.spaces.Dict({c: gym.spaces.Box(0, 255, (3, h, w), np.uint8) for c in names}),
            prompt=gym.spaces.Text(256),
            masks=gym.spaces.Dict({c: gym.spaces.Discrete(2) for c in names}),
            camera_timestamps=gym.spaces.Dict({c: gym.spaces.Box(0, np.inf, (), np.float64) for c in names})))

    def observation(self, obs):
        e = self.env.unwrapped
        pics = {c: np.ascontiguousarray(p.transpose(2, 0, 1)) for c, p in obs.get("pixels", {}).items() if c != "overhead"}
        return dict(state=obs["agent_pos"], images=pics, prompt=e.task_description, masks={c: True for c in pics},
                    camera_timestamps={c: np.float64(e.time) for c in pics})
