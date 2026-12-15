"""A scripted policy that puts a peg through its hole. It proves that the environment works, and it can record demonstrations.

It reads the peg's true place from the simulation, which a real policy can't. Don't compare its score with a policy's.
"""
import itertools
import math

import mujoco
import numpy as np

from .env import FPS

GRIP = 0.022                                        # how far down the peg the fingertips reach
ABOVE = 0.070                                       # how far above a place the tool waits
ROOM = 0.005                                        # the arm stays this far from the plate while it picks the peg
OVER_BLOCK = 0.003                                  # the fingertips stop this far above the plate
FOLDS = {"round-peg": 72, "hexagon-peg": 6, "rectangle-peg": 2}            # how many turns of the peg look the same


CLEAR = 0.020                                       # the peg rises until its bottom is this far above the plate, and only then moves across
AWAY = [(0, 0), (-0.03, 0), (0, 0.03), (-0.03, 0.03), (0, 0.06), (-0.06, 0), (-0.03, 0.06), (0, 0.10), (-0.03, 0.10), (0, 0.14)]       # the peg slides this far over the belt, clear of the plate, before it rises
CATCH_UP, MOST_SAG = 0.15, 0.04                     # the arm gives way under a load, so each step asks for this share of the error on top, up to 0.04 rad
READY = np.array([0.0, 2.0, 1.2, -0.4, 0.0, 0.0])   # a bent arm over the belt, where the search for a grasp starts
GOOD = 2.0                                          # the largest cost of a solution that counts as reached: about 0.5 mm and 0.5°


def pose(p, r):
    t = np.eye(4)
    t[:3, :3], t[:3, 3] = r, p
    return t


def inverse(t):
    return pose(-t[:3, :3].T @ t[:3, 3], t[:3, :3].T)


def rot_z(a):
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


