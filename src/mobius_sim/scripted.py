"""A scripted policy that puts a peg through its hole. It proves that the environment works, and it can record demonstrations.

It reads the peg's true place from the simulation, which a real policy can't. Don't compare its score with a policy's.
"""
import math

import mujoco
import numpy as np

from .env import FPS

GRIP = 0.022                                        # how far down the peg the fingertips reach
ABOVE = 0.070                                       # how far above a place the tool waits
OVER_BLOCK = 0.003                                  # the fingertips stop this far above the plate
FOLDS = {"round-peg": 72, "hexagon-peg": 6, "rectangle-peg": 2}            # how many turns of the peg look the same


CLEAR = 0.020                                       # the peg rises until its bottom is this far above the plate, and only then moves across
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
    def __init__(self, env):
        self.env = env

    # --- inverse kinematics ------------------------------------------------------------------------------------------------------

    def solve(self, tip, frame, q0, tries=8):
        """The joints that put the fingertips at tip with the tool's axes along frame, by damped least squares. Returns (joints, error)."""
        e, m, d = self.env, self.env.m, self.scratch
        site, dof = m.site(f"robot/{e.robot.tool}").id, m.jnt_dofadr[e.joint_ids]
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
        tip = pos + (self.half - GRIP) * r[:, 2]
        folds, best = FOLDS[e.object], None
        turns = [k * math.pi / 2 for k in range(2)] if e.object == "rectangle-peg" else [2 * math.pi * k / folds for k in range(0, folds // 2, max(1, folds // 12))]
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
                q0, _ = self.solve(tip - ABOVE * down, tool[:3, :3], q1)
                if not self.clear(now, q0, q1):
                    continue
                for back in (0, 0.03, 0.06):                                                 # straight up if it can, or up and away from the plate
                    lift, c2 = self.solve(tip + [-back, 0, rise], tool[:3, :3], q1)
                    if c2 < GOOD and self.clear(q1, lift, held=held):
                        break
                else:
                    continue
                goal = self.insertions(held, q1)
                if goal and (best is None or goal[0] < best[0]):
                    best = goal[0], q0, q1, lift, goal[1]
        if best is None:
            raise RuntimeError(f"The {e.robot.name} can't reach this peg and its hole.")
        _, q0, q1, lift, self.near_hole = best
        # (joints, gripper, seconds). The gripper is 0 open and 1 closed.
        self.plan = [(q0, 0, 2.0), (q1, 0, 1.2), (q1, 1, 0.6), (lift, 1, 1.2), (lift, 1, 0.3)]
        self.inserting = False
        self.i, self.t, self.start = 0, 0.0, (e.d.qpos[e.qadr].copy(), 0.0)

    def insertions(self, held, q_near):
        """The cheapest way to stand the peg over its hole and lower it, given the peg's place in the tool."""
        e, best = self.env, None
        for k in range(0, FOLDS[e.object], max(1, FOLDS[e.object] // 12)):
            r = rot_z(2 * math.pi * k / FOLDS[e.object])
            low = pose(e.target + [0, 0, GRIP + OVER_BLOCK - self.half], r) @ inverse(held)
            q, c = self.solve(low[:3, 3], low[:3, :3], q_near, tries=3)
            far = np.abs(q - q_near).sum()
            if c < GOOD and (best is None or far < best[0]) and self.clear(q):
                best = far, q, low
        return best

    def insert(self):
        """Plan the insertion from where the peg is now."""
        e = self.env
        q_now = e.d.qpos[e.qadr].copy()
        held = inverse(self.tool(q_now)) @ pose(*self.part())
        goal = self.insertions(held, self.near_hole)
        if goal is None:
            raise RuntimeError(f"The {e.robot.name} can't reach the hole with the peg held this way.")
        _, q, low = goal
        up, path = 2 * self.half - GRIP - OVER_BLOCK, []
        for h in np.linspace(0, up + 0.004, 9)[1:]:                                          # up the hole's axis in small steps, so the way down is straight
            q, _ = self.solve(low[:3, 3] + [0, 0, h], low[:3, :3], q)
            path.insert(0, q)
        over, _ = self.solve(low[:3, 3] + [0, 0, up + 0.045], low[:3, :3], q)
        if not self.clear(q_now, over, path[0], held=held):
            raise RuntimeError(f"The {e.robot.name} can't carry the peg to its hole without touching something.")
        self.plan += [(over, 1, 1.8), (path[0], 1, 0.8), (path[0], 1, 0.3), *[(x, 1, 0.2) for x in path[1:]], (goal[1], 1, 0.2), (goal[1], 1, 0.2), (goal[1], 0, 0.5), (over, 0, 1.0)]
        self.inserting = True

    def clear(self, *way, held=None):
        """Whether the arm, and the peg if the tool holds one, stay off everything else at these joints and on the way between them."""
        e, m, d = self.env, self.env.m, self.scratch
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
                arm, part = e.robot_geoms[c.geom], m.geom_bodyid[c.geom] == e.part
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
        s = e.m.site(f"robot/{e.robot.tool}").id
        r = d.site_xmat[s].reshape(3, 3).copy()
        return pose(d.site_xpos[s] + e.robot.extra["tip_past_tool"] * r[:, 2], r)

    def act(self, observation=None):
        if self.i == len(self.plan) - 1 and not self.inserting and self.t >= self.plan[-1][2]:
            self.start = self.plan[-1][:2]
            self.insert()
            self.i, self.t = self.i + 1, 0.0
        q, grip, seconds = self.plan[self.i]
        self.t += 1 / FPS
        s = min(1.0, self.t / seconds)
        ease = s if seconds <= 0.2 else s * s * (3 - 2 * s)
        a = self.start[0] + (q - self.start[0]) * ease
        g = self.start[1] + (grip - self.start[1]) * min(1.0, 2 * s)
        if s >= 1 and self.i < len(self.plan) - 1:
            self.start, self.i, self.t = (q, grip), self.i + 1, 0.0
        return np.r_[a, g].astype(np.float32)
