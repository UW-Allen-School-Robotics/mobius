"""Put each trial on MÖBIUS back to where it ended, then take the arms away and let the objects settle. letgo.py and hang_check.py use this.

Run both from the folder of the changed copy of ABC's repository, with ABC's own Python.
"""
import json
import os
import sys
from pathlib import Path

import mujoco
import numpy as np

sys.path.insert(0, os.getcwd())
from abc_sim import make_env  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"


def trials(task):
    """(result, simulator) for every trial, with the scene as the trial left it."""
    env = make_env(task=task, camera_height=32, camera_width=32)
    states = np.load(RESULTS / "end-states" / f"{task}.npz")
    for line in (RESULTS / f"mobius_{task}.jsonl").read_text().splitlines():
        r = json.loads(line)
        env.forget_arm_state()
        env.reset(seed=r["seed"] + 100_000 * r["resampled"], randomize=True)      # ABC's code adds 100,000 to a seed that it can't place
        m, d = env.model, env.data
        d.qpos[:], d.ctrl[:], d.qvel[:] = states[f"{r['seed']}_qpos"], states[f"{r['seed']}_ctrl"], 0
        mujoco.mj_forward(m, d)
        yield r, env


def owner(m, geom):
    """The object, arm or table that a shape belongs to."""
    root = m.body(m.body_rootid[m.geom_bodyid[geom]]).name
    return m.geom(geom).name or "world" if root == "world" else root


def touching(m, d, name):
    """Everything that touches one object."""
    pairs = [{owner(m, g) for g in c.geom} for c in d.contact[:d.ncon]]
    return {x for p in pairs if name in p for x in p - {name}}


def let_go(m, d, seconds=2):
    """Make the arms untouchable, and let everything settle."""
    arms = [g for g in range(m.ngeom) if "arm" in owner(m, g)]
    keep = m.geom_contype.copy(), m.geom_conaffinity.copy()
    m.geom_contype[arms] = m.geom_conaffinity[arms] = 0
    for _ in range(int(seconds / m.opt.timestep)):
        mujoco.mj_step(m, d)
    m.geom_contype[:], m.geom_conaffinity[:] = keep