class ScriptedInsert:
    grip = GRIP

    def __init__(self, env):
        self.env = env

    # --- inverse kinematics ------------------------------------------------------------------------------------------------------

    def solve(self, tip, frame, q0, tries=8):
        """The joints that put the fingertips at tip with the tool's axes along frame, by damped least squares. Returns (joints, error)."""
        e, m, d = self.env, self.env.m, self.scratch
        site, dof = m.site(f"{e.prefix}{e.robot.tool}").id, m.jnt_dofadr[e.joint_ids]
        lo, hi = m.jnt_range[e.joint_ids].T
        past, best = e.robot.extra["tip_past_tool"], (None, 1e9)
        jp, jr, rng = np.zeros((3, m.nv)), np.zeros((3, m.nv)), np.random.default_rng(0)
        for attempt in range(tries):
            q = np.array(q0 if attempt == 0 else np.clip(q0 + rng.normal(0, 0.5, len(q0)), lo, hi), float)
            if attempt == 0:
                q = np.clip(q, lo + 0.05, hi - 0.05)
            for _ in range(150):
                d.qpos[:] = e.d.qpos
                d.qpos[e.qadr] = q
                mujoco.mj_kinematics(m, d)
                mujoco.mj_comPos(m, d)
                r = d.site_xmat[site].reshape(3, 3)
                p = d.site_xpos[site] + past * r[:, 2]
                turn = 0.5 * sum(np.cross(r[:, i], frame[:, i]) for i in range(3))
                err = np.r_[tip - p, 0.2 * turn]
                if np.linalg.norm(tip - p) < 2e-4 and np.linalg.norm(turn) < 2e-3:
                    break
                mujoco.mj_jac(m, d, jp, jr, p, m.site_bodyid[site])
                j = np.vstack([jp[:, dof], 0.2 * jr[:, dof]])
                step = j.T @ np.linalg.solve(j @ j.T + 1e-5 * np.eye(6), err)
                q = np.clip(q + step * min(1, 0.3 / (np.abs(step).max() + 1e-9)), lo, hi)
            flipped = np.trace(r.T @ frame) < 2.9
            cost = np.linalg.norm(tip - p) * 1000 + 100 * np.linalg.norm(turn) + 100 * flipped
            if cost < best[1]:
                best = q.copy(), cost
            if best[1] < 0.6:
                break
        return best

    # --- the plan ----------------------------------------------------------------------------------------------------------------

    def reset(self, task=None, object=None):
        """Plan the pick. The insertion is planned after the lift, from how the fingers really hold the peg."""
        e = self.env
        self.scratch = mujoco.MjData(e.m)
        pos, r = self.part()
        self.half, down = e.judge.size[0] / 2, -r[:, 2]
        tip = pos + (self.half - self.grip) * r[:, 2]
        best, turns = None, self.faces()
        now = e.d.qpos[e.qadr].copy()
        rise = e.target[2] + CLEAR - (pos[2] - self.half)
        for a in turns:                                                                      # which of the peg's faces the fingers close on
            for side in (1, -1):                                                             # and which finger goes on which face
                x = side * (r @ rot_z(a)[:, 0])
                q1, c1 = self.solve(tip, np.column_stack([x, np.cross(down, x), down]), READY)
                if c1 > GOOD:
                    continue
                tool = self.tool(q1)
                held = inverse(tool) @ pose(pos, r)
                for away in AWAY[:4]:                                                        # from straight above if it can, or on a slant
                    q0, _ = self.solve(tip - ABOVE * down + [*away, 0], tool[:3, :3], q1)
                    if self.clear(now, q0, q1, room=ROOM):
                        break
                else:
                    continue
                for away in AWAY:
                    aside, c3 = self.solve(tip + [*away, 0.012], tool[:3, :3], q1)
                    lift, c2 = self.solve(tip + [*away, rise], tool[:3, :3], aside)
                    if c2 < GOOD and c3 < GOOD and self.clear(q1, aside, lift, held=held, room=ROOM):
                        break
                else:
                    continue
                goal = self.insertions(held, q1)
                if goal and (best is None or goal[0] < best[0]):
                    best = goal[0], q0, q1, aside, lift, goal[1]
        if best is None:
            raise RuntimeError(f"The {e.robot.name} can't reach this peg and its hole.")
        _, q0, q1, aside, lift, self.near_hole = best
        # (joints, gripper, seconds). The gripper is 0 open and 1 closed.
        self.plan = [(q0, 0, 2.0), (q1, 0, 1.2), (q1, 1, 0.6), (aside, 1, 0.8), (lift, 1, 1.2), (lift, 1, 0.3)]
        self.begin(now)

    def begin(self, now):
        self.inserting = False
        self.i, self.t, self.start = 0, 0.0, (now, 0.0)
        self.asked, self.sag = now, np.zeros(len(now))

    def faces(self):
        """The turns of the tool, within half a turn, that set the fingers on the peg."""
        if self.env.object == "rectangle-peg":
            return [0, math.pi / 2]
        folds = FOLDS[self.env.object]
        return [2 * math.pi * k / folds for k in range(0, folds // 2, max(1, folds // 12))]

    def insertions(self, held, q_near, shift=(0, 0, 0), lean=np.eye(3)):
        """The cheapest way to stand the peg over its hole and lower it, given the peg's place in the tool. shift and lean put it off target."""
        e, best = self.env, None
        for k in range(0, FOLDS[e.object], max(1, FOLDS[e.object] // 12)):
            r = lean @ rot_z(2 * math.pi * k / FOLDS[e.object])
            low = pose(e.target + shift + [0, 0, GRIP + OVER_BLOCK - self.half], r) @ inverse(held)
            q, c = self.solve(low[:3, 3], low[:3, :3], q_near, tries=3)
            far = np.abs(q - q_near).sum()
            if c < GOOD and (best is None or far < best[0]) and self.clear(q):
                best = far, q, low
        return best

    def way_down(self):
        """The insertion from where the peg is now: (joints now, the peg in the tool, the tool's lowest place, its height there, the joints on the way down)."""
        e = self.env
        q_now = e.d.qpos[e.qadr].copy()
        held = inverse(self.tool(q_now)) @ pose(*self.part())
        goal = self.insertions(held, self.near_hole)
        if goal is None:
            raise RuntimeError(f"The {e.robot.name} can't reach the hole with the peg held this way.")
        _, q, low = goal
        up, path = 2 * self.half - GRIP - OVER_BLOCK, [q]
        for h in np.linspace(0, up + 0.004, 9)[1:]:                                          # up the hole's axis in small steps, so the way down is straight
            q, _ = self.solve(low[:3, 3] + [0, 0, h], low[:3, :3], q)
            path.insert(0, q)
        return q_now, held, low, up, path

    def insert(self):
        """Plan the insertion from where the peg is now."""
        e = self.env
        q_now, held, low, up, path = self.way_down()
        over, _ = self.solve(low[:3, 3] + [0, 0, up + 0.045], low[:3, :3], path[0])
        if not self.clear(q_now, over, path[0], held=held):
            raise RuntimeError(f"The {e.robot.name} can't carry the peg to its hole without touching something.")
        self.plan += [(over, 1, 1.8), (path[0], 1, 0.8), (path[0], 1, 0.3), *[(x, 1, 0.2) for x in path[1:]], (path[-1], 1, 0.2), (path[-1], 0, 0.5), (over, 0, 1.0)]
        self.inserting = True

    def clear(self, *way, held=None, room=0.0):
        """Whether the arm, and the peg if the tool holds one, stay off everything else at these joints and on the way between them.
        room is how far the arm has to stay from the plate, for a move that doesn't follow its path exactly."""
        e, m, d = self.env, self.env.m, self.scratch
        plate = np.array([m.body(b).name.startswith("plate/") for b in m.geom_bodyid])
        margin = m.geom_margin.copy()
        m.geom_margin[plate] = room
        try:
            return self._clear(e, m, d, way, held)
        finally:
            m.geom_margin[:] = margin

    def _clear(self, e, m, d, way, held):
        stops = [way[0]] if len(way) == 1 else [a + (b - a) * s for a, b in zip(way, way[1:]) for s in np.linspace(0, 1, 12)]
        for i, q in enumerate(stops):
            place = self.tool(q) @ held if held is not None else None
            d.qpos[:] = e.d.qpos
            d.qpos[e.qadr] = q
            if held is not None:
                quat = np.zeros(4)
                mujoco.mju_mat2Quat(quat, place[:3, :3].ravel())
                d.qpos[e.padr:e.padr + 7] = [*place[:3, 3], *quat]
            mujoco.mj_fwdPosition(m, d)
            for c in d.contact[:d.ncon]:
                arm, part = e.arm_geoms[c.geom], m.geom_bodyid[c.geom] == e.part
                if arm.any() and not arm.all() and not part.any():
                    return False
                if held is not None and part.any() and not arm.any() and i > 1:              # the peg starts on the belt
                    return False
        return True

    def part(self):
        e = self.env
        return e.d.xpos[e.part].copy(), e.d.xmat[e.part].reshape(3, 3).copy()

    def tool(self, q):
        """The fingertips' place at these joints."""
        e, d = self.env, self.scratch
        d.qpos[:] = e.d.qpos
        d.qpos[e.qadr] = q
        mujoco.mj_kinematics(e.m, d)
        s = e.m.site(f"{e.prefix}{e.robot.tool}").id
        r = d.site_xmat[s].reshape(3, 3).copy()
        return pose(d.site_xpos[s] + e.robot.extra["tip_past_tool"] * r[:, 2], r)

    def act(self, observation=None):
        if self.i == len(self.plan) - 1 and not self.inserting and self.t >= self.plan[-1][2]:
            self.start = self.plan[-1][:2]
            self.insert()
            self.i, self.t = self.i + 1, 0.0
        q, grip, seconds = self.plan[self.i]
        self.t += 1 / FPS
        self.sag = np.clip(self.sag + CATCH_UP * (self.asked - self.env.d.qpos[self.env.qadr]), -MOST_SAG, MOST_SAG)
        s = min(1.0, self.t / seconds)
        ease = s if seconds <= 0.2 else s * s * (3 - 2 * s)
        a = self.start[0] + (q - self.start[0]) * ease
        g = self.start[1] + (grip - self.start[1]) * min(1.0, 2 * s)
        if s >= 1 and self.i < len(self.plan) - 1:
            self.start, self.i, self.t = (q, grip), self.i + 1, 0.0
        self.asked = a
        return np.r_[a + self.sag, g].astype(np.float32)


TURNS = {"round-peg": 0, "hexagon-peg": 25, "rectangle-peg": 45}        # the largest wrong turn of each peg, in degrees
BACK_OFF = 0.010                                    # the peg rises this far above the plate before it moves across to its hole


class ScriptedRecovery(ScriptedInsert):
    """Brings the peg to a wrong place first, and then corrects it.

    `mistake` says what is wrong. `correcting` turns true when the correction starts, so a recording can leave the mistake itself out.
    """

    def reset(self, task=None, object=None, rng=None):
        super().reset(task, object)
        self.rng = rng or np.random.default_rng()
        self.mistake, self.correcting, self.off_target = None, False, False

    def draw(self):
        """A wrong place for the peg, at random."""
        rng = self.rng
        touching = bool(rng.random() < 0.5)                                                  # pressed on the plate beside the hole, or held above it
        far, way = rng.uniform(0.004, 0.012 if touching else 0.020), rng.uniform(-math.pi, math.pi)
        turn, lean = rng.uniform(-1, 1) * TURNS[self.env.object], 0.0 if touching else rng.uniform(0, 4)
        return dict(touching=touching, shift_mm=[round(1000 * far * math.cos(way), 2), round(1000 * far * math.sin(way), 2)], turn_deg=round(turn, 1),
                    lean_deg=round(lean, 1), lean_toward_deg=round(rng.uniform(-180, 180), 1), height_mm=-2.0 if touching else round(rng.uniform(4, 25), 1))

    def insert(self):
        (self.correct if self.off_target else self.go_wrong)()

    def go_wrong(self):
        e = self.env
        q_now = e.d.qpos[e.qadr].copy()
        held = inverse(self.tool(q_now)) @ pose(*self.part())
        up = 2 * self.half - GRIP - OVER_BLOCK                                               # from the bottom of an insertion to the plate's top
        for _ in range(30):                                                                  # the arm can't reach every wrong place, so draw until it can
            x = self.mistake = self.draw()
            toward, a = math.radians(x["lean_toward_deg"]), math.radians(x["lean_deg"])
            lean = rot_z(toward) @ np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ rot_z(math.radians(x["turn_deg"]) - toward)
            goal = self.insertions(held, self.near_hole, np.array([*x["shift_mm"], 1000 * up + max(x["height_mm"], 4)]) / 1000, lean)
            if goal is None:
                continue
            _, near, place = goal
            over, _ = self.solve(place[:3, 3] + [0, 0, 0.030], place[:3, :3], near)
            if self.clear(q_now, over, near, held=held):
                break
        else:
            raise RuntimeError(f"The {e.robot.name} can't reach a wrong place near this hole.")
        self.plan += [(over, 1, 1.8), (near, 1, 0.8)]
        if x["touching"]:
            down, _ = self.solve(place[:3, 3] + [0, 0, x["height_mm"] / 1000 - 0.004], place[:3, :3], near)
            self.plan.append((down, 1, 0.5))
        self.plan.append((self.plan[-1][0], 1, 0.4))
        self.off_target = True

    def correct(self):
        e = self.env
        q_now, held, low, up, path = self.way_down()
        here = self.tool(q_now)
        pos, r = self.part()
        size = e.judge.size
        bottom = pos[2] - self.half * abs(r[2, 2]) - size[1] * math.hypot(r[2, 0], r[2, 1]) - e.target[2]         # the peg's lowest point above the plate
        rise = max(0.0, BACK_OFF - bottom)
        back, _ = self.solve(here[:3, 3] + [0, 0, rise], here[:3, :3], q_now)
        above, _ = self.solve(low[:3, 3] + [0, 0, up + max(BACK_OFF, bottom)], low[:3, :3], path[0])
        over, _ = self.solve(low[:3, 3] + [0, 0, up + 0.045], low[:3, :3], path[0])
        if not self.clear(q_now, back, above, path[0], held=held):
            raise RuntimeError(f"The {e.robot.name} can't correct this mistake without touching something.")
        self.plan += [*([(back, 1, 0.5)] if rise > 0.001 else []), (above, 1, 1.0), (path[0], 1, 0.5), (path[0], 1, 0.3), *[(x, 1, 0.2) for x in path[1:]], (path[-1], 1, 0.2), (path[-1], 0, 0.5), (over, 0, 1.0)]
        self.inserting = self.correcting = True


AROUND = 0.0162                                     # a maze part's radius, which turns an angle on it into a distance


class ScriptedMaze(ScriptedInsert):
    """Steers a maze part past the pin. It reads the maze's route from the part's meta.yaml, so it knows the way that a real policy has to find."""

    grip = 0.010                                    # high on the handle, so the fingers stay above the plate until the pin is out
    LOWER, TURN = 0.015, math.radians(40)           # how fast the part moves along the maze, in m and rad a second

    def reset(self, task=None, object=None):
        maze = self.env.assets.get(object or self.env.object)["mobius"]["maze"]
        way = [(z, math.radians(a)) for z, a in maze["route"]]                               # where the pin is: its height on the part, and its angle round it
        for i in range(1, len(way)):                                                         # each turn the short way round
            z, a = way[i]
            way[i] = z, way[i - 1][1] + (a - way[i - 1][1] + math.pi) % (2 * math.pi) - math.pi
        turns = [i for i in range(1, len(way) - 1) if (way[i][0] == way[i - 1][0]) != (way[i + 1][0] == way[i][0]) or (way[i + 1][0] - way[i][0]) * (way[i][0] - way[i - 1][0]) < 0]
        way = [way[0], *(way[i] for i in turns), way[-1]]                                    # only the corners
        self.way, self.leg, self.again = [(-0.008, way[0][1]), *way, (0.042, way[-1][1])], 0, 0             # from above the plate until the pin leaves the top
        self.turning = False
        try:
            super().reset(task, object)
        except RuntimeError:
            self.turn_on_the_belt()                                                          # the wrist can't turn far enough from here
        self.lifted = self.plan[-1][0]

    def turn_on_the_belt(self):
        """Lift the part a little, turn it the way it has to enter the maze, and put it down, so that the next grasp starts with the wrist's whole travel."""
        e = self.env
        pos, r = self.part()
        now, down, tip = e.d.qpos[e.qadr].copy(), -r[:, 2], pos + (self.half - self.grip) * r[:, 2]
        turn = math.radians(e.hole["pin"]["toward_deg"]) - self.way[0][1] - math.atan2(r[1, 0], r[0, 0])
        turn = (turn + math.pi) % (2 * math.pi) - math.pi
        n, best = max(2, math.ceil(abs(turn) / math.radians(10))), None
        along = np.array([0, 1, 0]) - r[1, 2] * r[:, 2]                                      # up the belt, away from the plate
        for a, side, shift in itertools.product(self.faces(), (1, -1), (0, 0.04, 0.07)):
            x = side * (r @ rot_z(a)[:, 0])
            q1, c = self.solve(tip, np.column_stack([x, np.cross(down, x), down]), READY)
            if c > GOOD or best and shift > best[0]:
                continue
            frame, held = self.tool(q1)[:3, :3], inverse(self.tool(q1)) @ pose(pos, r)
            for slant in AWAY[:4]:
                over, _ = self.solve(tip - ABOVE * down + [*slant, 0], frame, q1)
                if self.clear(now, over, q1, room=ROOM):
                    break
            else:
                continue
            q, path = q1, []
            for k in range(n + 1):                                                           # the tool points down, so it turns the other way about its own axis
                new, c = self.solve(tip + shift * k / n * along - 0.008 * down, frame @ rot_z(-turn * k / n), q, tries=1)
                if c > GOOD or np.abs(new - q).max() > 0.5:
                    break
                q = new
                path.append(q)
            else:
                last, c = self.solve(tip + shift * along, frame @ rot_z(-turn), q)
                away, _ = self.solve(tip + shift * along - ABOVE * down, frame @ rot_z(-turn), last)
                if c < GOOD and self.clear(q1, *path, held=held, room=ROOM) and self.clear(last, away, room=ROOM):
                    far = np.abs(q1 - now).sum()
                    if best is None or (shift, far) < best[:2]:
                        best = shift, far, over, q1, path, last, away
        if best is None:
            raise RuntimeError(f"The {e.robot.name} can't turn this part on the belt.")
        *_, over, q1, path, last, away = best
        self.plan = [(over, 0, 2.0), (q1, 0, 1.2), (q1, 1, 0.6), (path[0], 1, 0.5), *[(q, 1, abs(turn) / n / self.TURN) for q in path[1:]], (last, 1, 0.6), (last, 1, 0.3), (last, 0, 0.5), (away, 0, 0.8), (away, 0, 0.2)]
        self.begin(now)
        self.turning = True

    def faces(self):
        return [math.pi * k / 12 for k in range(12)]                                          # the handle is round

    def place(self, z, a, held, up=0.0):
        """The tool's place when the pin is at this height and angle on the part."""
        e, pin = self.env, self.env.hole["pin"]
        middle = [e.target[0], e.target[1], e.target[2] - e.hole["top"][2] + pin["height"] - z + self.half + up]
        return pose(np.array(middle), rot_z(math.radians(pin["toward_deg"]) - a)) @ inverse(held)

    def steer(self, held, q, leg=None, start=None):
        """The joints along one leg of the maze, or all of it, as (joints, seconds). None if the arm can't do it."""
        out = []
        for k in range(len(self.way) - 1) if leg is None else [leg]:
            (z0, a0), (z1, a1) = start or self.way[k], self.way[k + 1]
            n = max(1, math.ceil(abs(z1 - z0) / 0.003), math.ceil(abs(a1 - a0) / math.radians(6)))
            for i in range(n + 1):
                at = self.place(z0 + (z1 - z0) * i / n, a0 + (a1 - a0) * i / n, held)
                new, c = self.solve(at[:3, 3], at[:3, :3], q, tries=1 if out else 3)
                if c > GOOD or out and np.abs(new - q).max() > 0.4:
                    return None
                q = new
                out.append((q, max(abs(z1 - z0) / self.LOWER, abs(a1 - a0) / self.TURN) / n if i else 0.5 if start else 0.2))         # the first stop puts the pin back in the groove's middle
        return out

    def insertions(self, held, q_near):
        path = self.steer(held, q_near)
        if path is None:
            return None
        lo, hi = self.env.m.jnt_range[self.env.joint_ids[-1]]
        room = min(min(q[-1] - lo, hi - q[-1]) for q, _ in path)                             # a wrist that ends near its stop leaves no room for a part that slips
        if room < 0.15:
            return None
        return np.abs(path[0][0] - q_near).sum() + 50 * max(0, 0.5 - room), path[0][0], self.place(*self.way[0], held)

    def pin_at(self):
        """Where the pin is on the part now: its height and its angle."""
        e, pin = self.env, self.env.hole["pin"]
        pos, r = self.part()
        z = e.target[2] - e.hole["top"][2] + pin["height"] - (pos[2] - self.half)
        return z, math.radians(pin["toward_deg"]) - math.atan2(r[1, 0], r[0, 0])

    def catch_up(self):
        """The leg that the pin is really on, and where, if the part got stuck before the end of the last one."""
        z, a = self.pin_at()
        want = self.way[self.leg]
        a = want[1] + (a - want[1] + math.pi) % (2 * math.pi) - math.pi
        if abs(z - want[0]) < 0.0015 and abs(a - want[1]) < math.radians(4):
            return self.leg, None
        best = None
        for k in range(self.leg):
            (z0, a0), (z1, a1) = self.way[k:k + 2]
            p, q = np.array([z0, AROUND * a0]), np.array([z1, AROUND * a1])
            s = float(np.clip(np.dot([z - z0, AROUND * (a - a0)], q - p) / np.dot(q - p, q - p), 0, 1))
            off = np.linalg.norm(p + s * (q - p) - [z, AROUND * a])
            if best is None or off < best[0] - 5e-4:
                best = off, k, (z0 + s * (z1 - z0), a0 + s * (a1 - a0))
        return best[1], self.way[0] if best[1] == 0 else best[2]                             # a part that missed the way in rises and tries again

    def insert(self):
        """Plan the next leg from how the fingers hold the part now, because it can slip a little at each corner."""
        e = self.env
        if self.turning:                                                                     # the part stands the right way round now, so pick it for good
            self.turning = False
            ScriptedInsert.reset(self)
            self.lifted, self.i = self.plan[-1][0], -1
            return
        q_now = e.d.qpos[e.qadr].copy()
        held = inverse(self.tool(q_now)) @ pose(*self.part())
        start = None
        if self.leg:
            self.leg, start = self.catch_up()
            self.again += start is not None
        path = self.steer(held, self.near_hole if not self.leg else self.plan[-1][0], self.leg, start)
        if path is None or self.again > 12:
            raise RuntimeError(f"The {e.robot.name} can't follow the maze with the part held this way.")
        if self.plan[-1][0] is self.lifted:
            first = self.place(*self.way[0], held, 0.030)
            over, _ = self.solve(first[:3, 3], first[:3, :3], path[0][0])
            if not self.clear(q_now, over, path[0][0], held=held):
                raise RuntimeError(f"The {e.robot.name} can't carry the part to its hole without touching something.")
            self.plan += [(over, 1, 1.8), (path[0][0], 1, 0.8), (path[0][0], 1, 0.4)]
        self.plan += [(q, 1, t) for q, t in path] + [(path[-1][0], 1, 0.15)]                  # the arm catches up at each corner
        self.leg += 1
        if self.leg == len(self.way) - 1:
            last = self.place(*self.way[-1], held, 0.040)
            away, _ = self.solve(last[:3, 3], last[:3, :3], path[-1][0])
            self.plan += [(path[-1][0], 0, 0.5), (away, 0, 1.0)]
            self.inserting = True


def script(env):
    """The script for this environment's task."""
    return (ScriptedMaze if env.plate == "maze-quadrant" else ScriptedInsert)(env)
